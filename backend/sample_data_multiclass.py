"""
sample_data_multiclass.py - Enhanced Multi-Class Dataset
=========================================================
Comprehensive dataset with students from 5 classes (10A, 10B, 10C, 11A, 11B)
for enabling cross-class performance comparisons.
Load via: POST /api/seed-multiclass
"""

SAMPLE_STUDENTS_MULTICLASS = [
    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 10A - Core subjects: Math, Science, English, History, Computer
    # Performance Profile: Good overall (Average ~75%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Aarav Sharma",
        "roll_no": "10A-01",
        "class_name": "10A",
        "attendance": 95.0,
        "previous_percentage": 78.0,
        "subjects": {"Math": 92, "Science": 88, "English": 85, "History": 90, "Computer": 95}
    },
    {
        "name": "Priya Patel",
        "roll_no": "10A-02",
        "class_name": "10A",
        "attendance": 88.0,
        "previous_percentage": 82.0,
        "subjects": {"Math": 78, "Science": 82, "English": 90, "History": 75, "Computer": 88}
    },
    {
        "name": "Rohit Verma",
        "roll_no": "10A-03",
        "class_name": "10A",
        "attendance": 72.0,
        "previous_percentage": 65.0,
        "subjects": {"Math": 55, "Science": 60, "English": 70, "History": 65, "Computer": 58}
    },
    {
        "name": "Sneha Gupta",
        "roll_no": "10A-04",
        "class_name": "10A",
        "attendance": 91.0,
        "previous_percentage": 70.0,
        "subjects": {"Math": 88, "Science": 76, "English": 94, "History": 82, "Computer": 79}
    },
    {
        "name": "Arjun Singh",
        "roll_no": "10A-05",
        "class_name": "10A",
        "attendance": 65.0,
        "previous_percentage": 55.0,
        "subjects": {"Math": 35, "Science": 42, "English": 50, "History": 38, "Computer": 45}
    },
    {
        "name": "Kavya Nair",
        "roll_no": "10A-06",
        "class_name": "10A",
        "attendance": 98.0,
        "previous_percentage": 88.0,
        "subjects": {"Math": 96, "Science": 94, "English": 97, "History": 92, "Computer": 98}
    },
    {
        "name": "Vikram Joshi",
        "roll_no": "10A-07",
        "class_name": "10A",
        "attendance": 80.0,
        "previous_percentage": 60.0,
        "subjects": {"Math": 62, "Science": 58, "English": 68, "History": 55, "Computer": 72}
    },
    {
        "name": "Ananya Reddy",
        "roll_no": "10A-08",
        "class_name": "10A",
        "attendance": 93.0,
        "previous_percentage": 75.0,
        "subjects": {"Math": 74, "Science": 80, "English": 85, "History": 78, "Computer": 82}
    },
    {
        "name": "Rahul Mishra",
        "roll_no": "10A-09",
        "class_name": "10A",
        "attendance": 60.0,
        "previous_percentage": 40.0,
        "subjects": {"Math": 28, "Science": 35, "English": 42, "History": 30, "Computer": 38}
    },
    {
        "name": "Pooja Iyer",
        "roll_no": "10A-10",
        "class_name": "10A",
        "attendance": 87.0,
        "previous_percentage": 72.0,
        "subjects": {"Math": 70, "Science": 75, "English": 80, "History": 68, "Computer": 76}
    },
    {
        "name": "Siddharth Kumar",
        "roll_no": "10A-11",
        "class_name": "10A",
        "attendance": 77.0,
        "previous_percentage": 66.0,
        "subjects": {"Math": 65, "Science": 70, "English": 62, "History": 58, "Computer": 74}
    },
    {
        "name": "Divya Menon",
        "roll_no": "10A-12",
        "class_name": "10A",
        "attendance": 90.0,
        "previous_percentage": 80.0,
        "subjects": {"Math": 84, "Science": 88, "English": 92, "History": 86, "Computer": 90}
    },

    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 10B - Core subjects: Math, Science, English, Hindi, Geography
    # Performance Profile: Excellent overall (Average ~78%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Aditya Mehta",
        "roll_no": "10B-01",
        "class_name": "10B",
        "attendance": 85.0,
        "previous_percentage": 73.0,
        "subjects": {"Math": 78, "Science": 72, "English": 68, "Hindi": 80, "Geography": 75}
    },
    {
        "name": "Riya Desai",
        "roll_no": "10B-02",
        "class_name": "10B",
        "attendance": 94.0,
        "previous_percentage": 85.0,
        "subjects": {"Math": 90, "Science": 87, "English": 92, "Hindi": 88, "Geography": 85}
    },
    {
        "name": "Nikhil Rao",
        "roll_no": "10B-03",
        "class_name": "10B",
        "attendance": 70.0,
        "previous_percentage": 50.0,
        "subjects": {"Math": 40, "Science": 45, "English": 52, "Hindi": 48, "Geography": 38}
    },
    {
        "name": "Ishaan Agarwal",
        "roll_no": "10B-04",
        "class_name": "10B",
        "attendance": 96.0,
        "previous_percentage": 91.0,
        "subjects": {"Math": 95, "Science": 93, "English": 88, "Hindi": 92, "Geography": 96}
    },
    {
        "name": "Shreya Bose",
        "roll_no": "10B-05",
        "class_name": "10B",
        "attendance": 82.0,
        "previous_percentage": 68.0,
        "subjects": {"Math": 72, "Science": 68, "English": 78, "Hindi": 65, "Geography": 70}
    },
    {
        "name": "Karan Malhotra",
        "roll_no": "10B-06",
        "class_name": "10B",
        "attendance": 55.0,
        "previous_percentage": 45.0,
        "subjects": {"Math": 32, "Science": 28, "English": 40, "Hindi": 35, "Geography": 30}
    },
    {
        "name": "Tanvi Choudhary",
        "roll_no": "10B-07",
        "class_name": "10B",
        "attendance": 89.0,
        "previous_percentage": 76.0,
        "subjects": {"Math": 80, "Science": 82, "English": 86, "Hindi": 78, "Geography": 84}
    },
    {
        "name": "Yash Pandey",
        "roll_no": "10B-08",
        "class_name": "10B",
        "attendance": 76.0,
        "previous_percentage": 62.0,
        "subjects": {"Math": 58, "Science": 65, "English": 60, "Hindi": 72, "Geography": 55}
    },
    {
        "name": "Neha Tripathi",
        "roll_no": "10B-09",
        "class_name": "10B",
        "attendance": 92.0,
        "previous_percentage": 82.0,
        "subjects": {"Math": 85, "Science": 79, "English": 88, "Hindi": 84, "Geography": 82}
    },
    {
        "name": "Harsh Srivastava",
        "roll_no": "10B-10",
        "class_name": "10B",
        "attendance": 68.0,
        "previous_percentage": 55.0,
        "subjects": {"Math": 48, "Science": 52, "English": 55, "Hindi": 60, "Geography": 42}
    },
    {
        "name": "Meera Krishnan",
        "roll_no": "10B-11",
        "class_name": "10B",
        "attendance": 97.0,
        "previous_percentage": 89.0,
        "subjects": {"Math": 93, "Science": 91, "English": 96, "Hindi": 89, "Geography": 94}
    },
    {
        "name": "Ayush Tiwari",
        "roll_no": "10B-12",
        "class_name": "10B",
        "attendance": 79.0,
        "previous_percentage": 58.0,
        "subjects": {"Math": 62, "Science": 55, "English": 68, "Hindi": 58, "Geography": 65}
    },
    {
        "name": "Zara Khan",
        "roll_no": "10B-13",
        "class_name": "10B",
        "attendance": 88.0,
        "previous_percentage": 77.0,
        "subjects": {"Math": 75, "Science": 80, "English": 90, "Hindi": 82, "Geography": 78}
    },

    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 10C - Core subjects: Math, Science, English, Chemistry, Biology
    # Performance Profile: Average (Average ~68%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Dev Patel",
        "roll_no": "10C-01",
        "class_name": "10C",
        "attendance": 80.0,
        "previous_percentage": 70.0,
        "subjects": {"Math": 72, "Science": 68, "English": 75, "Chemistry": 65, "Biology": 70}
    },
    {
        "name": "Maya Singh",
        "roll_no": "10C-02",
        "class_name": "10C",
        "attendance": 85.0,
        "previous_percentage": 72.0,
        "subjects": {"Math": 80, "Science": 76, "English": 82, "Chemistry": 74, "Biology": 78}
    },
    {
        "name": "Vikrant Kumar",
        "roll_no": "10C-03",
        "class_name": "10C",
        "attendance": 62.0,
        "previous_percentage": 52.0,
        "subjects": {"Math": 45, "Science": 42, "English": 50, "Chemistry": 40, "Biology": 48}
    },
    {
        "name": "Anjali Verma",
        "roll_no": "10C-04",
        "class_name": "10C",
        "attendance": 88.0,
        "previous_percentage": 78.0,
        "subjects": {"Math": 82, "Science": 80, "English": 85, "Chemistry": 78, "Biology": 82}
    },
    {
        "name": "Sanjay Rao",
        "roll_no": "10C-05",
        "class_name": "10C",
        "attendance": 75.0,
        "previous_percentage": 65.0,
        "subjects": {"Math": 62, "Science": 58, "English": 65, "Chemistry": 60, "Biology": 64}
    },
    {
        "name": "Nimisha Gupta",
        "roll_no": "10C-06",
        "class_name": "10C",
        "attendance": 92.0,
        "previous_percentage": 82.0,
        "subjects": {"Math": 88, "Science": 85, "English": 88, "Chemistry": 84, "Biology": 88}
    },
    {
        "name": "Rajesh Nair",
        "roll_no": "10C-07",
        "class_name": "10C",
        "attendance": 70.0,
        "previous_percentage": 60.0,
        "subjects": {"Math": 55, "Science": 52, "English": 58, "Chemistry": 50, "Biology": 56}
    },
    {
        "name": "Deepika Sharma",
        "roll_no": "10C-08",
        "class_name": "10C",
        "attendance": 86.0,
        "previous_percentage": 74.0,
        "subjects": {"Math": 78, "Science": 74, "English": 80, "Chemistry": 72, "Biology": 76}
    },
    {
        "name": "Arun Desai",
        "roll_no": "10C-09",
        "class_name": "10C",
        "attendance": 58.0,
        "previous_percentage": 48.0,
        "subjects": {"Math": 38, "Science": 35, "English": 42, "Chemistry": 33, "Biology": 40}
    },
    {
        "name": "Priya Menon",
        "roll_no": "10C-10",
        "class_name": "10C",
        "attendance": 84.0,
        "previous_percentage": 72.0,
        "subjects": {"Math": 76, "Science": 72, "English": 78, "Chemistry": 70, "Biology": 74}
    },
    {
        "name": "Ravi Tiwari",
        "roll_no": "10C-11",
        "class_name": "10C",
        "attendance": 79.0,
        "previous_percentage": 68.0,
        "subjects": {"Math": 68, "Science": 65, "English": 70, "Chemistry": 62, "Biology": 68}
    },

    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 11A - Science Stream (Physics, Chemistry, Biology, English, Math)
    # Performance Profile: Excellent (Average ~80%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Aryan Kapoor",
        "roll_no": "11A-01",
        "class_name": "11A",
        "attendance": 94.0,
        "previous_percentage": 85.0,
        "subjects": {"Physics": 88, "Chemistry": 86, "Biology": 84, "English": 82, "Math": 90}
    },
    {
        "name": "Shreya Iyer",
        "roll_no": "11A-02",
        "class_name": "11A",
        "attendance": 96.0,
        "previous_percentage": 88.0,
        "subjects": {"Physics": 92, "Chemistry": 90, "Biology": 88, "English": 86, "Math": 94}
    },
    {
        "name": "Rohan Bhat",
        "roll_no": "11A-03",
        "class_name": "11A",
        "attendance": 72.0,
        "previous_percentage": 60.0,
        "subjects": {"Physics": 58, "Chemistry": 56, "Biology": 60, "English": 55, "Math": 62}
    },
    {
        "name": "Ishita Saxena",
        "roll_no": "11A-04",
        "class_name": "11A",
        "attendance": 98.0,
        "previous_percentage": 92.0,
        "subjects": {"Physics": 95, "Chemistry": 93, "Biology": 91, "English": 90, "Math": 96}
    },
    {
        "name": "Nirav Jain",
        "roll_no": "11A-05",
        "class_name": "11A",
        "attendance": 85.0,
        "previous_percentage": 75.0,
        "subjects": {"Physics": 80, "Chemistry": 78, "Biology": 76, "English": 74, "Math": 82}
    },
    {
        "name": "Tanushree Dutta",
        "roll_no": "11A-06",
        "class_name": "11A",
        "attendance": 88.0,
        "previous_percentage": 78.0,
        "subjects": {"Physics": 82, "Chemistry": 80, "Biology": 78, "English": 76, "Math": 84}
    },
    {
        "name": "Varun Singhal",
        "roll_no": "11A-07",
        "class_name": "11A",
        "attendance": 80.0,
        "previous_percentage": 70.0,
        "subjects": {"Physics": 74, "Chemistry": 72, "Biology": 70, "English": 68, "Math": 76}
    },
    {
        "name": "Sarika Verma",
        "roll_no": "11A-08",
        "class_name": "11A",
        "attendance": 92.0,
        "previous_percentage": 82.0,
        "subjects": {"Physics": 86, "Chemistry": 84, "Biology": 82, "English": 80, "Math": 88}
    },

    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 11B - Commerce Stream (Economics, Business Studies, Accountancy, English)
    # Performance Profile: Good (Average ~75%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Aditi Sharma",
        "roll_no": "11B-01",
        "class_name": "11B",
        "attendance": 88.0,
        "previous_percentage": 76.0,
        "subjects": {"Economics": 78, "BusinessStudies": 80, "Accountancy": 76, "English": 74}
    },
    {
        "name": "Yuvan Reddy",
        "roll_no": "11B-02",
        "class_name": "11B",
        "attendance": 92.0,
        "previous_percentage": 82.0,
        "subjects": {"Economics": 84, "BusinessStudies": 86, "Accountancy": 82, "English": 80}
    },
    {
        "name": "Aisha Khan",
        "roll_no": "11B-03",
        "class_name": "11B",
        "attendance": 70.0,
        "previous_percentage": 58.0,
        "subjects": {"Economics": 58, "BusinessStudies": 60, "Accountancy": 56, "English": 54}
    },
    {
        "name": "Karan Patel",
        "roll_no": "11B-04",
        "class_name": "11B",
        "attendance": 94.0,
        "previous_percentage": 86.0,
        "subjects": {"Economics": 88, "BusinessStudies": 90, "Accountancy": 86, "English": 84}
    },
    {
        "name": "Sneha Rao",
        "roll_no": "11B-05",
        "class_name": "11B",
        "attendance": 82.0,
        "previous_percentage": 70.0,
        "subjects": {"Economics": 72, "BusinessStudies": 74, "Accountancy": 70, "English": 68}
    },
    {
        "name": "Roshan Kumar",
        "roll_no": "11B-06",
        "class_name": "11B",
        "attendance": 86.0,
        "previous_percentage": 74.0,
        "subjects": {"Economics": 76, "BusinessStudies": 78, "Accountancy": 74, "English": 72}
    },

    # ═════════════════════════════════════════════════════════════════════════════
    # CLASS 11C - Arts/Liberal Stream (History, Geography, Political Science, English)
    # Performance Profile: Good (Average ~72%)
    # ═════════════════════════════════════════════════════════════════════════════
    {
        "name": "Priya Kapoor",
        "roll_no": "11C-01",
        "class_name": "11C",
        "attendance": 86.0,
        "previous_percentage": 74.0,
        "subjects": {"History": 76, "Geography": 74, "PoliticalScience": 72, "English": 70}
    },
    {
        "name": "Abhishek Singh",
        "roll_no": "11C-02",
        "class_name": "11C",
        "attendance": 90.0,
        "previous_percentage": 78.0,
        "subjects": {"History": 80, "Geography": 78, "PoliticalScience": 76, "English": 74}
    },
    {
        "name": "Neha Gupta",
        "roll_no": "11C-03",
        "class_name": "11C",
        "attendance": 68.0,
        "previous_percentage": 56.0,
        "subjects": {"History": 58, "Geography": 56, "PoliticalScience": 54, "English": 52}
    },
    {
        "name": "Vivek Nair",
        "roll_no": "11C-04",
        "class_name": "11C",
        "attendance": 92.0,
        "previous_percentage": 80.0,
        "subjects": {"History": 82, "Geography": 80, "PoliticalScience": 78, "English": 76}
    },
]

# ────────────────────────────────────────────────────────────────────────────────
# Exam History per student (keyed by roll_no)
# Each student has 3 past exam records so the prediction engine has real data
# ────────────────────────────────────────────────────────────────────────────────

SAMPLE_EXAM_HISTORY_MULTICLASS = {
    # CLASS 10A
    "10A-01": [
        {"label": "Unit Test 1",  "subjects": {"Math": 75, "Science": 70, "English": 72, "History": 74, "Computer": 78}},
        {"label": "Mid-Term",     "subjects": {"Math": 82, "Science": 78, "English": 79, "History": 81, "Computer": 86}},
        {"label": "Unit Test 2",  "subjects": {"Math": 88, "Science": 84, "English": 82, "History": 87, "Computer": 91}},
    ],
    "10A-02": [
        {"label": "Unit Test 1",  "subjects": {"Math": 60, "Science": 65, "English": 72, "History": 58, "Computer": 70}},
        {"label": "Mid-Term",     "subjects": {"Math": 68, "Science": 72, "English": 80, "History": 65, "Computer": 78}},
        {"label": "Unit Test 2",  "subjects": {"Math": 74, "Science": 78, "English": 86, "History": 72, "Computer": 84}},
    ],
    "10A-03": [
        {"label": "Unit Test 1",  "subjects": {"Math": 40, "Science": 45, "English": 55, "History": 50, "Computer": 42}},
        {"label": "Mid-Term",     "subjects": {"Math": 46, "Science": 50, "English": 60, "History": 56, "Computer": 48}},
        {"label": "Unit Test 2",  "subjects": {"Math": 50, "Science": 56, "English": 65, "History": 60, "Computer": 53}},
    ],
    "10A-04": [
        {"label": "Unit Test 1",  "subjects": {"Math": 70, "Science": 60, "English": 78, "History": 65, "Computer": 62}},
        {"label": "Mid-Term",     "subjects": {"Math": 78, "Science": 68, "English": 85, "History": 73, "Computer": 70}},
        {"label": "Unit Test 2",  "subjects": {"Math": 83, "Science": 72, "English": 90, "History": 78, "Computer": 75}},
    ],
    "10A-06": [
        {"label": "Unit Test 1",  "subjects": {"Math": 88, "Science": 85, "English": 90, "History": 83, "Computer": 91}},
        {"label": "Mid-Term",     "subjects": {"Math": 92, "Science": 89, "English": 94, "History": 88, "Computer": 95}},
        {"label": "Unit Test 2",  "subjects": {"Math": 94, "Science": 92, "English": 96, "History": 90, "Computer": 97}},
    ],
    "10A-10": [
        {"label": "Unit Test 1",  "subjects": {"Math": 55, "Science": 58, "English": 65, "History": 52, "Computer": 60}},
        {"label": "Mid-Term",     "subjects": {"Math": 62, "Science": 66, "English": 72, "History": 60, "Computer": 68}},
        {"label": "Unit Test 2",  "subjects": {"Math": 67, "Science": 71, "English": 76, "History": 65, "Computer": 73}},
    ],

    # CLASS 10B
    "10B-02": [
        {"label": "Unit Test 1",  "subjects": {"Math": 78, "Science": 74, "English": 80, "Hindi": 76, "Geography": 72}},
        {"label": "Mid-Term",     "subjects": {"Math": 84, "Science": 80, "English": 86, "Hindi": 82, "Geography": 78}},
        {"label": "Unit Test 2",  "subjects": {"Math": 87, "Science": 84, "English": 89, "Hindi": 85, "Geography": 82}},
    ],
    "10B-04": [
        {"label": "Unit Test 1",  "subjects": {"Math": 85, "Science": 82, "English": 78, "Hindi": 84, "Geography": 88}},
        {"label": "Mid-Term",     "subjects": {"Math": 90, "Science": 87, "English": 84, "Hindi": 88, "Geography": 92}},
        {"label": "Unit Test 2",  "subjects": {"Math": 93, "Science": 90, "English": 86, "Hindi": 91, "Geography": 94}},
    ],
    "10B-11": [
        {"label": "Unit Test 1",  "subjects": {"Math": 82, "Science": 80, "English": 88, "Hindi": 79, "Geography": 84}},
        {"label": "Mid-Term",     "subjects": {"Math": 88, "Science": 85, "English": 92, "Hindi": 84, "Geography": 89}},
        {"label": "Unit Test 2",  "subjects": {"Math": 91, "Science": 88, "English": 94, "Hindi": 87, "Geography": 92}},
    ],

    # CLASS 10C
    "10C-02": [
        {"label": "Unit Test 1",  "subjects": {"Math": 72, "Science": 68, "English": 74, "Chemistry": 66, "Biology": 70}},
        {"label": "Mid-Term",     "subjects": {"Math": 76, "Science": 72, "English": 78, "Chemistry": 70, "Biology": 74}},
        {"label": "Unit Test 2",  "subjects": {"Math": 80, "Science": 76, "English": 82, "Chemistry": 74, "Biology": 78}},
    ],
    "10C-06": [
        {"label": "Unit Test 1",  "subjects": {"Math": 80, "Science": 78, "English": 82, "Chemistry": 76, "Biology": 80}},
        {"label": "Mid-Term",     "subjects": {"Math": 84, "Science": 82, "English": 86, "Chemistry": 80, "Biology": 84}},
        {"label": "Unit Test 2",  "subjects": {"Math": 88, "Science": 86, "English": 90, "Chemistry": 84, "Biology": 88}},
    ],

    # CLASS 11A
    "11A-02": [
        {"label": "Pre-Board 1",   "subjects": {"Physics": 88, "Chemistry": 86, "Biology": 84, "English": 82, "Math": 90}},
        {"label": "Monthly Test",  "subjects": {"Physics": 90, "Chemistry": 88, "Biology": 86, "English": 84, "Math": 92}},
        {"label": "Pre-Board 2",   "subjects": {"Physics": 92, "Chemistry": 90, "Biology": 88, "English": 86, "Math": 94}},
    ],
    "11A-04": [
        {"label": "Pre-Board 1",   "subjects": {"Physics": 92, "Chemistry": 90, "Biology": 88, "English": 88, "Math": 94}},
        {"label": "Monthly Test",  "subjects": {"Physics": 94, "Chemistry": 92, "Biology": 90, "English": 89, "Math": 95}},
        {"label": "Pre-Board 2",   "subjects": {"Physics": 95, "Chemistry": 93, "Biology": 91, "English": 90, "Math": 96}},
    ],

    # CLASS 11B
    "11B-02": [
        {"label": "Pre-Board 1",   "subjects": {"Economics": 80, "BusinessStudies": 82, "Accountancy": 78, "English": 76}},
        {"label": "Monthly Test",  "subjects": {"Economics": 82, "BusinessStudies": 84, "Accountancy": 80, "English": 78}},
        {"label": "Pre-Board 2",   "subjects": {"Economics": 84, "BusinessStudies": 86, "Accountancy": 82, "English": 80}},
    ],
    "11B-04": [
        {"label": "Pre-Board 1",   "subjects": {"Economics": 84, "BusinessStudies": 86, "Accountancy": 82, "English": 80}},
        {"label": "Monthly Test",  "subjects": {"Economics": 86, "BusinessStudies": 88, "Accountancy": 84, "English": 82}},
        {"label": "Pre-Board 2",   "subjects": {"Economics": 88, "BusinessStudies": 90, "Accountancy": 86, "English": 84}},
    ],
}

