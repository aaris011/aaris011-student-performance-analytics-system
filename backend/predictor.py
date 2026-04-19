"""
predictor.py - ML Performance Prediction Engine
=================================================
Uses Polynomial Regression (Degree 2) to predict a student's
next exam percentage based on their past exam history.

No heavy ML libraries needed — pure Python math so it runs anywhere.
Falls back to weighted-average heuristics when data is insufficient.

HOW IT WORKS
────────────
Given exam scores: [62, 65, 68, 75]  (exams 1, 2, 3, 4)
  x = [1, 2, 3, 4]   (exam number, the "feature")
  y = [62, 65, 68, 75] (percentage, the "label")

We fit y = ax² + bx + c (a parabola) using Polynomial Least Squares.
This captures curved patterns: improving, declining, volatile trends.

Prediction for exam 5:  ŷ = a·5² + b·5 + c  →  82%

We also compute:
  • R² (goodness-of-fit) — how reliable the prediction is
  • Risk level (at-risk / stable / on-track / excelling)
  • Recommended study focus based on trend analysis
"""

from analytics import assign_grade, get_grade_color


# ────────────────────────────────────────────────────────────────────────────
# Core Math Helpers
# ────────────────────────────────────────────────────────────────────────────

def _polynomial_regression_2(x: list, y: list):
    """
    Fit y = ax² + bx + c to the given points using Least Squares.
    
    Uses Vandermonde matrix solution for quadratic polynomial fitting.
    
    Returns (a, b, c, r_squared).
    r_squared measures how well the parabola fits:
      1.0 = perfect fit, 0.0 = no relationship
    """
    n = len(x)
    if n < 3:
        # Not enough points for polynomial, fall back to linear
        return _linear_to_quadratic(x, y)
    
    # Build Vandermonde matrix: [[x²  x  1], [x²  x  1], ...]
    sum_x   = sum(x)
    sum_y   = sum(y)
    sum_xx  = sum(xi**2 for xi in x)
    sum_xxx = sum(xi**3 for xi in x)
    sum_xxxx= sum(xi**4 for xi in x)
    sum_xy  = sum(xi*yi for xi, yi in zip(x, y))
    sum_xxy = sum(xi**2 * yi for xi, yi in zip(x, y))
    
    # Solve the normal equations for ax² + bx + c = y
    # [n·Σx²  Σx  Σ1  ] [a]    [Σy    ]
    # [Σx²·n  Σx² Σx  ] [b]  = [Σxy   ]
    # [Σx²    Σx  n   ] [c]    [Σx²y  ]
    
    # Matrix coefficients
    m11 = sum_xxxx
    m12 = sum_xxx
    m13 = sum_xx
    m21 = sum_xxx
    m22 = sum_xx
    m23 = sum_x
    m31 = sum_xx
    m32 = sum_x
    m33 = n
    
    # Right hand side
    r1 = sum_xxy
    r2 = sum_xy
    r3 = sum_y
    
    # Calculate determinant
    det = (m11 * (m22*m33 - m23*m32) - 
           m12 * (m21*m33 - m23*m31) + 
           m13 * (m21*m32 - m22*m31))
    
    if abs(det) < 1e-10:
        # Singular matrix, fall back to linear
        return _linear_to_quadratic(x, y)
    
    # Cramer's rule
    det_a = (r1 * (m22*m33 - m23*m32) - 
             m12 * (r2*m33 - m23*r3) + 
             m13 * (r2*m32 - m22*r3))
    det_b = (m11 * (r2*m33 - m23*r3) - 
             r1 * (m21*m33 - m23*m31) + 
             m13 * (m21*r3 - r2*m31))
    det_c = (m11 * (m22*r3 - r2*m32) - 
             m12 * (m21*r3 - r2*m31) + 
             r1 * (m21*m32 - m22*m31))
    
    a = det_a / det
    b = det_b / det
    c = det_c / det
    
    # R² = 1 - SS_res / SS_tot
    mean_y = sum_y / n
    ss_tot = sum((yi - mean_y) ** 2 for yi in y)
    ss_res = sum((yi - (a*xi**2 + b*xi + c)) ** 2 for xi, yi in zip(x, y))
    r_sq = 1 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    
    return a, b, c, round(r_sq, 4)


def _linear_to_quadratic(x: list, y: list):
    """Fallback: fit linear and return as quadratic with a=0."""
    n = len(x)
    if n < 2:
        return 0.0, 0.0, y[0] if y else 0.0, 0.0
    
    sum_x  = sum(x)
    sum_y  = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_xx = sum(xi * xi for xi in x)
    
    denom = n * sum_xx - sum_x ** 2
    if denom == 0:
        return 0.0, 0.0, sum_y / n, 0.0
    
    b = (n * sum_xy - sum_x * sum_y) / denom
    c = (sum_y - b * sum_x) / n
    
    mean_y = sum_y / n
    ss_tot = sum((yi - mean_y) ** 2 for yi in y)
    ss_res = sum((yi - (b*xi + c)) ** 2 for xi, yi in zip(x, y))
    r_sq = 1 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    
    return 0.0, b, c, round(r_sq, 4)


def _clamp(value, lo=0.0, hi=100.0):
    """Keep predictions within valid marks range."""
    return round(max(lo, min(hi, value)), 2)


def _confidence_label(r_sq: float, n_exams: int) -> str:
    """
    Return a human-readable confidence level based on R² and data volume.
    More exams + higher R² → more confidence.
    """
    if n_exams < 2:
        return 'Very Low (need more exams)'
    if n_exams == 2:
        base = 'Low'
    elif n_exams == 3:
        base = 'Moderate'
    elif n_exams <= 5:
        base = 'High' if r_sq >= 0.7 else 'Moderate'
    else:
        base = 'Very High' if r_sq >= 0.8 else 'High'

    return f"{base} (R²={r_sq:.2f})"


# ────────────────────────────────────────────────────────────────────────────
# Helper: Extract Exams for Specific Subject
# ────────────────────────────────────────────────────────────────────────────

def _filter_exams_by_subject(exam_records: list, subject_name: str) -> list:
    """
    Filter exam records to only include those for a specific subject.
    
    Args:
        exam_records: list of ExamRecord ORM objects
        subject_name: The subject to filter by (e.g., 'Operating System')
    
    Returns:
        List of (exam_number, percentage) tuples for that subject only.
    """
    filtered = []
    for rec in exam_records:
        # Check if this exam record has a matching subject name
        if hasattr(rec, 'subject_name') and rec.subject_name == subject_name:
            filtered.append((rec.exam_number, rec.percentage))
    return filtered


# ────────────────────────────────────────────────────────────────────────────
# Main Prediction Function
# ────────────────────────────────────────────────────────────────────────────

def predict_performance(exam_records: list) -> dict:
    """
    Predict the next exam's performance from a student's exam history.

    Args:
        exam_records: list of ExamRecord ORM objects, ordered by exam_number.
                      Each has: .exam_number, .percentage, and optionally .subjects_dict()

    Returns a rich prediction dict consumed by the API and frontend.
    """
    n = len(exam_records)

    # ── Not enough data ───────────────────────────────────────────────────────
    if n == 0:
        return _no_data_response("No exam records found. Add past exam marks to enable prediction.")

    if n == 1:
        # Only one exam: use it as a baseline with a simple heuristic
        only = exam_records[0]
        pct  = only.percentage
        # Try to get subjects, but if not available, just use overall percentage
        try:
            subjects = only.subjects_dict() if hasattr(only, 'subjects_dict') else {}
        except:
            subjects = {}
        return _single_exam_response(pct, subjects)

    # ── Polynomial Regression on overall percentage ───────────────────────────
    x_vals = [r.exam_number for r in exam_records]
    y_vals = [r.percentage  for r in exam_records]

    a, b, c, r_sq = _polynomial_regression_2(x_vals, y_vals)
    next_exam_no = max(x_vals) + 1
    predicted_pct = _clamp(a * next_exam_no**2 + b * next_exam_no + c)

    # ── Per-subject predictions ───────────────────────────────────────────────
    # Collect marks history per subject across all exams (if available)
    subject_history: dict[str, list] = {}
    for rec in exam_records:
        try:
            # Try to get subjects from exam record
            if hasattr(rec, 'subjects_dict') and callable(rec.subjects_dict):
                subjects_dict = rec.subjects_dict()
                for subj, mark in subjects_dict.items():
                    subject_history.setdefault(subj, []).append((rec.exam_number, mark))
        except:
            # If it fails, just skip subject-level prediction
            pass

    subject_predictions = {}
    for subj, history in subject_history.items():
        sx = [h[0] for h in history]
        sy = [h[1] for h in history]
        if len(sx) >= 3:
            sa, sb, sc, _ = _polynomial_regression_2(sx, sy)
            pred_mark = _clamp(sa * next_exam_no**2 + sb * next_exam_no + sc)
        elif len(sx) == 2:
            sa, sb, sc, _ = _polynomial_regression_2(sx, sy)
            pred_mark = _clamp(sa * next_exam_no**2 + sb * next_exam_no + sc)
        else:
            pred_mark = _clamp(sy[-1])  # fallback: last known mark
        subject_predictions[subj] = pred_mark

    # ── Trend direction (derived from polynomial first derivative at current point) ──
    # First derivative: dy/dx = 2ax + b
    # Evaluate at current exam number for instantaneous slope
    current_exam_no = max(x_vals)
    instantaneous_slope = 2 * a * current_exam_no + b
    
    # If curvature is significant, mention it
    curvature = 2 * a  # Second derivative (constant for quadratic)
    
    if predicted_pct < current_exam_no:  # Performance may dip before rising
        if curvature > 0.5:
            trend = 'improving_with_recovery'
            trend_label = 'Improving with Recovery 🔄'
            trend_color = '#10b981'
        elif curvature < -0.5:
            trend = 'approaching_peak'
            trend_label = 'Approaching Peak 🏔️'
            trend_color = '#f59e0b'
        else:
            trend = 'stable' if abs(instantaneous_slope) < 0.5 else 'transitioning'
            trend_label = 'Transitioning 🔀' if abs(instantaneous_slope) >= 0.5 else 'Stable ➡️'
            trend_color = '#34d399' if abs(instantaneous_slope) < 0.5 else '#f59e0b'
    elif instantaneous_slope > 2:
        trend = 'rapidly_improving'
        trend_label = 'Rapidly Improving 🚀'
        trend_color = '#10b981'
    elif instantaneous_slope > 0.5:
        trend = 'improving'
        trend_label = 'Improving 📈'
        trend_color = '#34d399'
    elif instantaneous_slope >= -0.5:
        trend = 'stable'
        trend_label = 'Stable ➡️'
        trend_color = '#f59e0b'
    elif instantaneous_slope >= -2:
        trend = 'declining'
        trend_label = 'Declining 📉'
        trend_color = '#f97316'
    else:
        trend = 'rapidly_declining'
        trend_label = 'Rapidly Declining ⚠️'
        trend_color = '#f43f5e'

    # ── Risk assessment ───────────────────────────────────────────────────────
    if predicted_pct < 33:
        risk = 'critical'
        risk_label = '🔴 Critical — Likely to Fail'
        risk_color = '#f43f5e'
    elif predicted_pct < 50:
        risk = 'at_risk'
        risk_label = '🟠 At Risk — Needs Immediate Attention'
        risk_color = '#f97316'
    elif predicted_pct < 65:
        risk = 'moderate'
        risk_label = '🟡 Moderate — Room for Improvement'
        risk_color = '#f59e0b'
    elif predicted_pct < 80:
        risk = 'stable'
        risk_label = '🟢 Stable — Performing Well'
        risk_color = '#10b981'
    else:
        risk = 'excelling'
        risk_label = '🌟 Excelling — Outstanding Trajectory'
        risk_color = '#6366f1'

    # ── Predicted grade ───────────────────────────────────────────────────────
    predicted_grade = assign_grade(predicted_pct)
    predicted_grade_color = get_grade_color(predicted_grade)

    # ── Focus recommendations ─────────────────────────────────────────────────
    recommendations = _build_recommendations(
        subject_predictions, trend, predicted_pct, instantaneous_slope
    )

    # ── Improvement needed to reach next grade ────────────────────────────────
    next_grade_info = _next_grade_gap(predicted_pct)

    # ── Exam history for chart (exam label → pct) ─────────────────────────────
    history_chart = [
        {'exam': r.exam_label, 'exam_no': r.exam_number, 'percentage': r.percentage}
        for r in exam_records
    ]

    return {
        'has_prediction':      True,
        'n_exams':             n,
        'next_exam_number':    next_exam_no,
        'predicted_percentage': predicted_pct,
        'predicted_grade':     predicted_grade,
        'predicted_grade_color': predicted_grade_color,
        'poly_a':              round(a, 4),
        'poly_b':              round(b, 4),
        'poly_c':              round(c, 4),
        'r_squared':           r_sq,
        'confidence':          _confidence_label(r_sq, n),
        'trend':               trend,
        'trend_label':         trend_label,
        'trend_color':         trend_color,
        'risk':                risk,
        'risk_label':          risk_label,
        'risk_color':          risk_color,
        'subject_predictions': subject_predictions,
        'recommendations':     recommendations,
        'next_grade_info':     next_grade_info,
        'history_chart':       history_chart,
    }


# ────────────────────────────────────────────────────────────────────────────
# Subject-Specific Prediction Function
# ────────────────────────────────────────────────────────────────────────────

def predict_performance_for_subject(exam_records: list, subject_name: str) -> dict:
    """
    Predict next exam performance for a SPECIFIC SUBJECT ONLY.
    
    This filters all exam records to extract only marks for that subject,
    then runs polynomial regression on those marks independently.

    Args:
        exam_records: list of ExamRecord ORM objects, ordered by exam_number
        subject_name: The subject to predict for (e.g., 'Operating System')

    Returns a rich prediction dict for that subject only.
    """
    
    # ── Filter exams for this subject ──────────────────────────────────────────
    subject_exams = _filter_exams_by_subject(exam_records, subject_name)
    
    if not subject_exams:
        return _no_data_response(f"No exam records found for {subject_name}. Add past exam marks to enable prediction.")
    
    # Extract x (exam numbers) and y (marks) from filtered data
    x_vals = [exam_no for exam_no, _ in subject_exams]
    y_vals = [mark for _, mark in subject_exams]
    
    n = len(x_vals)
    
    # ── Not enough data ───────────────────────────────────────────────────────
    if n == 1:
        mark = y_vals[0]
        return {
            'has_prediction':       True,
            'prediction_type':      'subject',
            'subject_name':         subject_name,
            'n_exams':              1,
            'next_exam_number':     2,
            'predicted_mark':       _clamp(mark),
            'predicted_percentage': _clamp(mark),
            'predicted_grade':      assign_grade(mark),
            'predicted_grade_color': get_grade_color(assign_grade(mark)),
            'poly_a':               0.0,
            'poly_b':               0.0,
            'poly_c':               mark,
            'r_squared':            0.0,
            'confidence':           'Very Low (only 1 exam recorded)',
            'trend':                'stable',
            'trend_label':          'Stable ➡️ (baseline only)',
            'trend_color':          '#f59e0b',
            'risk':                 'moderate' if mark >= 50 else 'at_risk',
            'risk_label':           '⚠️ Add more exams for accurate prediction',
            'risk_color':           '#f59e0b',
            'recommendations':      ['Add at least 2 more exam records in this subject to unlock ML prediction.'],
            'next_grade_info':      _next_grade_gap(mark),
            'history_chart':        [
                {'exam': f'Exam {ex_no}', 'exam_no': ex_no, 'percentage': m}
                for ex_no, m in subject_exams
            ],
            'message':              f'Only 1 exam recorded for {subject_name} — add more exams for regression-based prediction.',
        }
    
    # ── Polynomial Regression on subject marks ────────────────────────────────
    a, b, c, r_sq = _polynomial_regression_2(x_vals, y_vals)
    next_exam_no = max(x_vals) + 1
    predicted_mark = _clamp(a * next_exam_no**2 + b * next_exam_no + c)
    
    # ── Trend direction for subject ────────────────────────────────────────────
    current_exam_no = max(x_vals)
    instantaneous_slope = 2 * a * current_exam_no + b
    curvature = 2 * a
    
    if predicted_mark < current_exam_no:
        if curvature > 0.5:
            trend = 'improving_with_recovery'
            trend_label = 'Improving with Recovery 🔄'
            trend_color = '#10b981'
        elif curvature < -0.5:
            trend = 'approaching_peak'
            trend_label = 'Approaching Peak 🏔️'
            trend_color = '#f59e0b'
        else:
            trend = 'stable' if abs(instantaneous_slope) < 0.5 else 'transitioning'
            trend_label = 'Transitioning 🔀' if abs(instantaneous_slope) >= 0.5 else 'Stable ➡️'
            trend_color = '#34d399' if abs(instantaneous_slope) < 0.5 else '#f59e0b'
    elif instantaneous_slope > 2:
        trend = 'rapidly_improving'
        trend_label = 'Rapidly Improving 🚀'
        trend_color = '#10b981'
    elif instantaneous_slope > 0.5:
        trend = 'improving'
        trend_label = 'Improving 📈'
        trend_color = '#34d399'
    elif instantaneous_slope >= -0.5:
        trend = 'stable'
        trend_label = 'Stable ➡️'
        trend_color = '#f59e0b'
    elif instantaneous_slope >= -2:
        trend = 'declining'
        trend_label = 'Declining 📉'
        trend_color = '#f97316'
    else:
        trend = 'rapidly_declining'
        trend_label = 'Rapidly Declining ⚠️'
        trend_color = '#f43f5e'
    
    # ── Risk assessment for subject ────────────────────────────────────────────
    if predicted_mark < 33:
        risk = 'critical'
        risk_label = '🔴 Critical — Likely to Fail in this Subject'
        risk_color = '#f43f5e'
    elif predicted_mark < 50:
        risk = 'at_risk'
        risk_label = '🟠 At Risk — Needs Immediate Attention in this Subject'
        risk_color = '#f97316'
    elif predicted_mark < 65:
        risk = 'moderate'
        risk_label = '🟡 Moderate — Room for Improvement in this Subject'
        risk_color = '#f59e0b'
    elif predicted_mark < 80:
        risk = 'stable'
        risk_label = '🟢 Stable — Performing Well in this Subject'
        risk_color = '#10b981'
    else:
        risk = 'excelling'
        risk_label = '🌟 Excelling — Outstanding Performance in this Subject'
        risk_color = '#6366f1'
    
    # ── Predicted grade ───────────────────────────────────────────────────────
    predicted_grade = assign_grade(predicted_mark)
    predicted_grade_color = get_grade_color(predicted_grade)
    
    # ── Subject-specific recommendations ───────────────────────────────────────
    subject_recs = []
    if trend in ('declining', 'rapidly_declining'):
        subject_recs.append(f"📉 Your {subject_name} scores are dropping — focus more study time on this subject.")
    elif trend in ('improving', 'rapidly_improving'):
        subject_recs.append(f"📈 Great progress in {subject_name}! Your learning strategy is working.")
    else:
        subject_recs.append(f"➡️ Your {subject_name} performance is stable — maintain consistency.")
    
    if predicted_mark < 40:
        subject_recs.append(f"🆘 {subject_name} is below pass mark — consider extra tutorials or study groups.")
    elif predicted_mark < 60:
        subject_recs.append(f"💡 Focus on core concepts in {subject_name} with targeted practice.")
    
    if instantaneous_slope > 1:
        subject_recs.append(f"⚡ Keep your current study pace for {subject_name} — momentum is key!")
    
    next_grade_info = _next_grade_gap(predicted_mark)
    
    # ── Build response ──────────────────────────────────────────────────────────
    history_chart = [
        {'exam': f'Exam {ex_no}', 'exam_no': ex_no, 'percentage': m}
        for ex_no, m in subject_exams
    ]
    
    return {
        'has_prediction':       True,
        'prediction_type':      'subject',
        'subject_name':         subject_name,
        'n_exams':              n,
        'next_exam_number':     next_exam_no,
        'predicted_mark':       predicted_mark,
        'predicted_percentage': predicted_mark,
        'predicted_grade':      predicted_grade,
        'predicted_grade_color': predicted_grade_color,
        'poly_a':               round(a, 4),
        'poly_b':               round(b, 4),
        'poly_c':               round(c, 4),
        'r_squared':            r_sq,
        'confidence':           _confidence_label(r_sq, n),
        'trend':                trend,
        'trend_label':          trend_label,
        'trend_color':          trend_color,
        'risk':                 risk,
        'risk_label':           risk_label,
        'risk_color':           risk_color,
        'recommendations':      subject_recs,
        'next_grade_info':      next_grade_info,
        'history_chart':        history_chart,
    }


# ────────────────────────────────────────────────────────────────────────────
# Fallback Responses
# ────────────────────────────────────────────────────────────────────────────

def _no_data_response(message: str) -> dict:
    return {
        'has_prediction': False,
        'message': message,
        'n_exams': 0,
    }


def _single_exam_response(pct: float, subjects: dict) -> dict:
    """
    With only one exam we can't run regression, but we can still give
    a baseline snapshot and ask for more data.
    """
    grade = assign_grade(pct)
    return {
        'has_prediction':       True,
        'n_exams':              1,
        'next_exam_number':     2,
        'predicted_percentage': _clamp(pct),   # assume same as baseline
        'predicted_grade':      grade,
        'predicted_grade_color': get_grade_color(grade),
        'poly_a':               0.0,
        'poly_b':               0.0,
        'poly_c':               pct,
        'r_squared':            0.0,
        'confidence':           'Very Low (only 1 exam recorded)',
        'trend':                'stable',
        'trend_label':          'Stable ➡️ (baseline only)',
        'trend_color':          '#f59e0b',
        'risk':                 'moderate' if pct >= 50 else 'at_risk',
        'risk_label':           '⚠️ Add more exams for accurate prediction',
        'risk_color':           '#f59e0b',
        'subject_predictions':  {s: _clamp(m) for s, m in subjects.items()},
        'recommendations':      ['Add at least 2 more exam records to unlock ML prediction.'],
        'next_grade_info':      _next_grade_gap(pct),
        'history_chart':        [],
        'message':              'Only 1 exam recorded — add more exams for regression-based prediction.',
    }


# ────────────────────────────────────────────────────────────────────────────
# Helper: Recommendations
# ────────────────────────────────────────────────────────────────────────────

def _build_recommendations(subject_preds: dict, trend: str,
                            predicted_pct: float, slope: float) -> list:
    """
    Generate 3–5 actionable study recommendations based on prediction data.
    """
    recs = []

    # Subject-level focus
    if subject_preds:
        sorted_subjects = sorted(subject_preds.items(), key=lambda x: x[1])
        weakest = sorted_subjects[:2]   # bottom 2 predicted subjects
        strongest = sorted_subjects[-1] # top predicted subject

        for subj, pred in weakest:
            if pred < 40:
                recs.append(f"🔴 {subj} is predicted at {pred:.0f} — intensive revision needed to avoid failing.")
            elif pred < 60:
                recs.append(f"🟠 {subj} ({pred:.0f} predicted) — dedicate extra study sessions this week.")

        recs.append(f"⭐ {strongest[0]} is your strongest subject ({strongest[1]:.0f} predicted) — maintain the momentum.")

    # Overall trajectory advice
    if trend in ('declining', 'rapidly_declining'):
        recs.append("📅 Your scores are dropping — consider seeking teacher or tutor support immediately.")
        recs.append("📝 Review notes from previous exams to identify where understanding broke down.")
    elif trend == 'stable' and predicted_pct < 60:
        recs.append("📈 You're consistent but not yet at a comfortable level — try practising past papers daily.")
    elif trend in ('improving', 'rapidly_improving'):
        recs.append("✅ Great trajectory! Keep your current study routine — it's clearly working.")

    if predicted_pct < 33:
        recs.append("🆘 Predicted score is below pass mark — speak to your teacher about remedial classes.")

    return recs[:5]  # cap at 5


# ────────────────────────────────────────────────────────────────────────────
# Helper: Next Grade Gap
# ────────────────────────────────────────────────────────────────────────────

GRADE_THRESHOLDS = [
    (90, 'A+'), (80, 'A'), (70, 'B'), (60, 'C'), (33, 'D')
]

def _next_grade_gap(predicted_pct: float) -> dict:
    """
    Tell the student how many marks away they are from the next grade up.
    """
    for threshold, grade in GRADE_THRESHOLDS:
        if predicted_pct < threshold:
            gap = round(threshold - predicted_pct, 1)
            return {
                'next_grade': grade,
                'gap': gap,
                'message': f"Only {gap}% away from grade {grade}!"
            }
    return {'next_grade': 'A+', 'gap': 0, 'message': "Already at the highest grade!"}
