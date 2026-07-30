# Student Result Management System

## Overview

The Student Result Management System is a console-based Python application developed to manage student academic records efficiently. The project allows users to add, search, delete, view, save, load, and generate reports for student records using a simple menu-driven interface.

The application stores data in both CSV and JSON formats, supports dynamic per-student subjects, prints formatted terminal reports with tabulate, highlights result status with colorama, and generates professional PDF reports with fpdf.

---

## Features

- Add new student details with name, roll number, class, section, subjects, and marks
- Accept subjects as a comma-separated input and store only the entered subjects
- Calculate total marks automatically
- Calculate percentage, overall grade, and CGPA
- View all students in a formatted terminal table
- Search student by Name or Roll Number
- Filter students by subject or overall grade
- Delete student records
- Save records to CSV
- Load records from CSV
- Save records to JSON
- Load records from JSON
- Generate PDF report
- Automatic creation of required folders

---

## Project Structure

```
student_result_system/
│
├── main.py
├── student.py
├── utils.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── students.csv
│   └── students.json
│
└── reports/
    ├── students_export_YYYYMMDD_HHMMSS.csv
    ├── students_export_YYYYMMDD_HHMMSS.json
    └── student_report_YYYYMMDD_HHMMSS.pdf
```

---

## Technologies Used

- Python 3
- CSV Module
- JSON Module
- Object-Oriented Programming (OOP)
- tabulate
- colorama
- fpdf

---

## Installation

Clone the repository.

```bash
git clone https://github.com/your-username/student_result_system.git
```

Move into the project directory.

```bash
cd student_result_system
```

Install the required package.

```bash
pip install -r requirements.txt
```

---

## Running the Project

Run the following command:

```bash
python main.py
```

---

## Menu

```
========================================
STUDENT RESULT MANAGEMENT SYSTEM
========================================

1. Add Student Record (capture name, roll, class, section and marks)
2. View All Students (show the full register)
3. Search / Filter Student (search by name, roll, subject or grade)
4. Delete Student (remove by name or roll number)
5. Save to CSV (write a backup copy)
6. Load from CSV (restore records from CSV)
7. Save to JSON (write a backup copy)
8. Load from JSON (restore records from JSON)
9. Generate PDF Report (build a polished report)
10. Exit (close the program)
```

---

## Student Information

Each student record contains:

- Student Name
- Roll Number
- Class
- Section
- Subjects entered for that specific student
- Marks for each entered subject
- Total Marks
- Percentage
- Overall Grade
- CGPA
- Date Added

## Dynamic Subject Input

When adding a student, the app asks for subjects in a comma-separated list.

Example:

```text
Mathematics, Science, English
```

The app then asks marks only for those subjects and stores only those subjects for that student.

---

## Grade Calculation

| Marks | Grade |
|--------|-------|
| 90 - 100 | A+ |
| 80 - 89 | A |
| 70 - 79 | B |
| 60 - 69 | C |
| 50 - 59 | D |
| Below 50 | F |

---

## CGPA Formula

```
CGPA = Average / 25
```

Maximum CGPA is limited to **4.00**.

---

## Generated Files

### CSV Export

```
reports/
students_export_YYYYMMDD_HHMMSS.csv
```

### JSON Export

```
reports/
students_export_YYYYMMDD_HHMMSS.json
```

### PDF Report

```
reports/
student_report_YYYYMMDD_HHMMSS.pdf
```

The PDF report includes:

- Margins and a clean title block
- Student name, roll number, class, and section
- Subject marks table with subject, marks, and grade
- Overall grade, CGPA, and percentage in a clear summary section
- Remarks based on weak subjects
- A closing line: "All the best. Keep learning, keep growing."

---

## Future Enhancements

Some features that can be added in future versions include:

- Update student details
- Student ranking
- Topper list
- Pass/Fail report
- Subject-wise statistics
- GPA-based ranking
- Graphical dashboard
- Database integration using SQLite or MySQL
- User authentication
- GUI using Tkinter or PyQt

---

## Author

Developed as a Python mini project for academic learning and practice.

---

## License

This project is intended for educational purposes.