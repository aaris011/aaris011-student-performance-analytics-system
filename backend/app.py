"""
Student Performance Analysis System - Flask Backend
====================================================
Main API server handling all student data operations.
Run with: python app.py
"""

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import json
import os
import io
import random
from datetime import datetime
from database import db, Student, Subject, ExamRecord, init_db
from analytics import (
    calculate_stats, assign_grade, identify_weak_subjects,
    get_performance_trend, compare_with_class_average, rank_students
)
from pdf_generator import generate_pdf_report
from predictor import predict_performance, predict_performance_for_subject

# ── App Setup ──────────────────────────────────────────────────────────────────
# Get the folder paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), 'frontend')
INSTANCE_DIR = os.path.join(os.path.dirname(BASE_DIR), 'instance')

# Make sure instance directory exists
os.makedirs(INSTANCE_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='', instance_path=INSTANCE_DIR)
CORS(app)  # Allow frontend to talk to this backend

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(INSTANCE_DIR, "students.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ── Static Routes ──────────────────────────────────────────────────────────────

@app.route('/')
def serve_index():
    """Serve the main frontend HTML file."""
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve CSS, JS, and other static files from the frontend folder."""
    return send_from_directory(FRONTEND_DIR, filename)

# ── API Routes ─────────────────────────────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({'status': 'ok', 'message': 'Server is running!'})


@app.route('/api/subjects', methods=['GET'])
def get_all_subjects():
    """Get all unique subjects from exam records."""
    exam_records = ExamRecord.query.all()
    subjects = set()
    for record in exam_records:
        if record.subject_name:
            subjects.add(record.subject_name)
    return jsonify({'subjects': sorted(list(subjects))})


@app.route('/api/students/by-subject/<subject>', methods=['GET'])
def get_students_by_subject(subject):
    """Fetch all students who have exam records for a specific subject."""
    # Find all exam records for this subject
    exam_records = ExamRecord.query.filter_by(subject_name=subject).all()
    
    # Get unique student IDs from these records
    student_ids = set(record.student_id for record in exam_records)
    
    # Fetch student data
    students = Student.query.filter(Student.id.in_(student_ids)).all() if student_ids else []
    
    result = []
    for s in students:
        # Calculate average percentage for this student in this specific subject
        subject_records = ExamRecord.query.filter_by(student_id=s.id, subject_name=subject).all()
        if subject_records:
            avg_percentage = sum(r.percentage for r in subject_records) / len(subject_records)
        else:
            avg_percentage = 0
            
        result.append({
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'class_name': s.class_name,
            'attendance': s.attendance,
            'percentage': round(avg_percentage, 2),
            'exam_count': len(subject_records)
        })
    
    # Sort by percentage descending
    result.sort(key=lambda x: x['percentage'], reverse=True)
    
    return jsonify({'students': result, 'count': len(result), 'subject': subject})



@app.route('/api/students', methods=['GET'])
def get_all_students():
    """Fetch all students with their computed stats."""
    students = Student.query.all()
    result = []
    for s in students:
        stats = calculate_stats(s.subjects_dict())
        result.append({
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'class_name': s.class_name,
            'section': s.section,
            'attendance': s.attendance,
            'subjects': s.subjects_dict(),
            **stats  # total, average, percentage, grade
        })

    # Rank students by percentage
    ranked = rank_students(result)
    return jsonify({'students': ranked, 'count': len(ranked)})


@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Fetch a single student's full report."""
    s = Student.query.get_or_404(student_id)
    subjects = s.subjects_dict()
    stats = calculate_stats(subjects)
    all_students = Student.query.all()

    # Build full report object
    report = {
        'id': s.id,
        'name': s.name,
        'roll_no': s.roll_no,
        'class_name': s.class_name,
        'attendance': s.attendance,
        'subjects': subjects,
        **stats,
        'weak_subjects': identify_weak_subjects(subjects, threshold=40),
        'performance_trend': get_performance_trend(s.previous_percentage, stats['percentage']),
        'class_comparison': compare_with_class_average(stats['percentage'], all_students),
        'insights': generate_insights(s, subjects, stats)
    }
    return jsonify(report)


@app.route('/api/students', methods=['POST'])
def add_student():
    """Add a new student with their marks."""
    data = request.get_json()

    # Validate required fields
    required = ['name', 'roll_no', 'class_name', 'attendance', 'subjects']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400

    # Set default section if not provided
    section = data.get('section', 'A')

    # Check for duplicate roll number in same class
    existing = Student.query.filter_by(
        roll_no=data['roll_no'], class_name=data['class_name']
    ).first()
    if existing:
        return jsonify({'error': 'Roll number already exists in this class'}), 409

    # Create student record
    student = Student(
        name=data['name'],
        roll_no=data['roll_no'],
        class_name=data['class_name'],
        section=section,
        attendance=data['attendance'],
        previous_percentage=data.get('previous_percentage', None),
        subjects_json=json.dumps(data['subjects'])
    )
    db.session.add(student)
    db.session.commit()

    stats = calculate_stats(data['subjects'])
    return jsonify({
        'message': 'Student added successfully!',
        'id': student.id,
        **stats
    }), 201


@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update an existing student's data."""
    s = Student.query.get_or_404(student_id)
    data = request.get_json()

    # Save current percentage as "previous" before updating
    old_stats = calculate_stats(s.subjects_dict())
    s.previous_percentage = old_stats['percentage']

    # Update fields
    s.name = data.get('name', s.name)
    s.attendance = data.get('attendance', s.attendance)
    if 'subjects' in data:
        s.subjects_json = json.dumps(data['subjects'])

    db.session.commit()
    return jsonify({'message': 'Student updated successfully!'})


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Remove a student record."""
    s = Student.query.get_or_404(student_id)
    db.session.delete(s)
    db.session.commit()
    return jsonify({'message': 'Student deleted successfully!'})


@app.route('/api/students/<int:student_id>/pdf', methods=['GET'])
def export_pdf(student_id):
    """Generate and download a PDF report card."""
    s = Student.query.get_or_404(student_id)
    subjects = s.subjects_dict()
    stats = calculate_stats(subjects)
    all_students = Student.query.all()

    report_data = {
        'name': s.name,
        'roll_no': s.roll_no,
        'class_name': s.class_name,
        'attendance': s.attendance,
        'subjects': subjects,
        **stats,
        'weak_subjects': identify_weak_subjects(subjects, threshold=40),
        'performance_trend': get_performance_trend(s.previous_percentage, stats['percentage']),
        'class_comparison': compare_with_class_average(stats['percentage'], all_students),
        'generated_at': datetime.now().strftime('%d %B %Y, %I:%M %p')
    }

    pdf_buffer = generate_pdf_report(report_data)
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"report_{s.name.replace(' ', '_')}_{s.roll_no}.pdf"
    )


@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Aggregate stats for the main dashboard."""
    students = Student.query.all()
    if not students:
        return jsonify({'message': 'No students found', 'data': {}})

    all_stats = []
    subject_totals = {}

    for s in students:
        subjects = s.subjects_dict()
        stats = calculate_stats(subjects)
        all_stats.append(stats['percentage'])

        # Accumulate subject-wise marks for class avg
        for subj, mark in subjects.items():
            subject_totals.setdefault(subj, []).append(mark)

    class_avg = sum(all_stats) / len(all_stats)
    subject_averages = {
        subj: round(sum(marks) / len(marks), 1)
        for subj, marks in subject_totals.items()
    }

    # Grade distribution count
    grade_dist = {'A+': 0, 'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
    for pct in all_stats:
        grade = assign_grade(pct)
        grade_dist[grade] = grade_dist.get(grade, 0) + 1

    return jsonify({
        'total_students': len(students),
        'class_average': round(class_avg, 1),
        'highest_score': round(max(all_stats), 1),
        'lowest_score': round(min(all_stats), 1),
        'subject_averages': subject_averages,
        'grade_distribution': grade_dist,
        'pass_rate': round(sum(1 for p in all_stats if p >= 33) / len(all_stats) * 100, 1)
    })


@app.route('/api/sections', methods=['GET'])
def get_all_sections():
    """Get list of all sections in the database."""
    sections = db.session.query(Student.section).distinct().all()
    section_list = sorted([s[0] for s in sections if s[0]])
    return jsonify({'sections': section_list})


@app.route('/api/sections/compare', methods=['GET'])
def compare_sections():
    """Compare performance between two sections.
    
    Query Parameters:
        section1 (required): First section to compare (e.g., 'A')
        section2 (required): Second section to compare (e.g., 'B')
    
    Returns: Comparative stats for both sections including average, grade distribution, etc.
    """
    section1 = request.args.get('section1', None)
    section2 = request.args.get('section2', None)
    
    if not section1 or not section2:
        return jsonify({'error': 'Both section1 and section2 parameters are required'}), 400
    
    if section1 == section2:
        return jsonify({'error': 'Cannot compare a section with itself'}), 400
    
    # Get students in each section
    students_s1 = Student.query.filter_by(section=section1).all()
    students_s2 = Student.query.filter_by(section=section2).all()
    
    if not students_s1:
        return jsonify({'error': f'Section {section1} not found'}), 404
    if not students_s2:
        return jsonify({'error': f'Section {section2} not found'}), 404
    
    def calculate_section_stats(students):
        """Helper to calculate stats for a group of students."""
        all_stats = []
        subject_totals = {}
        
        for s in students:
            subjects = s.subjects_dict()
            stats = calculate_stats(subjects)
            all_stats.append(stats['percentage'])
            
            for subj, mark in subjects.items():
                subject_totals.setdefault(subj, []).append(mark)
        
        # Grade distribution
        grade_dist = {'A+': 0, 'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
        for pct in all_stats:
            grade = assign_grade(pct)
            grade_dist[grade] = grade_dist.get(grade, 0) + 1
        
        subject_averages = {
            subj: round(sum(marks) / len(marks), 1)
            for subj, marks in subject_totals.items()
        }
        
        return {
            'total_students': len(students),
            'average_percentage': round(sum(all_stats) / len(all_stats), 1),
            'highest_score': round(max(all_stats), 1),
            'lowest_score': round(min(all_stats), 1),
            'average_attendance': round(sum(s.attendance for s in students) / len(students), 1),
            'subject_averages': subject_averages,
            'grade_distribution': grade_dist,
            'pass_rate': round(sum(1 for p in all_stats if p >= 33) / len(all_stats) * 100, 1)
        }
    
    stats_s1 = calculate_section_stats(students_s1)
    stats_s2 = calculate_section_stats(students_s2)
    
    # Calculate difference (section1 - section2)
    difference = {
        'average_percentage': round(stats_s1['average_percentage'] - stats_s2['average_percentage'], 1),
        'average_attendance': round(stats_s1['average_attendance'] - stats_s2['average_attendance'], 1),
        'pass_rate': round(stats_s1['pass_rate'] - stats_s2['pass_rate'], 1)
    }
    
    return jsonify({
        'section1': section1,
        'section2': section2,
        'stats_section1': stats_s1,
        'stats_section2': stats_s2,
        'difference': difference
    })


@app.route('/api/students/compare', methods=['GET'])
def compare_students():
    """Compare performance between two students.
    
    Query Parameters:
        student1 (required): ID of first student
        student2 (required): ID of second student
    
    Returns: Comparative stats for both students including marks, grades, percentages, etc.
    """
    student1_id = request.args.get('student1', None)
    student2_id = request.args.get('student2', None)
    
    if not student1_id or not student2_id:
        return jsonify({'error': 'Both student1 and student2 parameters are required'}), 400
    
    try:
        student1_id = int(student1_id)
        student2_id = int(student2_id)
    except ValueError:
        return jsonify({'error': 'Student IDs must be integers'}), 400
    
    if student1_id == student2_id:
        return jsonify({'error': 'Cannot compare a student with themselves'}), 400
    
    # Get students
    student1 = Student.query.get(student1_id)
    student2 = Student.query.get(student2_id)
    
    if not student1:
        return jsonify({'error': f'Student with ID {student1_id} not found'}), 404
    if not student2:
        return jsonify({'error': f'Student with ID {student2_id} not found'}), 404
    
    def calculate_student_stats(student):
        """Helper to calculate stats for a single student."""
        subjects = student.subjects_dict()
        stats = calculate_stats(subjects)
        
        return {
            'id': student.id,
            'name': student.name,
            'roll_no': student.roll_no,
            'section': student.section,
            'percentage': stats['percentage'],
            'grade': assign_grade(stats['percentage']),
            'attendance': student.attendance,
            'previous_percentage': student.previous_percentage,
            'subjects': subjects,
            'subject_marks': [
                {'subject': subj, 'mark': mark}
                for subj, mark in sorted(subjects.items())
            ],
            'weak_subjects': identify_weak_subjects(subjects),
            'performance_trend': get_performance_trend(student.previous_percentage, stats['percentage'])
        }
    
    stats_s1 = calculate_student_stats(student1)
    stats_s2 = calculate_student_stats(student2)
    
    # Calculate differences (student1 - student2)
    subject_diffs = {}
    for subj in stats_s1['subjects'].keys():
        diff = (stats_s1['subjects'].get(subj, 0) - stats_s2['subjects'].get(subj, 0))
        subject_diffs[subj] = {'difference': round(diff, 1), 'direction': 'higher' if diff > 0 else 'lower' if diff < 0 else 'equal'}
    
    difference = {
        'percentage': round(stats_s1['percentage'] - stats_s2['percentage'], 1),
        'attendance': round(stats_s1['attendance'] - stats_s2['attendance'], 1),
        'previous_percentage': round(stats_s1['previous_percentage'] - stats_s2['previous_percentage'], 1),
        'subjects': subject_diffs
    }
    
    return jsonify({
        'student1': stats_s1,
        'student2': stats_s2,
        'difference': difference
    })


# ── Exam History Routes ────────────────────────────────────────────────────────

@app.route('/api/students/<int:student_id>/exams', methods=['GET'])
def get_exam_history(student_id):
    """Return exam records for a student, optionally filtered by subject.
    
    Query Parameters:
        subject (optional): Filter exams by subject name
                           If omitted or 'overall', returns all exams
    """
    Student.query.get_or_404(student_id)
    
    # Get subject filter from query parameter
    subject = request.args.get('subject', None)
    
    # Build query
    query = ExamRecord.query.filter_by(student_id=student_id)
    
    # Filter by subject if specified and not 'overall'
    if subject and subject.lower() != 'overall':
        query = query.filter_by(subject_name=subject)
    
    records = query.order_by(ExamRecord.exam_number).all()
    
    return jsonify([{
        'id':          r.id,
        'exam_number': r.exam_number,
        'exam_label':  r.exam_label,
        'exam_type':   r.exam_type,
        'marks':       r.marks,
        'max_marks':   r.max_marks,
        'percentage':  r.percentage,
        'subject_name': r.subject_name,
        'recorded_at': r.recorded_at.strftime('%d %b %Y') if r.recorded_at else '',
        'subjects':    {}  # For backward compatibility
    } for r in records])


@app.route('/api/students/<int:student_id>/exams', methods=['POST'])
def add_exam_record(student_id):
    """
    Add a new past exam record for a student.
    New format: { "exam_label": "Year 1 - MST 1", "exam_type": "MST", "marks": 18, "max_marks": 20 }
    Legacy format: { "exam_label": "Exam 1", "subjects": {"Math": 72, ...} }
    The exam_number is auto-assigned as max(existing) + 1.
    """
    s = Student.query.get_or_404(student_id)
    data = request.get_json()

    # Auto-assign sequential exam number
    last = ExamRecord.query.filter_by(student_id=student_id)\
                           .order_by(ExamRecord.exam_number.desc()).first()
    exam_number = (last.exam_number + 1) if last else 1
    exam_label = data.get('exam_label', f'Exam {exam_number}')
    exam_type = data.get('exam_type', 'General')
    
    # Handle legacy format with subjects
    if 'subjects' in data:
        subjects = data['subjects']
        stats = calculate_stats(subjects)
        marks = stats['total']
        max_marks = stats['max_total']
        percentage = stats['percentage']
    else:
        # New format
        marks = data.get('marks', 0)
        max_marks = data.get('max_marks', 100)
        percentage = (marks / max_marks * 100) if max_marks > 0 else 0

    record = ExamRecord(
        student_id=student_id,
        exam_number=exam_number,
        exam_label=exam_label,
        exam_type=exam_type,
        marks=marks,
        max_marks=max_marks,
        percentage=round(percentage, 2)
    )
    db.session.add(record)

    # Also update student's previous_percentage to the one before this
    if last:
        s.previous_percentage = last.percentage
    db.session.commit()

    return jsonify({
        'message': f'Exam record added ({exam_label})',
        'exam_number': exam_number,
        'percentage': round(percentage, 2),
        'grade': assign_grade(percentage)
    }), 201


@app.route('/api/students/<int:student_id>/exams/<int:record_id>', methods=['DELETE'])
def delete_exam_record(student_id, record_id):
    """Delete a specific exam record."""
    rec = ExamRecord.query.filter_by(id=record_id, student_id=student_id).first_or_404()
    db.session.delete(rec)
    db.session.commit()
    return jsonify({'message': 'Exam record deleted.'})


# ── Prediction Route ───────────────────────────────────────────────────────────

@app.route('/api/students/<int:student_id>/predict', methods=['GET'])
def predict_student(student_id):
    """
    Run ML prediction on this student's exam history.
    
    Supports two prediction modes:
    1. OVERALL (default): Predict overall performance across all subjects
       Usage: GET /api/students/<id>/predict
       
    2. SUBJECT-SPECIFIC: Predict performance for ONE subject only
       Usage: GET /api/students/<id>/predict?subject=Operating+System
       
    Query Parameters:
        subject (optional): Subject name to predict for
                           If omitted, predicts overall performance
                           
    Returns predicted next-exam percentage, grade, subject-wise predictions,
    trend direction, risk level, and study recommendations.
    """
    Student.query.get_or_404(student_id)
    records = ExamRecord.query.filter_by(student_id=student_id)\
                              .order_by(ExamRecord.exam_number).all()
    
    # Check if subject parameter is provided
    subject = request.args.get('subject', None)
    
    if subject:
        # Subject-specific prediction
        result = predict_performance_for_subject(records, subject)
    else:
        # Overall prediction across all subjects
        result = predict_performance(records)
    
    return jsonify(result)


@app.route('/api/populate-subjects', methods=['POST'])
def populate_subject_data():
    """
    Add subject data (exam records) for all existing students.
    Generates 110 exam records per student (5 subjects × 22 exams per subject).
    Exam structure per subject:
    - 4 MSTs × 2 years (20 marks each)
    - 2 ESTs × 2 years (60 marks each)  
    - 4 Surprise Tests × 2 years (10 marks each)
    - 1 Viva × 2 years (8 marks each)
    = 11 exams per year × 2 years = 22 exams per subject
    Will overwrite existing exam records for all students.
    """
    try:
        import random
        from sample_data_university import SUBJECTS, generate_exam_records_for_subject
    except ImportError:
        return jsonify({'error': 'sample_data_university module not found'}), 500
    
    # Get all existing students
    students = Student.query.all()
    
    if not students:
        return jsonify({'error': 'No students found in database. Seed the database first.'}), 400
    
    exam_records_added = 0
    students_updated = 0
    records_deleted = 0
    
    # For each student, delete old exam records and generate new ones for all subjects
    for student in students:
        # Delete all existing exam records for this student
        old_records = ExamRecord.query.filter_by(student_id=student.id).all()
        for record in old_records:
            db.session.delete(record)
            records_deleted += 1
    
    db.session.commit()
    
    # Now add fresh exam records for all students and all subjects
    for student in students:
        # Generate random performance characteristic for this student
        tier = (student.id - 1) % 5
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
                    subject_name=subject,  # Store the subject name for subject-specific predictions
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
    
    db.session.commit()
    
    return jsonify({
        'message': f'✅ Subject data populated successfully!',
        'students_updated': students_updated,
        'exam_records_added': exam_records_added,
        'records_deleted': records_deleted,
        'expected_records_per_student': 110,
        'total_students': len(students),
        'subjects_covered': len(SUBJECTS)
    })


@app.route('/api/seed', methods=['POST'])
def seed_database():
    """Load all 75 sample students with 2 years of exam history and 5 subjects ONLY.
    
    Ensures:
    - All students have ONLY these 5 subjects: Competitive Coding, DAA, Fullstack Development, Operating System, Java
    - Each student has 2 years (4 semesters) of exam records
    """
    try:
        # Clear existing data
        db.session.query(ExamRecord).delete()
        db.session.query(Student).delete()
        db.session.commit()
        
        from sample_data import SAMPLE_STUDENTS, STUDENT_EXAM_HISTORY
        
        if not SAMPLE_STUDENTS:
            return jsonify({'error': 'No sample students available'}), 500
        
        added = 0
        total_exams = 0
        
        # Load ALL students with their exam records
        for s_data in SAMPLE_STUDENTS:
            try:
                roll_no = s_data.get('roll_no')
                class_name = s_data.get('class_name')
                subj_dict = s_data.get('subjects', {})
                
                # Ensure only 5 subjects
                REQUIRED_SUBJECTS = [
                    "Competitive Coding", "DAA", "Fullstack Development", 
                    "Operating System", "Java"
                ]
                
                # Filter to only required subjects
                filtered_subjects = {k: v for k, v in subj_dict.items() if k in REQUIRED_SUBJECTS}
                
                # If missing subjects, add with random marks
                for subj in REQUIRED_SUBJECTS:
                    if subj not in filtered_subjects:
                        filtered_subjects[subj] = random.randint(50, 85)
                
                student = Student(
                    name=s_data['name'],
                    roll_no=roll_no,
                    class_name=class_name,
                    section=s_data.get('section', 'A'),
                    attendance=float(s_data['attendance']),
                    previous_percentage=float(s_data.get('previous_percentage', 0)) if s_data.get('previous_percentage') else None,
                    subject="Competitive Coding",
                    subjects_json=json.dumps(filtered_subjects)
                )
                db.session.add(student)
                db.session.flush()
                
                # Add ALL exam records for this student (2 years)
                exam_records = STUDENT_EXAM_HISTORY.get(roll_no, [])
                for exam_data in exam_records:
                    # Ensure exam is for one of the 5 subjects
                    if exam_data.get('subject_name') in REQUIRED_SUBJECTS:
                        record = ExamRecord(
                            student_id=student.id,
                            exam_number=exam_data['exam_number'],
                            exam_label=exam_data['exam_label'],
                            exam_type=exam_data['exam_type'],
                            subject_name=exam_data['subject_name'],
                            marks=float(exam_data['marks']),
                            max_marks=float(exam_data['max_marks']),
                            percentage=float(exam_data['percentage'])
                        )
                        db.session.add(record)
                        total_exams += 1
                
                added += 1
                
            except Exception as e:
                print(f"❌ Error processing student {s_data.get('roll_no')}: {str(e)}")
                db.session.rollback()
                raise
        
        db.session.commit()
        
        return jsonify({
            'message': f'✅ Successfully loaded {added} students with 2-year exam records!',
            'students_loaded': added,
            'total_exam_records': total_exams,
            'average_exams_per_student': round(total_exams / added, 1) if added > 0 else 0,
            'subjects': ["Competitive Coding", "DAA", "Fullstack Development", "Operating System", "Java"],
            'duration': '2 years (4 semesters)',
            'status': 'ready'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Seed error: {str(e)}'}), 500


@app.route('/api/reset-and-seed', methods=['POST'])
def reset_and_seed():
    """DESTRUCTIVE: Delete all data and reload with fresh students.
    
    Use this to ensure a clean state with:
    - 75 students
    - 5 subjects per student (Competitive Coding, DAA, Fullstack Development, Operating System, Java)
    - 2 years of exam records per student
    """
    try:
        # Delete everything
        db.session.query(ExamRecord).delete()
        db.session.query(Student).delete()
        db.session.query(Subject).delete()
        db.session.commit()
        
        from sample_data import SAMPLE_STUDENTS, STUDENT_EXAM_HISTORY
        
        REQUIRED_SUBJECTS = [
            "Competitive Coding", "DAA", "Fullstack Development", 
            "Operating System", "Java"
        ]
        
        added = 0
        total_exams = 0
        
        # Load ALL students
        for s_data in SAMPLE_STUDENTS:
            try:
                roll_no = s_data.get('roll_no')
                class_name = s_data.get('class_name')
                subj_dict = s_data.get('subjects', {})
                
                # Filter to only required subjects
                filtered_subjects = {k: v for k, v in subj_dict.items() if k in REQUIRED_SUBJECTS}
                
                # Add missing subjects
                for subj in REQUIRED_SUBJECTS:
                    if subj not in filtered_subjects:
                        filtered_subjects[subj] = random.randint(50, 85)
                
                student = Student(
                    name=s_data['name'],
                    roll_no=roll_no,
                    class_name=class_name,
                    section=s_data.get('section', 'A'),
                    attendance=float(s_data['attendance']),
                    previous_percentage=float(s_data.get('previous_percentage', 0)) if s_data.get('previous_percentage') else None,
                    subject="Competitive Coding",
                    subjects_json=json.dumps(filtered_subjects)
                )
                db.session.add(student)
                db.session.flush()
                
                # Add exam records
                exam_records = STUDENT_EXAM_HISTORY.get(roll_no, [])
                for exam_data in exam_records:
                    if exam_data.get('subject_name') in REQUIRED_SUBJECTS:
                        record = ExamRecord(
                            student_id=student.id,
                            exam_number=exam_data['exam_number'],
                            exam_label=exam_data['exam_label'],
                            exam_type=exam_data['exam_type'],
                            subject_name=exam_data['subject_name'],
                            marks=float(exam_data['marks']),
                            max_marks=float(exam_data['max_marks']),
                            percentage=float(exam_data['percentage'])
                        )
                        db.session.add(record)
                        total_exams += 1
                
                added += 1
                
            except Exception as e:
                print(f"❌ Error processing student: {str(e)}")
                db.session.rollback()
                raise
        
        db.session.commit()
        
        return jsonify({
            'message': f'✅ Database reset and reloaded successfully!',
            'students_loaded': added,
            'total_exam_records': total_exams,
            'average_exams_per_student': round(total_exams / added, 1) if added > 0 else 0,
            'subjects': REQUIRED_SUBJECTS,
            'status': 'Database is now clean and ready!'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Reset/Seed error: {str(e)}'}), 500


@app.route('/api/verify-subjects', methods=['GET'])
def verify_subjects():
    """Verify that all students have ONLY the 5 required subjects and 2 years of records.
    
    Returns:
    - students_total: Total number of students
    - all_have_required_subjects: Whether all students have the 5 subjects
    - all_have_2year_records: Whether all students have 2-year exam history
    - students_with_issues: List of students missing subjects or records
    - summary: Overall status
    """
    try:
        students = Student.query.all()
        REQUIRED_SUBJECTS = {"Competitive Coding", "DAA", "Fullstack Development", "Operating System", "Java"}
        
        students_with_issues = []
        total_exam_records = 0
        
        for student in students:
            student_subjects = set(student.subjects_dict().keys())
            exam_records = ExamRecord.query.filter_by(student_id=student.id).all()
            
            issues = []
            
            # Check for missing subjects
            missing = REQUIRED_SUBJECTS - student_subjects
            if missing:
                issues.append(f"Missing subjects: {', '.join(missing)}")
            
            # Check for extra subjects
            extra = student_subjects - REQUIRED_SUBJECTS
            if extra:
                issues.append(f"Extra subjects: {', '.join(extra)}")
            
            # Check for 2-year records (should have ~44-50 exam records)
            if len(exam_records) < 40:
                issues.append(f"Insufficient exam records: {len(exam_records)} (expected ~44-50 for 2 years)")
            
            total_exam_records += len(exam_records)
            
            if issues:
                students_with_issues.append({
                    'id': student.id,
                    'name': student.name,
                    'roll_no': student.roll_no,
                    'subjects': list(student_subjects),
                    'exam_records': len(exam_records),
                    'issues': issues
                })
        
        all_ok = len(students_with_issues) == 0
        
        return jsonify({
            'students_total': len(students),
            'all_have_required_subjects': all_ok,
            'all_have_2year_records': all_ok,
            'total_exam_records': total_exam_records,
            'average_records_per_student': round(total_exam_records / len(students), 1) if students else 0,
            'required_subjects': list(REQUIRED_SUBJECTS),
            'students_with_issues': students_with_issues,
            'summary': f'✅ All {len(students)} students are properly configured!' if all_ok else f'⚠️ {len(students_with_issues)} students have issues'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Verification error: {str(e)}'}), 500




@app.route('/api/migrate-subjects', methods=['POST'])
def migrate_subjects_endpoint():
    """Migrate all students to have the 5 required subjects:
    Competitive Coding, DAA, Fullstack Development, Operating System, Java"""
    
    try:
        students = Student.query.all()
        
        if not students:
            return jsonify({'message': '✅ No students to migrate. New data will use the 5 subjects.', 'students_updated': 0}), 200
        
        NEW_SUBJECTS = [
            "Competitive Coding",
            "DAA",
            "Fullstack Development",
            "Operating System",
            "Java"
        ]
        
        updated_count = 0
        exam_records_removed = 0
        
        for student in students:
            # Get current subjects
            current_subjects = student.subjects_dict()
            
            # Create new subjects dict with only the 5 required subjects
            new_subjects = {}
            for subject in NEW_SUBJECTS:
                # Try to preserve existing marks if subject exists
                if subject in current_subjects:
                    new_subjects[subject] = current_subjects[subject]
                else:
                    # Generate random marks for new subjects
                    base_mark = random.randint(50, 85)
                    new_subjects[subject] = base_mark
            
            # Update student's subjects_json
            student.subjects_json = json.dumps(new_subjects)
            student.subject = NEW_SUBJECTS[0]  # Set primary subject
            db.session.add(student)
            
            # Remove exam records for subjects no longer needed
            old_subjects_to_remove = set(current_subjects.keys()) - set(NEW_SUBJECTS)
            if old_subjects_to_remove:
                removed = ExamRecord.query.filter(
                    ExamRecord.student_id == student.id,
                    ExamRecord.subject_name.in_(old_subjects_to_remove)
                ).delete()
                exam_records_removed += removed
            
            updated_count += 1
        
        # Commit all changes
        db.session.commit()
        
        return jsonify({
            'message': '✅ All students successfully migrated to the 5 required subjects!',
            'students_updated': updated_count,
            'exam_records_removed': exam_records_removed,
            'subjects': NEW_SUBJECTS
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Migration error: {str(e)}'}), 500


# ── CLASS COMPARISON & ANALYTICS ROUTES ────────────────────────────────────────

@app.route('/api/classes', methods=['GET'])
def get_classes():
    """Get list of all classes with basic info."""
    students = Student.query.all()
    
    # Get unique classes
    classes_dict = {}
    for student in students:
        if student.class_name not in classes_dict:
            classes_dict[student.class_name] = {'name': student.class_name, 'count': 0}
        classes_dict[student.class_name]['count'] += 1
    
    classes = sorted(classes_dict.values(), key=lambda x: x['name'])
    return jsonify({'classes': classes, 'total_classes': len(classes)})


@app.route('/api/classes/<class_name>/overview', methods=['GET'])
def get_class_overview(class_name):
    """Get comprehensive performance overview for a specific class."""
    students = Student.query.filter_by(class_name=class_name).all()
    
    if not students:
        return jsonify({'error': f'Class {class_name} not found'}), 404
    
    # Calculate statistics for this class
    class_percentages = []
    class_attendance = []
    student_list = []
    grade_dist = {}
    
    for s in students:
        subjects = s.subjects_dict()
        stats = calculate_stats(subjects)
        percentage = stats['percentage']
        grade = assign_grade(percentage)
        
        class_percentages.append(percentage)
        class_attendance.append(s.attendance)
        
        # Track grades
        grade_dist[grade] = grade_dist.get(grade, 0) + 1
        
        # Add to student list
        student_list.append({
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'percentage': round(percentage, 2),
            'grade': grade,
            'attendance': s.attendance
        })
    
    # Sort students by percentage descending
    student_list.sort(key=lambda x: x['percentage'], reverse=True)
    
    # Calculate class-level metrics
    class_avg = sum(class_percentages) / len(class_percentages) if class_percentages else 0
    class_attendance_avg = sum(class_attendance) / len(class_attendance) if class_attendance else 0
    
    return jsonify({
        'class_name': class_name,
        'total_students': len(students),
        'average_percentage': round(class_avg, 2),
        'highest_percentage': round(max(class_percentages), 2) if class_percentages else 0,
        'lowest_percentage': round(min(class_percentages), 2) if class_percentages else 0,
        'average_attendance': round(class_attendance_avg, 2),
        'pass_rate': round(sum(1 for p in class_percentages if p >= 33) / len(class_percentages) * 100, 2) if class_percentages else 0,
        'grade_distribution': grade_dist,
        'students': student_list
    })


@app.route('/api/classes/compare', methods=['GET'])
def compare_classes():
    """Compare performance metrics across all classes."""
    students = Student.query.all()
    
    if not students:
        return jsonify({'error': 'No students found'}), 404
    
    # Group students by class
    classes_data = {}
    
    for s in students:
        if s.class_name not in classes_data:
            classes_data[s.class_name] = {
                'percentages': [],
                'attendance': [],
                'students': []
            }
        
        subjects = s.subjects_dict()
        stats = calculate_stats(subjects)
        percentage = stats['percentage']
        grade = assign_grade(percentage)
        
        classes_data[s.class_name]['percentages'].append(percentage)
        classes_data[s.class_name]['attendance'].append(s.attendance)
        classes_data[s.class_name]['students'].append({
            'name': s.name,
            'roll_no': s.roll_no,
            'percentage': round(percentage, 2),
            'grade': grade
        })
    
    # Calculate comparison metrics for each class
    comparison_results = []
    
    for class_name, data in sorted(classes_data.items()):
        percentages = data['percentages']
        attendance = data['attendance']
        
        avg_percentage = sum(percentages) / len(percentages)
        avg_attendance = sum(attendance) / len(attendance)
        pass_count = sum(1 for p in percentages if p >= 33)
        
        comparison_results.append({
            'class_name': class_name,
            'student_count': len(data['students']),
            'avg_percentage': round(avg_percentage, 2),
            'avg_attendance': round(avg_attendance, 2),
            'highest_percentage': round(max(percentages), 2),
            'lowest_percentage': round(min(percentages), 2),
            'pass_rate': round(pass_count / len(percentages) * 100, 2),
            'std_deviation': round(sum((p - avg_percentage) ** 2 for p in percentages) / len(percentages) ** 0.5, 2) if len(percentages) > 1 else 0,
            'grade_a_plus_count': sum(1 for p in percentages if p >= 90),
            'grade_a_count': sum(1 for p in percentages if 80 <= p < 90),
            'grade_b_count': sum(1 for p in percentages if 70 <= p < 80),
            'grade_c_count': sum(1 for p in percentages if 60 <= p < 70)
        })
    
    # Sort by average percentage (descending) to show best-performing class first
    comparison_results.sort(key=lambda x: x['avg_percentage'], reverse=True)
    
    # Identify best and worst performing class
    best_class = comparison_results[0] if comparison_results else None
    worst_class = comparison_results[-1] if comparison_results else None
    
    overall_avg = sum(c['avg_percentage'] for c in comparison_results) / len(comparison_results) if comparison_results else 0
    
    return jsonify({
        'total_classes': len(classes_data),
        'class_comparisons': comparison_results,
        'overall_average': round(overall_avg, 2),
        'best_performing_class': best_class['class_name'] if best_class else None,
        'worst_performing_class': worst_class['class_name'] if worst_class else None,
        'best_avg_percentage': best_class['avg_percentage'] if best_class else None,
        'worst_avg_percentage': worst_class['avg_percentage'] if worst_class else None,
        'performance_gap': round(best_class['avg_percentage'] - worst_class['avg_percentage'], 2) if best_class and worst_class else 0
    })


@app.route('/api/classes/<class1>/vs/<class2>', methods=['GET'])
def compare_two_classes(class1, class2):
    """Detailed head-to-head comparison between two specific classes."""
    students1 = Student.query.filter_by(class_name=class1).all()
    students2 = Student.query.filter_by(class_name=class2).all()
    
    if not students1:
        return jsonify({'error': f'Class {class1} not found'}), 404
    if not students2:
        return jsonify({'error': f'Class {class2} not found'}), 404
    
    def analyze_class(students, class_name):
        percentages = []
        attendance = []
        subject_marks = {}
        
        for s in students:
            subjects = s.subjects_dict()
            stats = calculate_stats(subjects)
            percentage = stats['percentage']
            
            percentages.append(percentage)
            attendance.append(s.attendance)
            
            # Accumulate subject marks
            for subj, mark in subjects.items():
                if subj not in subject_marks:
                    subject_marks[subj] = []
                subject_marks[subj].append(mark)
        
        # Calculate subject-wise averages
        subject_averages = {
            subj: round(sum(marks) / len(marks), 2)
            for subj, marks in subject_marks.items()
        }
        
        return {
            'class_name': class_name,
            'student_count': len(students),
            'avg_percentage': round(sum(percentages) / len(percentages), 2),
            'median_percentage': round(sorted(percentages)[len(percentages) // 2], 2),
            'avg_attendance': round(sum(attendance) / len(attendance), 2),
            'pass_rate': round(sum(1 for p in percentages if p >= 33) / len(percentages) * 100, 2),
            'highest_percentage': round(max(percentages), 2),
            'lowest_percentage': round(min(percentages), 2),
            'subject_averages': subject_averages,
            'total_percentage': round(sum(percentages), 2)
        }
    
    class1_data = analyze_class(students1, class1)
    class2_data = analyze_class(students2, class2)
    
    return jsonify({
        'class_1': class1_data,
        'class_2': class2_data,
        'difference_in_avg': round(class1_data['avg_percentage'] - class2_data['avg_percentage'], 2),
        'difference_in_pass_rate': round(class1_data['pass_rate'] - class2_data['pass_rate'], 2),
        'winner': class1 if class1_data['avg_percentage'] > class2_data['avg_percentage'] else class2,
        'winner_avg_percentage': max(class1_data['avg_percentage'], class2_data['avg_percentage'])
    })


@app.route('/api/classes/<class_name>/students', methods=['GET'])
def get_class_students(class_name):
    """Get all students in a class with sortable rankings."""
    sort_by = request.args.get('sort_by', 'percentage')  # percentage, attendance, name
    
    students = Student.query.filter_by(class_name=class_name).all()
    
    if not students:
        return jsonify({'error': f'Class {class_name} not found'}), 404
    
    result = []
    for idx, s in enumerate(students, 1):
        subjects = s.subjects_dict()
        stats = calculate_stats(subjects)
        percentage = stats['percentage']
        
        result.append({
            'rank': idx,
            'id': s.id,
            'name': s.name,
            'roll_no': s.roll_no,
            'percentage': round(percentage, 2),
            'grade': assign_grade(percentage),
            'attendance': s.attendance,
            'subjects_count': len(subjects)
        })
    
    # Sort based on parameter
    if sort_by == 'attendance':
        result.sort(key=lambda x: x['attendance'], reverse=True)
    elif sort_by == 'name':
        result.sort(key=lambda x: x['name'])
    else:  # Default: percentage
        result.sort(key=lambda x: x['percentage'], reverse=True)
    
    # Reassign ranks after sorting
    for idx, student in enumerate(result, 1):
        student['rank'] = idx
    
    return jsonify({
        'class_name': class_name,
        'total_students': len(result),
        'sort_by': sort_by,
        'students': result
    })


@app.route('/api/seed-multiclass', methods=['POST'])
def seed_multiclass_database():
    """Load multi-class sample data for comparative analysis."""
    try:
        from sample_data_multiclass import SAMPLE_STUDENTS_MULTICLASS, SAMPLE_EXAM_HISTORY_MULTICLASS
    except ImportError:
        return jsonify({'error': 'sample_data_multiclass module not found'}), 500
    
    added = 0
    for s_data in SAMPLE_STUDENTS_MULTICLASS:
        exists = Student.query.filter_by(
            roll_no=s_data['roll_no'], class_name=s_data['class_name']
        ).first()
        if not exists:
            student = Student(
                name=s_data['name'],
                roll_no=s_data['roll_no'],
                class_name=s_data['class_name'],
                attendance=s_data['attendance'],
                previous_percentage=s_data.get('previous_percentage', None),
                subjects_json=json.dumps(s_data['subjects'])
            )
            db.session.add(student)
            db.session.flush()  # get student.id before adding exams
            
            # Add exam history for this student if available
            exam_history = SAMPLE_EXAM_HISTORY_MULTICLASS.get(s_data['roll_no'], [])
            exam_number = 1
            
            for exam in exam_history:
                exam_label = exam.get('label', f'Exam {exam_number}')
                subjects = exam.get('subjects', {})
                
                # Create one exam record per subject from this test
                for subject_name, marks in subjects.items():
                    # Assume max_marks is 100 unless specified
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
                
                exam_number += 1
            
            added += 1
    
    db.session.commit()
    
    return jsonify({
        'message': f'✅ Multi-class data loaded successfully!',
        'students_added': added,
        'total_classes': len(set(s['class_name'] for s in SAMPLE_STUDENTS_MULTICLASS)),
        'classes': sorted(set(s['class_name'] for s in SAMPLE_STUDENTS_MULTICLASS))
    })


# ── Helper ─────────────────────────────────────────────────────────────────────

def generate_insights(student, subjects, stats):
    """Generate plain-English insights for a student."""
    insights = []
    sorted_subjects = sorted(subjects.items(), key=lambda x: x[1], reverse=True)

    if sorted_subjects:
        best = sorted_subjects[0]
        worst = sorted_subjects[-1]
        insights.append(f"Strongest subject: {best[0]} with {best[1]} marks.")
        insights.append(f"Needs improvement in: {worst[0]} ({worst[1]} marks).")

    if stats['percentage'] >= 75:
        insights.append("Outstanding performance — eligible for merit recognition.")
    elif stats['percentage'] >= 60:
        insights.append("Good performance with room for further improvement.")
    elif stats['percentage'] >= 33:
        insights.append("Average performance — focused study recommended.")
    else:
        insights.append("Below passing threshold — remedial support advised.")

    if student.attendance < 75:
        insights.append(f"Attendance ({student.attendance}%) is below the 75% requirement.")

    return insights


# ── Entry Point ────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    with app.app_context():
        init_db(app)  # Create tables if they don't exist
    app.run(debug=True, port=5000)
