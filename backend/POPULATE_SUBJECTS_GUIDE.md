# Subject Data Population Guide

## Overview

This guide explains how to add subject exam data for your 100 existing students in the Student Performance System.

### What Gets Added?

For each student, the system will generate exam records for **5 subjects**:
1. **Operating System**
2. **Software Engineering**
3. **DAA** (Design and Analysis of Algorithms)
4. **JAVA**
5. **Competitive Coding**

Each subject will have:
- **2 years** of exam history
- **4 Mid Semester Tests (MST)** per year (20 marks each)
- **2 End Semester Tests (EST)** per year (60 marks each)
- **4 Surprise Tests** per year (10 marks each)
- **1 Viva** per year (8 marks)
- **Total: 22 exams per subject** with realistic performance patterns

---

## Method 1: Using the API Endpoint (REST)

### Easy Option - Single Button/Command

**Endpoint:** `POST /api/populate-subjects`

**Using cURL:**
```bash
curl -X POST http://localhost:5000/api/populate-subjects
```

**Using Postman:**
1. Create a new request
2. Select **POST**
3. Enter URL: `http://localhost:5000/api/populate-subjects`
4. Click **Send**

**Response Example:**
```json
{
  "message": "✅ Subject data populated successfully!",
  "students_updated": 100,
  "exam_records_added": 11000,
  "total_students": 100,
  "subjects_covered": 5
}
```

---

## Method 2: Using Python Script (Command Line)

### Prerequisites
- Ensure your Flask backend is NOT running (to avoid database locks)
- Python virtual environment should be activated

### Steps

1. **Navigate to backend directory:**
   ```powershell
   cd d:\student-performance-system\backend
   ```

2. **Activate virtual environment (if not already activated):**
   ```powershell
   & .\.venv\Scripts\Activate.ps1
   ```

3. **Run the population script:**
   ```powershell
   python populate_subjects.py
   ```

### Expected Output
```
📚 Found 100 students in database
📝 Adding exam records for 5 subjects...
   Subjects: Operating System, Software Engineering, DAA, JAVA, Competitive Coding

🔄 Student 1: Aarav Sharma (CS-2024-001) - Processing... ✅ Added 110 exam records for 5 subjects
🔄 Student 2: Vivaan Patel (CS-2024-002) - Processing... ✅ Added 110 exam records for 5 subjects
...
🔄 Student 100: Zara Kumar (CS-2024-100) - Processing... ✅ Added 110 exam records for 5 subjects

======================================================================
📊 POPULATION SUMMARY
======================================================================
✅ Students Updated:        100
⏭️  Students Skipped:        0
📝 Exam Records Added:      11000
📚 Subjects per Student:    5
⏰ Exams per Subject:       22 (2 years)
📈 Total Students Processed: 100
======================================================================
✨ Subject data population complete!
```

---

## Step-by-Step Workflow

### Step 1: Ensure Students are Seeded

First, make sure you have 100 students in your database. You can check this via:

**Via API:**
```bash
curl http://localhost:5000/api/students
```

Or use the seed endpoint if needed:
```bash
curl -X POST http://localhost:5000/api/seed
```

### Step 2: Populate Subject Data

Choose one of the two methods above.

### Step 3: Verify the Data

**Check a specific student's subjects:**
```bash
curl http://localhost:5000/api/student/1
```

Response will include `subjects_json` with all 5 subjects and their latest exam percentages:
```json
{
  "id": 1,
  "name": "Aarav Sharma",
  "subjects": {
    "Operating System": 75.2,
    "Software Engineering": 72.5,
    "DAA": 78.1,
    "JAVA": 71.8,
    "Competitive Coding": 76.4
  }
}
```

---

## Data Features

### Performance Tiers
Students are automatically assigned to performance tiers:
- **Tier 0**: Excellent performers (85-98%)
- **Tier 1**: Good performers (70-85%)
- **Tier 2**: Average performers (50-70%)
- **Tier 3**: Below average (35-50%)
- **Tier 4**: Struggling students (15-35%)

### Trend Types
Each student gets a unique performance trend:
- 📈 **Improving**: Performance gets better over time
- 📉 **Declining**: Performance deteriorates over time
- 📊 **Volatile**: Inconsistent performance (ups and downs)
- ➡️ **Stable with Dips**: Generally stable with occasional drops
- 🔄 **Cycling**: Alternating patterns

### Realistic Variations
- Daily performance fluctuations (good days and bad days)
- Exam difficulty variations
- Subject-specific performance differences

---

## Troubleshooting

### Issue: "No students found in database"
**Solution:** 
1. Run `POST /api/seed` first to create the 100 students
2. Then run the populate-subjects endpoint

### Issue: "Students already have exam records"
**Solution:** 
- The script will skip students that already have data
- If you want to repopulate, delete old exam records first via database directly

### Issue: Database is locked (when using Python script)
**Solution:**
- Make sure Flask backend is NOT running
- Close any other connections to the database
- Try again

### Issue: Missing `sample_data_university` module
**Solution:**
- Ensure you're running from the `backend` directory
- Check that `sample_data_university.py` exists in the backend folder

---

## Database Impact

### Tables Modified
1. **students** table:
   - `subjects_json` field updated with latest exam percentages

### Tables Populated
2. **exam_records** table:
   - 110 new records per student (22 exams × 5 subjects)
   - Total: 11,000 exam records for 100 students

---

## What's Next?

After populating subject data, you can:

1. **View student dashboards** - See performance across all subjects
2. **Generate PDF reports** - Get comprehensive performance reports
3. **Run predictions** - Use ML to predict future exam performance
4. **Analyze trends** - Track performance improvement/decline per subject
5. **Compare subjects** - See which subjects need more attention

---

## API Endpoints Related to Subjects

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/populate-subjects` | POST | Add subject data for all students |
| `/api/seed` | POST | Create 100 new students |
| `/api/students` | GET | List all students |
| `/api/student/<id>` | GET | Get specific student with subjects |
| `/api/student/<id>/report` | GET | Get detailed report with analytics |

---

## Questions?

If you encounter any issues, check:
1. The Flask backend console for error messages
2. The database (students.db) for existing data
3. File permissions in the backend folder
4. Your Python virtual environment is activated

