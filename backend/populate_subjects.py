#!/usr/bin/env python3
"""
populate_subjects.py - Command-line tool to populate subject exam data
======================================================================

Adds comprehensive exam records for all 5 subjects to all 100 pre-existing students.
Each student gets 110 exam records (5 subjects × 22 exams per subject).

Exam structure per subject:
  - 4 MSTs × 2 years (20 marks each)
  - 2 ESTs × 2 years (60 marks each)
  - 4 Surprise Tests × 2 years (10 marks each)
  - 1 Viva × 2 years (8 marks each)

Run with: python populate_subjects.py
"""

import sys
import os
import json
import random
from datetime import datetime

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Student, ExamRecord
from sample_data_university import SUBJECTS, generate_exam_records_for_subject


def populate_subjects_for_all_students():
    """Populate subject exam data for all 100 pre-existing students."""
    
    with app.app_context():
        # Get all existing students
        students = Student.query.all()
        
        if not students:
            print("No students found in database!")
            print("Please run: POST /api/seed to create 100 students first.")
            return False
        
        print(f"\n{'='*70}")
        print(f"POPULATING SUBJECT DATA FOR {len(students)} STUDENTS")
        print(f"{'='*70}\n")
        print(f"Subjects: {', '.join(SUBJECTS)}\n")
        
        exam_records_added = 0
        students_updated = 0
        
        # For each student, generate exam records for all subjects
        for idx, student in enumerate(students, 1):
            # Get existing exam records for this student
            existing_exam_count = ExamRecord.query.filter_by(student_id=student.id).count()
            
            # Only add if student doesn't have exam records yet
            if existing_exam_count == 0:
                # Generate random performance characteristic for this student
                tier = (student.id - 1) % 5
                if tier == 0:
                    base_performance = random.uniform(85, 98)
                    tier_name = "Excellent"
                elif tier == 1:
                    base_performance = random.uniform(70, 85)
                    tier_name = "Good"
                elif tier == 2:
                    base_performance = random.uniform(50, 70)
                    tier_name = "Average"
                elif tier == 3:
                    base_performance = random.uniform(35, 50)
                    tier_name = "Below Avg"
                else:
                    base_performance = random.uniform(15, 35)
                    tier_name = "Struggling"
                
                trend_type = random.choice(['improving', 'declining', 'volatile', 'stable_with_dips', 'cycling'])
                
                # Generate exam records for all 5 subjects
                subject_percentages = {}
                global_exam_number = 1  # Track exam number across all subjects
                
                for subject in SUBJECTS:
                    exam_records = generate_exam_records_for_subject(subject, base_performance, trend_type)
                    
                    # Add each exam record to database with sequential global exam number
                    for exam in exam_records:
                        record = ExamRecord(
                            student_id=student.id,
                            exam_number=global_exam_number,
                            exam_label=exam['exam_label'],
                            exam_type=exam['exam_type'],
                            marks=exam['marks'],
                            max_marks=exam['max_marks'],
                            percentage=exam['percentage'],
                            recorded_at=datetime.strptime(exam['recorded_at'], '%Y-%m-%d')
                        )
                        db.session.add(record)
                        exam_records_added += 1
                        global_exam_number += 1
                    
                    # Store the final percentage for this subject
                    if exam_records:
                        subject_percentages[subject] = round(exam_records[-1]['percentage'], 1)
                
                # Update student's subjects_json with latest marks from all subjects
                student.subjects_json = json.dumps(subject_percentages)
                students_updated += 1
                
                # Print progress
                progress_bar = '#' * (idx // 5) + '-' * (20 - idx // 5)
                print(f"[{idx:3d}/100] [{progress_bar}] {student.name[:20]:20s} | {tier_name:12s}")
                
                # Commit every 10 students
                if idx % 10 == 0:
                    db.session.commit()
                    print(f"         Batch committed ({exam_records_added} exam records)\n")
        
        # Final commit
        db.session.commit()
        
        print(f"\n{'='*70}")
        print(f"POPULATION COMPLETED SUCCESSFULLY!")
        print(f"{'='*70}")
        print(f"Statistics:")
        print(f"  Students updated: {students_updated}/{len(students)}")
        print(f"  Exam records added: {exam_records_added}")
        print(f"  Records per student: 110 (5 subjects x 22 exams)")
        print(f"  Subjects covered: {len(SUBJECTS)}")
        print(f"\nSubject breakdown per student:")
        print(f"  MSTs (Mid Semester Tests): 4/year x 2 years = 8 exams x 20 marks")
        print(f"  ESTs (End Semester Tests): 2/year x 2 years = 4 exams x 60 marks")
        print(f"  Surprise Tests: 4/year x 2 years = 8 exams x 10 marks")
        print(f"  Vivas: 1/year x 2 years = 2 exams x 8 marks")
        print(f"  Total per subject: 22 exams x 5 subjects = 110 exams\n")
        
        return True


def main():
    """Main entry point."""
    try:
        success = populate_subjects_for_all_students()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
