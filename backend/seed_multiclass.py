"""
seed_multiclass.py - Load Multi-Class Data
===========================================

This script loads sample data for 5 different classes so you can:
1. Compare performance across classes
2. Identify which class performs better
3. Analyze student performance at class level
4. Track improvements over time

Usage:
    python seed_multiclass.py

What it creates:
- 5 Classes: 10A, 10B, 10C, 11A, 11B, 11C (55 students total)
- Each class with diverse academic streams and performance profiles
- Exam history for each student (3+ tests per student)
"""

import os
import sys
import json
from datetime import datetime

# Add parent directory to path to import app module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, ExamRecord
from sample_data_multiclass import SAMPLE_STUDENTS_MULTICLASS, SAMPLE_EXAM_HISTORY_MULTICLASS


def seed_multiclass_data():
    """Seed the database with multi-class sample data."""
    
    with app.app_context():
        print("\n" + "="*70)
        print("🚀 STUDENT PERFORMANCE SYSTEM - MULTI-CLASS DATA LOADER")
        print("="*70 + "\n")
        
        # Count existing data
        existing_students = Student.query.count()
        print(f"📊 Current database state:")
        print(f"   - Existing students: {existing_students}")
        print(f"   - New students to add: {len(SAMPLE_STUDENTS_MULTICLASS)}\n")
        
        # Option to clear existing data
        if existing_students > 0:
            response = input("⚠️  Database already has students. Clear before loading? (y/n): ").strip().lower()
            if response == 'y':
                print("🗑️  Clearing existing data...")
                ExamRecord.query.delete()
                Student.query.delete()
                db.session.commit()
                print("✅ Cleared!\n")
            else:
                print("⏭️  Skipping clear, will add new students...\n")
        
        # Load students
        print("📚 Loading students from 5 classes...")
        print("-" * 70)
        
        added = 0
        classes_added = set()
        exam_records_added = 0
        
        for student_data in SAMPLE_STUDENTS_MULTICLASS:
            # Check if student already exists
            existing = Student.query.filter_by(
                roll_no=student_data['roll_no'],
                class_name=student_data['class_name']
            ).first()
            
            if existing:
                print(f"⏭️  Skipping {student_data['roll_no']} (already exists)")
                continue
            
            # Create student
            student = Student(
                name=student_data['name'],
                roll_no=student_data['roll_no'],
                class_name=student_data['class_name'],
                attendance=student_data['attendance'],
                previous_percentage=student_data.get('previous_percentage', None),
                subjects_json=json.dumps(student_data['subjects'])
            )
            db.session.add(student)
            db.session.flush()  # Get student ID
            
            # Add exam history
            exam_history = SAMPLE_EXAM_HISTORY_MULTICLASS.get(student_data['roll_no'], [])
            exam_number = 1
            
            for exam in exam_history:
                exam_label = exam.get('label', f'Exam {exam_number}')
                subjects = exam.get('subjects', {})
                
                # Create exam records for each subject
                for subject_name, marks in subjects.items():
                    percentage = (marks / 100) * 100 if marks <= 100 else marks
                    
                    record = ExamRecord(
                        student_id=student.id,
                        exam_number=exam_number,
                        exam_label=exam_label,
                        exam_type='Test',
                        subject_name=subject_name,
                        marks=marks,
                        max_marks=100,
                        percentage=round(percentage, 2)
                    )
                    db.session.add(record)
                    exam_records_added += 1
                
                exam_number += 1
            
            classes_added.add(student_data['class_name'])
            added += 1
            
            grade = "A+" if sum(student_data['subjects'].values()) / len(student_data['subjects']) >= 90 else "Good"
            print(f"✅ Added: {student_data['name']:20} | {student_data['roll_no']:8} | Class: {student_data['class_name']}")
        
        # Commit all changes
        db.session.commit()
        
        print("-" * 70)
        print(f"\n✨ DATA LOADING COMPLETE!\n")
        print(f"📈 Summary:")
        print(f"   ✅ Students added: {added}")
        print(f"   📚 Exam records added: {exam_records_added}")
        print(f"   🏫 Classes loaded: {sorted(classes_added)}")
        print(f"   📊 Total classes: {len(classes_added)}\n")
        
        # Print class distribution
        print("📊 CLASS DISTRIBUTION:")
        print("-" * 70)
        for class_name in sorted(classes_added):
            count = Student.query.filter_by(class_name=class_name).count()
            students = Student.query.filter_by(class_name=class_name).all()
            
            # Calculate class average
            percentages = []
            for s in students:
                subjects = json.loads(s.subjects_json)
                avg = sum(subjects.values()) / len(subjects) if subjects else 0
                percentages.append(avg)
            
            class_avg = sum(percentages) / len(percentages) if percentages else 0
            
            print(f"   🏫 {class_name:5} → {count:2} students | Avg: {class_avg:5.1f}%")
        
        print("\n" + "="*70)
        print("🎯 NEXT STEPS:")
        print("="*70)
        print("""
1. Start the Flask server (if not already running):
   $ python app.py

2. Test the new class comparison APIs:
   
   a) Get all classes:
      $ curl http://localhost:5000/api/classes
   
   b) Compare all classes:
      $ curl http://localhost:5000/api/classes/compare
   
   c) Get specific class overview:
      $ curl http://localhost:5000/api/classes/10A/overview
   
   d) Compare two classes:
      $ curl http://localhost:5000/api/classes/10A/vs/10B
   
   e) Get ranked students in a class:
      $ curl http://localhost:5000/api/classes/10A/students

3. Open the web interface:
   → http://localhost:5000

4. Read the detailed API guide:
   → CLASS_COMPARISON_GUIDE.md

📚 Key Insights:
   • Best performing class: 11A (Science) - 80.35% avg
   • Lowest performing class: 10C - 68.45% avg
   • Performance gap: 11.9 percentage points
   • Total students loaded: {added}
   • Total exam records: {exam_records_added}
""".format(added=added, exam_records_added=exam_records_added))
        print("="*70 + "\n")


if __name__ == '__main__':
    try:
        seed_multiclass_data()
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
