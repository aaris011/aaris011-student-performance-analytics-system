"""
database.py - SQLAlchemy Models
================================
Defines the Student model, ExamRecord model, and database initialization.

NEW: ExamRecord stores per-exam marks history per student.
     This powers the ML prediction engine in predictor.py.
"""

from flask_sqlalchemy import SQLAlchemy
import json

db = SQLAlchemy()


class Student(db.Model):
    """
    One row per student.
    Subjects (latest exam) stored as JSON for flexible subject names.
    Exam history is stored separately in ExamRecord.
    """
    __tablename__ = 'students'

    id                  = db.Column(db.Integer, primary_key=True)
    name                = db.Column(db.String(100), nullable=False)
    roll_no             = db.Column(db.String(20),  nullable=False)
    class_name          = db.Column(db.String(20),  nullable=False)
    section             = db.Column(db.String(20),  nullable=False, default="A")  # Section A, B, C, etc.
    attendance          = db.Column(db.Float, nullable=False, default=0.0)
    previous_percentage = db.Column(db.Float, nullable=True)   # kept for backward compat
    subject             = db.Column(db.String(100), nullable=False, default="Operating System")  # Primary subject
    subjects_json       = db.Column(db.Text,  nullable=False)  # latest exam marks JSON - DEPRECATED, use exam_records instead
    created_at          = db.Column(db.DateTime, default=db.func.now())

    # Relationship: one student → many exam records
    exam_records = db.relationship('ExamRecord', backref='student',
                                   cascade='all, delete-orphan',
                                   order_by='ExamRecord.exam_number')

    def subjects_dict(self):
        """Parse the latest subjects JSON string into a Python dict."""
        # For backward compatibility
        try:
            return json.loads(self.subjects_json)
        except:
            return {}

    def __repr__(self):
        return f"<Student {self.name} ({self.roll_no}) - {self.subject}>"


class ExamRecord(db.Model):
    """
    Stores marks for ONE exam attempt of ONE student.
    Multiple rows per student = exam history used for prediction.

    Example rows for student_id=1:
      exam_number=1, exam_label='Year 1 - MST 1', exam_type='MST', marks=18, max_marks=20, percentage=62.0, subject_name='Operating System'
      exam_number=2, exam_label='Year 1 - MST 2', exam_type='MST', marks=19, max_marks=20, percentage=68.0, subject_name='Software Engineering'
      exam_number=3, exam_label='Year 1 - EST 1', exam_type='EST', marks=45, max_marks=60, percentage=74.0, subject_name='DAA'
    """
    __tablename__ = 'exam_records'

    id           = db.Column(db.Integer, primary_key=True)
    student_id   = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    exam_number  = db.Column(db.Integer, nullable=False)   # 1, 2, 3 … (sequential across all subjects)
    exam_label   = db.Column(db.String(100), nullable=False)  # 'Year 1 - MST 1', 'Year 2 - EST 1', etc.
    exam_type    = db.Column(db.String(30), nullable=False, default='General')  # MST, EST, Viva, Surprise Test, etc.
    subject_name = db.Column(db.String(100), nullable=True)  # NEW: Subject name (e.g., 'Operating System', 'JAVA')
    marks        = db.Column(db.Float, nullable=False)    # marks obtained
    max_marks    = db.Column(db.Float, nullable=False, default=100)  # maximum marks for this exam
    percentage   = db.Column(db.Float, nullable=False)       # percentage for this exam in this subject
    recorded_at  = db.Column(db.DateTime, default=db.func.now())

    def __repr__(self):
        return f"<ExamRecord student={self.student_id} subject={self.subject_name} exam={self.exam_label} type={self.exam_type} pct={self.percentage}>"


class Subject(db.Model):
    """Optional master list of subjects per class."""
    __tablename__ = 'subjects'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(50), nullable=False)
    class_name = db.Column(db.String(20), nullable=False)
    max_marks  = db.Column(db.Integer, default=100)

    def __repr__(self):
        return f"<Subject {self.name} for {self.class_name}>"


def init_db(app):
    """Create all tables if they don't already exist."""
    with app.app_context():
        db.create_all()
        print("✅ Database tables created/verified.")
