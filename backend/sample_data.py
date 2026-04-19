"""
sample_data.py - Extended Dataset with 2 Years of Exam History
================================================================
75 students (25 per section) with new subjects and proper exam structure:
- Subjects: Competitive Coding, DAA, Fullstack Development, Operating System, Java
- Exam Types per Semester: 4 MST, 2 EST, 2 Surprise Tests, 6 Viva
- Duration: 2 years (4 semesters) of exam history
Load via: POST /api/seed
"""

import random
from datetime import datetime, timedelta

# ── SUBJECTS ───────────────────────────────────────────────────────────────────
SUBJECTS = ["Competitive Coding", "DAA", "Fullstack Development", "Operating System", "Java"]

# ── Helper Functions ───────────────────────────────────────────────────────────

def generate_student(roll_no, name, section, performance_level):
    """Generate a student with appropriate performance characteristics."""
    # Base performance on section
    if section == "A":
        base_attendance = random.randint(85, 98)
        base_previous = random.randint(70, 92)
    elif section == "B":
        base_attendance = random.randint(75, 90)
        base_previous = random.randint(60, 80)
    else:  # Section C
        base_attendance = random.randint(55, 80)
        base_previous = random.randint(45, 68)
    
    # Adjust by performance level
    if performance_level == "high":
        base_attendance = min(99, base_attendance + 5)
        base_previous = min(100, base_previous + 10)
    elif performance_level == "low":
        base_attendance = max(50, base_attendance - 10)
        base_previous = max(30, base_previous - 15)
    
    # Generate current marks for 6 subjects
    current_marks = {}
    for subject in SUBJECTS:
        mark = random.randint(max(20, base_previous - 20), min(100, base_previous + 15))
        current_marks[subject] = mark
    
    return {
        "name": name,
        "roll_no": roll_no,
        "class_name": "CS301",
        "section": section,
        "attendance": float(base_attendance),
        "previous_percentage": float(base_previous),
        "subjects": current_marks
    }


def generate_exam_records(roll_no, student_name, base_performance):
    """Generate 2 years of exam history (4 semesters)."""
    records = []
    exam_number = 1
    
    # 4 Semesters over 2 years
    for year in range(1, 3):  # Year 1, 2
        for semester in range(1, 3):  # Semester 1, 2 per year
            sem_label = f"Year {year} - Sem {semester}"
            
            # Performance variation per semester (slight improvement/degradation)
            sem_variation = random.randint(-5, 5)
            
            # ── 4 MST (Mid-Semester Tests) ──────────────────────────────────────
            for mst_num in range(1, 5):
                subject = SUBJECTS[(mst_num - 1) % len(SUBJECTS)]
                mark = max(10, min(20, base_performance + sem_variation + random.randint(-3, 3)))
                percentage = (mark / 20) * 100
                
                records.append({
                    "exam_number": exam_number,
                    "exam_label": f"{sem_label} - MST {mst_num}",
                    "exam_type": "MST",
                    "subject_name": subject,
                    "marks": float(mark),
                    "max_marks": 20.0,
                    "percentage": round(percentage, 1)
                })
                exam_number += 1
            
            # ── 2 EST (End-Semester Tests) ──────────────────────────────────────
            for est_num in range(1, 3):
                subject = SUBJECTS[(est_num + 3) % len(SUBJECTS)]
                mark = max(30, min(60, (base_performance / 100 * 60) + sem_variation + random.randint(-5, 5)))
                percentage = (mark / 60) * 100
                
                records.append({
                    "exam_number": exam_number,
                    "exam_label": f"{sem_label} - EST {est_num}",
                    "exam_type": "EST",
                    "subject_name": subject,
                    "marks": float(mark),
                    "max_marks": 60.0,
                    "percentage": round(percentage, 1)
                })
                exam_number += 1
            
            # ── 2 Surprise Tests ───────────────────────────────────────────────
            for surprise_num in range(1, 3):
                subject = SUBJECTS[surprise_num % len(SUBJECTS)]
                mark = max(8, min(15, (base_performance / 100 * 15) + random.randint(-2, 2)))
                percentage = (mark / 15) * 100
                
                records.append({
                    "exam_number": exam_number,
                    "exam_label": f"{sem_label} - Surprise Test {surprise_num}",
                    "exam_type": "Surprise Test",
                    "subject_name": subject,
                    "marks": float(mark),
                    "max_marks": 15.0,
                    "percentage": round(percentage, 1)
                })
                exam_number += 1
            
            # ── 5 Viva Sessions (one per subject) ───────────────────────────
            for viva_num in range(1, 6):  # 5 vivas for 5 subjects
                subject = SUBJECTS[viva_num - 1]  # One per subject
                mark = max(5, min(10, (base_performance / 100 * 10) + random.randint(-1, 2)))
                percentage = (mark / 10) * 100
                
                records.append({
                    "exam_number": exam_number,
                    "exam_label": f"{sem_label} - Viva {viva_num}",
                    "exam_type": "Viva",
                    "subject_name": subject,
                    "marks": float(mark),
                    "max_marks": 10.0,
                    "percentage": round(percentage, 1)
                })
                exam_number += 1
    
    return records


# ── GENERATE SAMPLE STUDENTS ───────────────────────────────────────────────────

SAMPLE_STUDENTS = []
STUDENT_EXAM_HISTORY = {}

# Sample student names (75 unique names)
NAMES = [
    "Aarav Sharma", "Priya Patel", "Kavya Nair", "Sneha Gupta", "Divya Menon",
    "Rohit Verma", "Pooja Iyer", "Siddharth Kumar", "Rahul Mishra", "Aditi Verma",
    "Nikhil Rao", "Ishaan Agarwal", "Shreya Bose", "Tanvi Choudhary", "Vikram Joshi",
    "Ananya Reddy", "Yash Pandey", "Neha Tripathi", "Meera Krishnan", "Ayush Tiwari",
    "Zara Khan", "Harsh Srivastava", "Karan Malhotra", "Riya Desai", "Arjun Singh",
    "Aditya Mehta", "Sakshi Verma", "Vedant Singh", "Isha Kapoor", "Vivaan Negi",
    "Disha Sinha", "Aryan Sharma", "Nidhi Yadav", "Keshav Iyer", "Priyanka Roy",
    "Rohan Gupta", "Sanya Singh", "Anmol Patel", "Bhavna Desai", "Chirag Mehta",
    "Divya Sethi", "Esha Chopra", "Farhan Khan", "Geet Bhatia", "Harsh Patel",
    "Ira Kumari", "Jatin Verma", "Kavya Singh", "Laksh Nair", "Medha Rao",
    "Nikhil Joshi", "Karan Singh", "Vikram Rao", "Meera Nair", "Ayush Verma",
    "Zara Ahmed", "Arjun Bhat", "Priya Sharma", "Rohan Mishra", "Neha Sharma",
    "Sanjay Kumar", "Tanya Singh", "Umesh Rao", "Veena Patel", "Waqar Khan",
    "Xerxes Irani", "Yasmin Ahmed", "Zain Hassan", "Alisha Kumar", "Bhavesh Desai",
    "Chirag Desai", "Deepak Nair", "Eshan Rao", "Faize Khan", "Gauravi Singh"
]

# Generate 75 students
student_counter = 0
for section_idx, section in enumerate(["A", "B", "C"]):
    for i in range(25):
        student_counter += 1
        roll_no = f"CS{student_counter:03d}"
        name = NAMES[student_counter - 1]
        
        # Performance level distribution
        if section == "A":
            perf_levels = ["high"] * 10 + ["medium"] * 12 + ["low"] * 3
        elif section == "B":
            perf_levels = ["high"] * 5 + ["medium"] * 15 + ["low"] * 5
        else:
            perf_levels = ["high"] * 2 + ["medium"] * 8 + ["low"] * 15
        
        perf_level = random.choice(perf_levels)
        
        # Base performance percentage for this student
        if perf_level == "high":
            base_perf = random.randint(75, 95)
        elif perf_level == "medium":
            base_perf = random.randint(55, 75)
        else:
            base_perf = random.randint(35, 55)
        
        # Generate student
        student = generate_student(roll_no, name, section, perf_level)
        SAMPLE_STUDENTS.append(student)
        
        # Generate exam records for this student
        exam_records = generate_exam_records(roll_no, name, base_perf)
        STUDENT_EXAM_HISTORY[roll_no] = exam_records


# ── SEED FUNCTION FOR BACKEND ──────────────────────────────────────────────────

def get_seed_data():
    """Return the complete seed data."""
    return {
        "students": SAMPLE_STUDENTS,
        "exam_history": STUDENT_EXAM_HISTORY
    }
