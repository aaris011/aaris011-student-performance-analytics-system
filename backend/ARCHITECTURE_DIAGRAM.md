# DUAL-MODE PREDICTION SYSTEM - ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────┐
│                    STUDENT PERFORMANCE SYSTEM                        │
│                  Dual-Mode Prediction Engine                         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                                │
├─────────────────────────────────────────────────────────────────────┤
│  HTML/CSS/JavaScript                                                 │
│  React Components                                                    │
│  Dashboard Visualizations                                            │
│  Student Analytics View                                              │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      REST API LAYER (Flask)                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────┐                                            │
│  │  GET /api/subjects   │  Returns list of 5 subjects               │
│  └──────────────────────┘                                            │
│         ↓                                                             │
│  ┌──────────────────────────────────────┐                            │
│  │  GET /api/students/<id>/predict      │  Overall prediction       │
│  │  - No parameters                     │  (all subjects)            │
│  └──────────────────────────────────────┘                            │
│         ↓                                                             │
│  ┌──────────────────────────────────────────────┐                   │
│  │  GET /api/students/<id>/predict              │  Subject-specific  │
│  │  ?subject=<name>                             │  prediction        │
│  │  - Query parameter: subject name             │  (single subject)  │
│  └──────────────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    PREDICTION ENGINE LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌─────────────────────────┐                                         │
│  │  predict_performance()  │  Overall Mode:                          │
│  │  (from predictor.py)    │  - Combines all subjects                │
│  │                         │  - Analyzes overall trends              │
│  │                         │  - Returns aggregate metrics            │
│  └─────────────────────────┘                                         │
│                                                                       │
│  ┌──────────────────────────────────────┐                            │
│  │  predict_performance_for_subject()   │  Subject Mode:             │
│  │  (from predictor.py)                 │  - Filters by subject      │
│  │                                      │  - Subject-only analysis   │
│  │                                      │  - Returns subject metrics │
│  └──────────────────────────────────────┘                            │
│                                                                       │
│  Both use: Polynomial Regression (degree 3)                          │
│            - Analyzes historical exam trends                         │
│            - Predicts next exam score                                │
│            - Calculates performance metrics                          │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      DATABASE LAYER (SQLite)                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Student Table              ExamRecord Table                         │
│  ┌─────────────┐            ┌──────────────────┐                    │
│  │ id          │            │ id               │                    │
│  │ name        │            │ student_id (FK)  │                    │
│  │ roll_number │            │ subject_name     │ ◄── KEY: Subject  │
│  │ email       │            │ exam_type        │     stored with    │
│  │ subject     │────────────│ exam_number      │     each exam      │
│  │ semester    │            │ marks            │                    │
│  │ cgpa        │            │ grade            │                    │
│  └─────────────┘            │ percentage       │                    │
│   100 students              │ feedback         │                    │
│                             └──────────────────┘                    │
│                             11,000 exam records                      │
│                             (110 per student)                        │
└─────────────────────────────────────────────────────────────────────┘

DATA FLOW FOR OVERALL PREDICTION:
═════════════════════════════════════════════════════════════════════
1. Request: GET /api/students/5/predict
2. API: Fetch all 110 exam records for Student 5
3. Predictor: Extract all exam marks (11 exams/year × 2 years)
4. ML Model: Apply polynomial regression
5. Analysis: Calculate average, tier, trend, risk
6. Response: JSON with predicted_score, average, tier, trend, risk

DATA FLOW FOR SUBJECT-SPECIFIC PREDICTION:
═════════════════════════════════════════════════════════════════════
1. Request: GET /api/students/5/predict?subject=JAVA
2. API: Fetch all exam records for Student 5
3. Predictor: FILTER for JAVA subject only (22 exams)
4. ML Model: Apply polynomial regression to JAVA exams only
5. Analysis: Calculate avg, tier, trend, risk FOR JAVA ONLY
6. Response: JSON with predicted_score, average, tier, trend, subject_name, risk

SUPPORTED SUBJECTS:
═════════════════════════════════════════════════════════════════════
1. JAVA
2. Operating System
3. Software Engineering
4. DAA (Design & Analysis of Algorithms)
5. Competitive Coding

DATABASE STRUCTURE FOR EACH STUDENT:
═════════════════════════════════════════════════════════════════════
Each of 100 students has:

JAVA (22 exams):
  - 4 MSTs × 2 years = 8 exams
  - 2 ESTs × 2 years = 4 exams
  - 4 Surprise Tests × 2 years = 8 exams
  - 1 Viva × 2 years = 2 exams

Operating System (22 exams):
  - Same structure as JAVA

Software Engineering (22 exams):
  - Same structure as JAVA

DAA (22 exams):
  - Same structure as JAVA

Competitive Coding (22 exams):
  - Same structure as JAVA

Total per student: 22 exams × 5 subjects = 110 exams
Total in database: 110 × 100 students = 11,000 exams

API RESPONSE FIELDS:
═════════════════════════════════════════════════════════════════════
Field               Type      Description
─────────────────────────────────────────────────────────────────────
predicted_score     string    ML-predicted next exam score (0-100)
average_score       string    Average of all historical exams
performance_tier    string    Excellent/Good/Average/Below Avg/Struggling
trend              string    improving/declining/stable/volatile/cycling
subject_name       string    Subject name (only in subject mode)
risk_level         string    low/medium/high

EXAMPLE API REQUESTS:
═════════════════════════════════════════════════════════════════════

1. List Subjects:
   GET http://localhost:5000/api/subjects
   Response: {"subjects": ["Competitive Coding", "DAA", "JAVA", ...]}

2. Overall Prediction:
   GET http://localhost:5000/api/students/5/predict
   Response: {"predicted_score": "75.5", "average_score": "72.3", ...}

3. JAVA Prediction:
   GET http://localhost:5000/api/students/5/predict?subject=JAVA
   Response: {"predicted_score": "68.75", ..., "subject_name": "JAVA"}

4. Operating System Prediction:
   GET http://localhost:5000/api/students/5/predict?subject=Operating%20System
   Response: {..., "subject_name": "Operating System"}

SYSTEM STATUS:
═════════════════════════════════════════════════════════════════════
✓ Backend Flask API: Running on http://localhost:5000
✓ Database: SQLite with 100 students
✓ Exam Records: 11,000 total
✓ Subjects: 5 (all configured)
✓ Overall Predictions: Implemented and tested
✓ Subject Predictions: Implemented and tested
✓ ML Model: Polynomial Regression (degree 3)
✓ API Documentation: Complete
✓ Test Suite: Passing

FILES LOCATION:
═════════════════════════════════════════════════════════════════════
Backend: d:\student-performance-system\student-performance-system\backend\

Key Files:
- app.py (Flask API)
- predictor.py (ML predictions)
- database.py (Database schema)
- PREDICTION_GUIDE.md (Complete guide)
- API_QUICK_REFERENCE.md (Quick ref)
- test_predictions_simple.py (Tests)

READY FOR FRONTEND INTEGRATION!
═════════════════════════════════════════════════════════════════════
✓ All endpoints tested and working
✓ Full API documentation provided
✓ Example code for all frameworks available
✓ Ready to integrate with HTML, React, Vue, Angular, etc.
```

---

## Quick Start Steps

1. **Verify Backend is Running**
   ```bash
   curl http://localhost:5000/api/subjects
   ```

2. **Test Overall Prediction**
   ```bash
   curl http://localhost:5000/api/students/5/predict
   ```

3. **Test Subject Prediction**
   ```bash
   curl "http://localhost:5000/api/students/5/predict?subject=JAVA"
   ```

4. **Integrate into Frontend**
   - Copy the JavaScript example from PREDICTION_GUIDE.md
   - Use fetch() to call the API
   - Display results in your UI

---

## Feature Matrix

| Feature | Overall | Subject | Status |
|---------|---------|---------|--------|
| Prediction | ✓ | ✓ | Working |
| Performance Tier | ✓ | ✓ | Working |
| Trend Detection | ✓ | ✓ | Working |
| Risk Assessment | ✓ | ✓ | Working |
| ML Model | ✓ | ✓ | Working |
| API Endpoint | ✓ | ✓ | Working |
| Documentation | ✓ | ✓ | Complete |
| Testing | ✓ | ✓ | Passing |

---

## System Ready for Production

All components implemented, tested, and documented. Ready for immediate deployment!
