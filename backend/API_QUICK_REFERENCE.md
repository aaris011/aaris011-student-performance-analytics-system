# 🚀 Quick Reference - Prediction API

## Two Prediction Modes

### Mode 1: Overall Prediction (All Subjects)
```
GET /api/students/<student_id>/predict
```
**Example:** `http://localhost:5000/api/students/5/predict`

**Response:**
```json
{
  "predicted_score": "75.5",
  "average_score": "72.3",
  "performance_tier": "Good",
  "trend": "improving",
  "risk_level": "low"
}
```

---

### Mode 2: Subject-Specific Prediction
```
GET /api/students/<student_id>/predict?subject=<subject_name>
```

**Example:** `http://localhost:5000/api/students/5/predict?subject=JAVA`

**Response:**
```json
{
  "predicted_score": "68.75",
  "average_score": "65.2",
  "performance_tier": "Average",
  "trend": "declining",
  "subject_name": "JAVA",
  "risk_level": "medium"
}
```

---

## Subject Names (Exact Match Required)
- `JAVA`
- `Operating System`
- `Software Engineering`
- `DAA`
- `Competitive Coding`

---

## Complete cURL Examples

### Get All Subjects
```bash
curl http://localhost:5000/api/subjects
```

### Overall Prediction for Student 5
```bash
curl http://localhost:5000/api/students/5/predict
```

### JAVA Prediction for Student 5
```bash
curl "http://localhost:5000/api/students/5/predict?subject=JAVA"
```

### Software Engineering Prediction for Student 10
```bash
curl "http://localhost:5000/api/students/10/predict?subject=Software%20Engineering"
```

---

## JavaScript/Fetch Examples

```javascript
// Overall prediction
fetch('http://localhost:5000/api/students/5/predict')
  .then(r => r.json())
  .then(d => console.log(d));

// Subject-specific (JAVA)
fetch('http://localhost:5000/api/students/5/predict?subject=JAVA')
  .then(r => r.json())
  .then(d => console.log(d));

// Reusable function
async function predict(studentId, subject = null) {
  const url = `http://localhost:5000/api/students/${studentId}/predict`;
  const fullUrl = subject ? `${url}?subject=${encodeURIComponent(subject)}` : url;
  return fetch(fullUrl).then(r => r.json());
}

// Usage
predict(5);                    // Overall
predict(5, 'JAVA');           // JAVA only
predict(5, 'Operating System'); // OS only
```

---

## React Component Example

```javascript
import { useState, useEffect } from 'react';

function Prediction({ studentId, subject }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const url = subject
      ? `http://localhost:5000/api/students/${studentId}/predict?subject=${encodeURIComponent(subject)}`
      : `http://localhost:5000/api/students/${studentId}/predict`;

    fetch(url)
      .then(r => r.json())
      .then(setData)
      .finally(() => setLoading(false));
  }, [studentId, subject]);

  if (loading) return <div>Loading...</div>;
  if (!data) return <div>No data</div>;

  return (
    <div>
      <h3>{subject ? `${subject} Prediction` : 'Overall Prediction'}</h3>
      <p>Predicted: {parseFloat(data.predicted_score).toFixed(2)}%</p>
      <p>Average: {parseFloat(data.average_score).toFixed(2)}%</p>
      <p>Tier: {data.performance_tier}</p>
      <p>Trend: {data.trend}</p>
    </div>
  );
}

// Usage
<Prediction studentId={5} />              {/* Overall */}
<Prediction studentId={5} subject="JAVA" /> {/* JAVA */}
```

---

## HTML Example

```html
<!DOCTYPE html>
<html>
<head>
    <style>
        .prediction-box {
            border: 2px solid #007bff;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .stat-row {
            display: flex;
            justify-content: space-between;
            margin: 8px 0;
        }
        .trend-improving { color: green; }
        .trend-declining { color: red; }
        .trend-stable { color: orange; }
    </style>
</head>
<body>
    <div id="predictions"></div>

    <script>
        async function loadPredictions() {
            const container = document.getElementById('predictions');
            const subjects = ['Overall', 'JAVA', 'Operating System', 'Software Engineering', 'DAA', 'Competitive Coding'];
            const studentId = 5;

            for (const subject of subjects) {
                const url = subject === 'Overall'
                    ? `http://localhost:5000/api/students/${studentId}/predict`
                    : `http://localhost:5000/api/students/${studentId}/predict?subject=${encodeURIComponent(subject)}`;

                const res = await fetch(url);
                const data = await res.json();

                const box = document.createElement('div');
                box.className = 'prediction-box';
                box.innerHTML = `
                    <h3>${subject}</h3>
                    <div class="stat-row">
                        <span>Predicted:</span>
                        <strong>${parseFloat(data.predicted_score).toFixed(2)}%</strong>
                    </div>
                    <div class="stat-row">
                        <span>Average:</span>
                        <strong>${parseFloat(data.average_score).toFixed(2)}%</strong>
                    </div>
                    <div class="stat-row">
                        <span>Tier:</span>
                        <strong>${data.performance_tier}</strong>
                    </div>
                    <div class="stat-row">
                        <span>Trend:</span>
                        <strong class="trend-${data.trend}">${data.trend}</strong>
                    </div>
                `;
                container.appendChild(box);
            }
        }

        loadPredictions();
    </script>
</body>
</html>
```

---

## Response Field Reference

| Field | Type | Description |
|-------|------|-------------|
| `predicted_score` | string | Next exam score prediction (0-100) |
| `average_score` | string | Average of all historical exams |
| `performance_tier` | string | "Excellent" \| "Good" \| "Average" \| "Below Avg" \| "Struggling" |
| `trend` | string | "improving" \| "declining" \| "stable" \| "volatile" \| "cycling" |
| `subject_name` | string | Subject name (only in subject-specific mode) |
| `risk_level` | string | "low" \| "medium" \| "high" |

---

## Testing the API

```bash
# Test script runs all predictions
python test_predictions.py
```

Expected output:
- ✅ All 5 subjects listed
- ✅ Overall predictions (2 students)
- ✅ Subject predictions (6 different subjects/students)

---

## Key Points

1. **Exact Subject Names** - Use the exact names listed above
2. **URL Encoding** - Spaces become `+` or `%20`
3. **GET Requests Only** - No POST body needed
4. **Query Parameters** - Optional `?subject=` parameter
5. **JSON Responses** - Always returns valid JSON

---

## Sample cURL Test Commands

```bash
# All subjects
curl http://localhost:5000/api/subjects

# Student 5 overall
curl http://localhost:5000/api/students/5/predict

# Student 5 - JAVA
curl "http://localhost:5000/api/students/5/predict?subject=JAVA"

# Student 10 - Operating System
curl "http://localhost:5000/api/students/10/predict?subject=Operating%20System"

# Student 50 - Software Engineering
curl "http://localhost:5000/api/students/50/predict?subject=Software%20Engineering"
```

---

## Error Handling

If student not found:
```
HTTP 404 - Student not found
```

If subject not found in data:
```
HTTP 200 - Returns default prediction (0.0 score)
```

Always returns valid JSON response.

---

🎓 **Ready to use!** Integrate with your frontend today.
