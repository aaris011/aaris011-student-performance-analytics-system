# 🎓 EduPulse — Student Performance Analysis System

A full-stack web application for tracking, analysing, and visualising student academic performance.

---

## 📁 Folder Structure

```
student-performance-system/
│
├── backend/                  # Python Flask API server
│   ├── app.py                # Main API server (routes, endpoints)
│   ├── database.py           # SQLAlchemy models (Student, Subject)
│   ├── analytics.py          # Core logic: grades, stats, trends, ranks
│   ├── pdf_generator.py      # ReportLab PDF report card generator
│   ├── sample_data.py        # 25 demo students for testing
│   └── requirements.txt      # Python dependencies
│
├── frontend/                 # HTML/CSS/JS single-page app
│   ├── index.html            # App shell + layout
│   ├── style.css             # Complete styles (dark theme, responsive)
│   └── app.js                # All JS logic (API calls, charts, modals)
│
├── database/                 # SQLite DB file appears here at runtime
│   └── students.db           # Auto-created by Flask on first run
│
└── README.md                 # This file
```

---

## ✅ Features

| Feature | Status |
|---|---|
| Add / Edit / Delete students | ✅ |
| Subject marks entry (dynamic, any subjects) | ✅ |
| Auto-calculate total, average, percentage, grade | ✅ |
| Identify weak subjects (< 40 marks) | ✅ |
| Performance trend (improving / declining / stable) | ✅ |
| Compare with class average | ✅ |
| Student rank leaderboard | ✅ |
| Dashboard with KPI cards | ✅ |
| Grade distribution doughnut chart | ✅ |
| Subject average bar chart | ✅ |
| Per-student bar chart (modal) | ✅ |
| Export PDF report card | ✅ |
| Live preview while entering marks | ✅ |
| Search & filter students | ✅ |
| Sample dataset (25 students) | ✅ |
| Responsive UI | ✅ |

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.9 or newer
- A modern web browser (Chrome, Firefox, Edge)

---

### Step 1 — Clone / Download the project

```bash
# If using git:
git clone <repo-url>
cd student-performance-system

# Or just unzip the folder
```

---

### Step 2 — Set up the Python backend

```bash
# Navigate to the backend folder
cd backend

# (Recommended) Create a virtual environment
python -m venv venv

# Activate it:
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 3 — Start the Flask server

```bash
# Still inside the backend/ folder
python app.py
```

You should see:
```
✅ Database tables created/verified.
 * Running on http://127.0.0.1:5000
```

Keep this terminal open.

---

### Step 4 — Open the frontend

Simply open `frontend/index.html` in your browser:

```bash
# macOS:
open ../frontend/index.html

# Windows (PowerShell):
start ..\frontend\index.html

# Or just double-click index.html in your file explorer
```

> **Note:** The frontend talks to `http://localhost:5000` — make sure Flask is running.

---

### Step 5 — Load sample data

In the app, click **"⟳ Load Sample Data"** in the bottom-left sidebar.  
This inserts 25 pre-built students into the database.

---

## 🔌 API Reference

All endpoints return JSON. Base URL: `http://localhost:5000/api`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Server health check |
| GET | `/students` | Get all students (with rank) |
| GET | `/students/:id` | Get one student's full report |
| POST | `/students` | Add a new student |
| PUT | `/students/:id` | Update a student |
| DELETE | `/students/:id` | Delete a student |
| GET | `/students/:id/pdf` | Download PDF report card |
| GET | `/dashboard` | Aggregate stats for dashboard |
| POST | `/seed` | Insert sample students |

### Sample POST /students body:
```json
{
  "name": "Aarav Sharma",
  "roll_no": "10A-01",
  "class_name": "10A",
  "attendance": 95.0,
  "previous_percentage": 78.0,
  "subjects": {
    "Math": 92,
    "Science": 88,
    "English": 85,
    "History": 90,
    "Computer": 95
  }
}
```

---

## 🎓 Grading Scale

| Percentage | Grade |
|---|---|
| 90–100% | A+ |
| 80–89% | A |
| 70–79% | B |
| 60–69% | C |
| 33–59% | D |
| Below 33% | F |

---

## 🔧 Customisation

### Change grading scale
Edit `GRADE_SCALE` at the top of `backend/analytics.py`.

### Add more subjects
The subject system is dynamic — any subject name works. Add more rows in the form.

### Switch to MySQL
In `backend/app.py`, replace:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
```
with:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://user:password@localhost/students_db'
```
Then `pip install pymysql`.

### Switch to MongoDB
Replace SQLAlchemy with PyMongo and adjust `database.py` and query logic in `app.py`.

---

## 🐛 Troubleshooting

| Problem | Solution |
|---|---|
| "Could not connect to backend" | Make sure `python app.py` is running |
| CORS error in browser | Flask-CORS is installed; restart Flask |
| PDF not downloading | Check `pip install reportlab` succeeded |
| Port 5000 already in use | Change `port=5000` in app.py to `5001` and update `API` in app.js |
| Module not found | Run `pip install -r requirements.txt` inside the venv |

---

## 📦 Tech Stack

- **Frontend**: HTML5, CSS3, Vanilla JavaScript, Chart.js 4
- **Backend**: Python 3, Flask, Flask-CORS, Flask-SQLAlchemy
- **Database**: SQLite (zero config; swap for MySQL/PostgreSQL in production)
- **PDF**: ReportLab

---

Made with ❤️ — beginner-friendly, fully commented, production-ready structure.
