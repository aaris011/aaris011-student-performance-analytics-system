"""
sample_data_university.py - University Dataset
===============================================
100 students with exam data for 5 subjects (Competitive Coding, DAA, Fullstack Development, Operating System, Java)

Each student has exam marks distributed across:
  - Viva: 8 marks
  - MST (4 per year): 20 marks each
  - EST (2 per year): 60 marks each
  - Surprise Tests (4 per year): 10 marks each

Load via: POST /api/seed
"""

import random
from datetime import datetime, timedelta

# List of all subjects
SUBJECTS = [
    "Competitive Coding",
    "DAA",
    "Fullstack Development",
    "Operating System",
    "Java"
]

# Indian first names and last names
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Rohit", "Vikram", "Siddharth", "Rahul",
    "Pooja", "Priya", "Sneha", "Ananya", "Kavya", "Divya", "Neha", "Anushka",
    "Aryan", "Harsh", "Yash", "Kunal", "Karan", "Nikhil", "Abhishek", "Rajesh",
    "Samrat", "Varun", "Ishaan", "Rohan", "Manish", "Ashish", "Deepak", "Suresh",
    "Riya", "Diya", "Isha", "Zara", "Nisha", "Megha", "Shreya", "Hina",
    "Akash", "Ajay", "Alok", "Aman", "Amrit", "Ankur", "Anil", "Anuj",
    "Meera", "Monika", "Nandini", "Natasha", "Naina", "Nikita", "Nina", "Nirmala",
    "Priyanka", "Raveena", "Roshni", "Rukhsar", "Savita", "Seema", "Shaina", "Shamita",
    "Shalini", "Shilpa", "Shweta", "Simran", "Snehal", "Sonya", "Soumya", "Stuti",
    "Sudha", "Sukhvinder", "Sunita", "Swara", "Sweety", "Tanisha", "Tara", "Tarini",
    "Tina", "Trisha", "Unika", "Urvi", "Utpal", "Vaishnavi", "Vanita", "Varsha",
    "Vasudha", "Vedavati", "Veena", "Venanda", "Ventya", "Veronica", "Vimala", "Vinaya",
    "Vinita", "Viola", "Viral", "Vishal", "Vishwanath", "Viveka", "Veni", "Vedha"
]

LAST_NAMES = [
    "Sharma", "Patel", "Verma", "Gupta", "Singh", "Kumar", "Nair", "Reddy",
    "Iyer", "Joshi", "Menon", "Chopra", "Bansal", "Mishra", "Pandey", "Agarwal",
    "Malik", "Rao", "Shukla", "Tiwari", "Yadav", "Sinha", "Dutta", "Dasgupta",
    "Bhat", "Pillai", "Srivastava", "Saxena", "Kapoor", "Malhotra", "Bhatt", "Khanna",
    "Lal", "Lamba", "Lund", "Luniya", "Mahajan", "Mahal", "Mahar", "Mahay",
    "Mak", "Maki", "Mal", "Mali", "Mall", "Mallick", "Mallow", "Malone"
]


def generate_exam_records_for_subject(subject_name: str, base_performance: float, trend_type: str):
    """Generate 2 years of exam records for a student in a specific subject."""
    exam_records = []
    
    for year in range(1, 3):  # Year 1 and Year 2
        year_marks = []
        year_offset = 365 * (year - 1)
        exam_counter = 0
        
        # 4 MSTs per year
        for mst in range(1, 5):
            exam_counter += 1
            progress = exam_counter / 11.0
            
            if trend_type == 'improving':
                trend_mult = 0.85 + (progress * 0.30)
            elif trend_type == 'declining':
                trend_mult = 1.15 - (progress * 0.30)
            elif trend_type == 'volatile':
                trend_mult = 0.8 + (0.4 * abs(random.gauss(0, 0.5)))
            elif trend_type == 'stable_with_dips':
                trend_mult = 1.0 - (0.2 if random.random() > 0.8 else 0)
            else:  # cycling
                trend_mult = 0.9 + (0.2 * abs(random.gauss(progress, 0.3)))
            
            difficulty = random.choice([0.75, 0.85, 0.90, 0.95, 1.0, 1.05, 1.15])
            day_factor = random.choice([0.60, 0.75, 0.85, 0.95, 1.0, 1.05, 1.15, 1.25])
            
            adjusted_perf = base_performance * trend_mult * difficulty * day_factor
            mst_mark = min(20, max(0, int(random.gauss(adjusted_perf * 0.95, 6))))
            
            year_marks.append({
                "exam_type": "MST",
                "exam_number": (year-1)*11 + mst,
                "exam_label": f"Year {year} - MST {mst}",
                "date_offset": year_offset + mst * 80,
                "marks": mst_mark,
                "max_marks": 20
            })
        
        # 2 ESTs per year
        for est in range(1, 3):
            exam_counter += 1
            progress = exam_counter / 11.0
            
            if trend_type == 'improving':
                trend_mult = 0.85 + (progress * 0.30)
            elif trend_type == 'declining':
                trend_mult = 1.15 - (progress * 0.30)
            elif trend_type == 'volatile':
                trend_mult = 0.8 + (0.4 * abs(random.gauss(0, 0.5)))
            elif trend_type == 'stable_with_dips':
                trend_mult = 1.0 - (0.25 if random.random() > 0.7 else 0)
            else:
                trend_mult = 0.9 + (0.2 * abs(random.gauss(progress, 0.3)))
            
            difficulty = random.choice([0.70, 0.80, 0.90, 0.95, 1.0, 1.1])
            day_factor = random.choice([0.50, 0.70, 0.85, 0.95, 1.0, 1.10, 1.20, 1.35])
            
            adjusted_perf = base_performance * trend_mult * difficulty * day_factor
            est_mark = min(60, max(0, int(random.gauss(adjusted_perf * 0.90, 12))))
            
            year_marks.append({
                "exam_type": "EST",
                "exam_number": (year-1)*11 + 4 + est,
                "exam_label": f"Year {year} - EST {est}",
                "date_offset": year_offset + 180 + est * 100,
                "marks": est_mark,
                "max_marks": 60
            })
        
        # 4 Surprise Tests per year
        for surprise in range(1, 5):
            exam_counter += 1
            progress = exam_counter / 11.0
            
            if trend_type == 'improving':
                trend_mult = 0.85 + (progress * 0.30)
            elif trend_type == 'declining':
                trend_mult = 1.15 - (progress * 0.30)
            elif trend_type == 'volatile':
                trend_mult = 0.8 + (0.4 * abs(random.gauss(0, 0.5)))
            elif trend_type == 'stable_with_dips':
                trend_mult = 1.0 - (0.2 if random.random() > 0.85 else 0)
            else:
                trend_mult = 0.9 + (0.2 * abs(random.gauss(progress, 0.3)))
            
            difficulty = random.choice([0.70, 0.80, 0.95, 1.0, 1.15])
            day_factor = random.choice([0.40, 0.60, 0.80, 0.95, 1.0, 1.10, 1.30, 1.50])
            
            adjusted_perf = base_performance * trend_mult * difficulty * day_factor
            surprise_mark = min(10, max(0, int(random.gauss(adjusted_perf * 0.85, 3))))
            
            year_marks.append({
                "exam_type": "Surprise Test",
                "exam_number": (year-1)*11 + 6 + surprise,
                "exam_label": f"Year {year} - Surprise Test {surprise}",
                "date_offset": year_offset + surprise * 90,
                "marks": surprise_mark,
                "max_marks": 10
            })
        
        # 1 Viva per year
        exam_counter += 1
        progress = exam_counter / 11.0
        
        if trend_type == 'improving':
            trend_mult = 0.85 + (progress * 0.30)
        elif trend_type == 'declining':
            trend_mult = 1.15 - (progress * 0.30)
        elif trend_type == 'volatile':
            trend_mult = 0.8 + (0.4 * abs(random.gauss(0, 0.5)))
        elif trend_type == 'stable_with_dips':
            trend_mult = 1.0 - (0.15 if random.random() > 0.9 else 0)
        else:
            trend_mult = 0.9 + (0.2 * abs(random.gauss(progress, 0.3)))
        
        difficulty = random.choice([0.85, 0.93, 1.0, 1.05])
        day_factor = random.choice([0.70, 0.85, 0.95, 1.0, 1.10, 1.20])
        
        adjusted_perf = base_performance * trend_mult * difficulty * day_factor
        viva_mark = min(8, max(0, int(random.gauss(adjusted_perf * 0.80, 2))))
        
        year_marks.append({
            "exam_type": "Viva",
            "exam_number": (year-1)*11 + 11,
            "exam_label": f"Year {year} - Viva",
            "date_offset": year_offset + 365,
            "marks": viva_mark,
            "max_marks": 8
        })
        
        # Create exam records
        for exam in sorted(year_marks, key=lambda x: x['date_offset']):
            total_year_marks = sum([e['marks'] for e in year_marks])
            max_year_marks = 4*20 + 2*60 + 4*10 + 8  # 188 marks per year
            percentage = (total_year_marks / max_year_marks * 100) if max_year_marks > 0 else 0
            
            exam_records.append({
                "exam_number": exam['exam_number'],
                "exam_label": exam['exam_label'],
                "exam_type": exam['exam_type'],
                "marks": exam['marks'],
                "max_marks": exam['max_marks'],
                "percentage": round(percentage, 2),
                "recorded_at": (datetime.now() - timedelta(days=365*2 - exam['date_offset'])).strftime('%Y-%m-%d')
            })
    
    return exam_records


def generate_student_data():
    """Generate 100 students with exam records for all 5 subjects."""
    students = []
    
    for i in range(100):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"
        
        # Generate roll number
        roll_no = f"CS-2024-{i+1:03d}"
        
        class_name = "B.Tech-CS-3A"
        attendance = random.uniform(70, 100)
        
        # Assign student to a performance tier
        tier = i % 5
        if tier == 0:
            base_performance = random.uniform(85, 98)
        elif tier == 1:
            base_performance = random.uniform(70, 85)
        elif tier == 2:
            base_performance = random.uniform(50, 70)
        elif tier == 3:
            base_performance = random.uniform(35, 50)
        else:
            base_performance = random.uniform(15, 35)
        
        # Assign a trend type for this student
        trend_type = random.choice(['improving', 'declining', 'volatile', 'stable_with_dips', 'cycling'])
        
        # Generate exam records for all 5 subjects
        all_subject_records = {}
        for subject in SUBJECTS:
            all_subject_records[subject] = generate_exam_records_for_subject(subject, base_performance, trend_type)
        
        # Create the student record
        student = {
            "name": name,
            "roll_no": roll_no,
            "class_name": class_name,
            "attendance": round(attendance, 1),
            "subject": "Operating System",  # Default subject
            "subject_records": all_subject_records,  # All subjects' records
            "overall_percentage": round(base_performance, 2)
        }
        
        students.append(student)
    
    return students


SAMPLE_STUDENTS = generate_student_data()
