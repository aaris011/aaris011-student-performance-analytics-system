"""
analytics.py - Core Analytics Engine
======================================
All computation logic: grades, stats, trends, comparisons.
Kept separate from app.py so it's easy to test independently.
"""


# ── Grading Scale ──────────────────────────────────────────────────────────────

GRADE_SCALE = [
    (90, 'A+'),
    (80, 'A'),
    (70, 'B'),
    (60, 'C'),
    (33, 'D'),
    (0,  'F'),
]

def assign_grade(percentage):
    """
    Map a percentage to a letter grade.
    Example: 85% → 'A', 45% → 'D'
    """
    for threshold, grade in GRADE_SCALE:
        if percentage >= threshold:
            return grade
    return 'F'


def get_grade_color(grade):
    """Return a color name for each grade (used in PDF/UI)."""
    return {
        'A+': '#10b981',  # Emerald
        'A':  '#3b82f6',  # Blue
        'B':  '#6366f1',  # Indigo
        'C':  '#f59e0b',  # Amber
        'D':  '#f97316',  # Orange
        'F':  '#ef4444',  # Red
    }.get(grade, '#6b7280')


# ── Core Statistics ────────────────────────────────────────────────────────────

def calculate_stats(subjects: dict) -> dict:
    """
    Compute total, average, percentage, and grade from a subjects dict.

    Args:
        subjects: {'Math': 85, 'Science': 72, ...}
    Returns:
        {'total': 157, 'average': 78.5, 'percentage': 78.5, 'grade': 'B'}
    """
    if not subjects:
        return {'total': 0, 'average': 0.0, 'percentage': 0.0, 'grade': 'F'}

    marks = list(subjects.values())
    total = sum(marks)
    count = len(marks)
    # Assuming max marks per subject = 100
    max_total = count * 100
    average = round(total / count, 2)
    percentage = round((total / max_total) * 100, 2)
    grade = assign_grade(percentage)

    return {
        'total': total,
        'max_total': max_total,
        'average': average,
        'percentage': percentage,
        'grade': grade,
        'grade_color': get_grade_color(grade)
    }


# ── Weak Subject Detection ─────────────────────────────────────────────────────

def identify_weak_subjects(subjects: dict, threshold: float = 40.0) -> list:
    """
    Return subjects where the student scored below the threshold.

    Args:
        subjects: {'Math': 85, 'Science': 35}
        threshold: marks threshold (default 40 out of 100)
    Returns:
        [{'subject': 'Science', 'marks': 35, 'deficit': 5}]
    """
    weak = []
    for subject, marks in subjects.items():
        if marks < threshold:
            weak.append({
                'subject': subject,
                'marks': marks,
                'deficit': round(threshold - marks, 1),
                'message': f"Needs {round(threshold - marks, 1)} more marks to pass"
            })
    # Sort by most deficit first
    return sorted(weak, key=lambda x: x['deficit'], reverse=True)


# ── Performance Trend ──────────────────────────────────────────────────────────

def get_performance_trend(previous_pct, current_pct):
    """
    Compare current vs previous percentage to predict trend.

    Returns a dict with direction, change amount, and a message.
    """
    if previous_pct is None:
        return {
            'direction': 'new',
            'change': 0,
            'message': 'First assessment — no previous data to compare.',
            'icon': '🆕'
        }

    change = round(current_pct - previous_pct, 2)

    if change > 5:
        return {'direction': 'improving', 'change': change,
                'message': f'Performance improved by {change}% 🎉', 'icon': '📈'}
    elif change < -5:
        return {'direction': 'declining', 'change': change,
                'message': f'Performance dropped by {abs(change)}% ⚠️', 'icon': '📉'}
    else:
        return {'direction': 'stable', 'change': change,
                'message': f'Performance is stable (±{abs(change)}%)', 'icon': '➡️'}


# ── Class Comparison ───────────────────────────────────────────────────────────

def compare_with_class_average(student_pct: float, all_students: list) -> dict:
    """
    Compare a student's percentage against the class average.

    Args:
        student_pct: This student's percentage
        all_students: List of Student ORM objects
    Returns:
        dict with class_avg, difference, and position label
    """
    import json
    percentages = []
    for s in all_students:
        subjects = json.loads(s.subjects_json)
        marks = list(subjects.values())
        if marks:
            pct = (sum(marks) / (len(marks) * 100)) * 100
            percentages.append(pct)

    if not percentages:
        return {'class_average': 0, 'difference': 0, 'position': 'N/A'}

    class_avg = round(sum(percentages) / len(percentages), 2)
    diff = round(student_pct - class_avg, 2)

    if diff > 10:
        position = 'Well above average'
    elif diff > 0:
        position = 'Above average'
    elif diff == 0:
        position = 'At class average'
    elif diff > -10:
        position = 'Below average'
    else:
        position = 'Well below average'

    return {
        'class_average': class_avg,
        'difference': diff,
        'position': position
    }


# ── Ranking ────────────────────────────────────────────────────────────────────

def rank_students(students_list: list) -> list:
    """
    Sort students by percentage descending and assign rank numbers.

    Args:
        students_list: List of student dicts (must have 'percentage' key)
    Returns:
        Same list but each dict now has a 'rank' field
    """
    sorted_students = sorted(
        students_list, key=lambda x: x['percentage'], reverse=True
    )
    for i, student in enumerate(sorted_students):
        student['rank'] = i + 1

        # Add medal for top 3
        if i == 0:
            student['medal'] = '🥇'
        elif i == 1:
            student['medal'] = '🥈'
        elif i == 2:
            student['medal'] = '🥉'
        else:
            student['medal'] = ''

    return sorted_students
