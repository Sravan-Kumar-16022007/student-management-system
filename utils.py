import csv
import json
import os
from datetime import datetime
from fpdf import FPDF
from colorama import Fore, Style

from student import Student


DATA_FOLDER = "data"
REPORT_FOLDER = "reports"

CSV_FILE = os.path.join(DATA_FOLDER, "students.csv")
JSON_FILE = os.path.join(DATA_FOLDER, "students.json")


def create_directories():
    """Create required folders if they do not exist."""

    os.makedirs(DATA_FOLDER, exist_ok=True)
    os.makedirs(REPORT_FOLDER, exist_ok=True)


def _format_number(value):
    """Render numbers without noisy trailing zeroes."""

    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))

        return f"{value:.2f}".rstrip("0").rstrip(".")

    return str(value)


def _paint(color, message):
    return f"{color}{message}{Style.RESET_ALL}"


def _info(message):
    return _paint(Fore.CYAN, message)


def _success(message):
    return _paint(Fore.GREEN, message)


def _warning(message):
    return _paint(Fore.YELLOW, message)


def _error(message):
    return _paint(Fore.RED, message)


def _subject_lookup(subject_name):
    """Return the canonical subject name for a free-form input."""

    normalized = subject_name.strip().lower()

    return normalized


def _collect_subjects(students):
    """Build a unique subject list from all stored students."""

    subject_pool = []

    for student in students:
        for subject in student.subjects:
            if subject not in subject_pool:
                subject_pool.append(subject)

    return subject_pool


# -----------------------------
# CSV FUNCTIONS
# -----------------------------

def save_to_csv(students):
    create_directories()

    filename = f"students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    export_path = os.path.join(REPORT_FOLDER, filename)

    fieldnames = [
        "name",
        "roll_number",
        "class_name",
        "section",
        "subjects",
        "marks",
        "grades",
        "total_marks",
        "average",
        "percentage",
        "overall_grade",
        "cgpa",
        "date_added",
    ]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()

        for student in students:
            data = student.to_dict()

            data["subjects"] = json.dumps(data["subjects"])
            data["marks"] = json.dumps(data["marks"])
            data["grades"] = json.dumps(data["grades"])

            writer.writerow(data)

    with open(CSV_FILE, "r", encoding="utf-8") as source:
        with open(export_path, "w", encoding="utf-8") as target:
            target.write(source.read())

    print(_success("\nCSV snapshot saved successfully."))
    print(export_path)


def load_from_csv():
    create_directories()

    students = []

    if not os.path.exists(CSV_FILE):
        return students

    with open(CSV_FILE, newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            subjects_raw = row.get("subjects", "")

            if subjects_raw:
                row["subjects"] = json.loads(subjects_raw)
            else:
                row["subjects"] = []

            row["marks"] = json.loads(row["marks"])
            row["grades"] = json.loads(row["grades"])

            row["total_marks"] = float(row["total_marks"])
            row["average"] = float(row["average"])
            row["percentage"] = float(row.get("percentage", row["average"]))
            row["cgpa"] = float(row["cgpa"])

            students.append(Student.from_dict(row))

    return students


# -----------------------------
# JSON FUNCTIONS
# -----------------------------

def save_to_json(students):
    create_directories()

    filename = f"students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    export_path = os.path.join(REPORT_FOLDER, filename)

    data = []

    for student in students:
        data.append(student.to_dict())

    with open(JSON_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    with open(export_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(_success("\nJSON snapshot saved successfully."))
    print(export_path)


def load_from_json():
    create_directories()

    students = []

    if not os.path.exists(JSON_FILE):
        return students

    with open(JSON_FILE, encoding="utf-8") as file:

        data = json.load(file)

        for item in data:
            students.append(Student.from_dict(item))

    return students


def _search_by_name_or_roll(students):
    keyword = input("Enter a name or roll number to search for: ").strip().lower()

    matches = [
        student
        for student in students
        if keyword in student.name.lower()
        or keyword == student.roll_number.lower()
        or keyword in student.roll_number.lower()
    ]

    if not matches:
        print(_warning("\nNo student matched that search."))
        return

    print(_success(f"\nFound {len(matches)} matching student(s)."))

    for student in matches:
        student.display()


def _filter_by_subject(students):
    available_subjects = _collect_subjects(students)

    if not available_subjects:
        print(_warning("\nNo subjects are available yet."))
        return

    print(_info("\nAvailable subjects:"))
    print(
        ", ".join(available_subjects)
    )

    subject = _subject_lookup(
        input("Enter the subject you want to filter by: ")
    )

    if subject not in {item.lower() for item in available_subjects}:
        print(_error("\nThat subject is not in the current list."))
        return

    subject_name = next(
        item for item in available_subjects if item.lower() == subject
    )

    matching_students = [
        student
        for student in students
        if subject_name in student.subjects
    ]

    if not matching_students:
        print(_warning("No records were available for that subject."))
        return

    print(_success(f"\nStudents with {subject_name} marks"))
    rows = []

    for student in matching_students:
        rows.append(
            [
                student.roll_number,
                student.name,
                student.class_name,
                student.section,
                _format_number(student.marks.get(subject_name, 0)),
                student.grades.get(subject_name, student.calculate_grade(student.marks.get(subject_name, 0))),
            ]
        )

    from tabulate import tabulate

    print(tabulate(rows, headers=["Roll", "Name", "Class", "Section", "Marks", "Grade"], tablefmt="fancy_grid"))


def _filter_by_grade(students):
    grade = input(
        "Enter the overall grade to filter by (A+, A, B, C, D, F): "
    ).strip().upper()

    valid_grades = {"A+", "A", "B", "C", "D", "F"}

    if grade not in valid_grades:
        print(_error("\nPlease enter one of the supported grades: A+, A, B, C, D, F."))
        return

    matches = [
        student
        for student in students
        if student.overall_grade.upper() == grade
    ]

    if not matches:
        print(_warning("\nNo student matched that grade."))
        return

    print(_success(f"\nStudents with overall grade {grade}"))
    from tabulate import tabulate

    rows = []

    for student in matches:
        rows.append(
            [
                student.roll_number,
                student.name,
                student.class_name,
                student.section,
                student.overall_grade,
                _format_number(student.cgpa),
                _format_number(student.percentage),
            ]
        )

    print(tabulate(rows, headers=["Roll", "Name", "Class", "Section", "Grade", "CGPA", "Percent"], tablefmt="fancy_grid"))


def _choose_student_for_report(students):
    """Find one student for PDF export using name or roll number."""

    keyword = input("Enter the student name or roll number for the PDF report: ").strip().lower()

    matches = [
        student
        for student in students
        if keyword in student.name.lower()
        or keyword == student.roll_number.lower()
        or keyword in student.roll_number.lower()
    ]

    if not matches:
        print(_warning("\nNo student matched that request."))
        return None

    if len(matches) == 1:
        return matches[0]

    print(_info("\nMultiple students matched that search. Pick the roll number below:"))

    rows = []

    for student in matches:
        rows.append([student.roll_number, student.name, student.class_name, student.section])

    from tabulate import tabulate

    print(tabulate(rows, headers=["Roll", "Name", "Class", "Section"], tablefmt="fancy_grid"))

    roll_number = input("Enter the exact roll number to generate the PDF for: ").strip().lower()

    for student in matches:
        if student.roll_number.lower() == roll_number:
            return student

    print(_error("\nThat roll number was not part of the matched names."))
    return None


def search_student(students):
    if not students:
        print(_warning("\nNo student records available."))
        return

    while True:
        print(_info("\nSearch & Filter Center"))
        print("1. Search by name or roll number")
        print("2. Filter by subject")
        print("3. Filter by overall grade")
        print("4. Back to main menu")

        choice = input("Choose what you want to check: ").strip()

        if choice == "1":
            _search_by_name_or_roll(students)
        elif choice == "2":
            _filter_by_subject(students)
        elif choice == "3":
            _filter_by_grade(students)
        elif choice == "4":
            return
        else:
            print(_error("\nPlease choose a number from 1 to 4."))


# -----------------------------
# DELETE
# -----------------------------

def delete_student(students):
    if not students:
        print(_warning("\nNo student records available."))
        return

    print(_info("\nDelete Student"))
    print("1. Delete by roll number")
    print("2. Delete by name")

    choice = input("Choose how you want to find the student: ").strip()

    if choice == "1":
        roll_number = input("Enter the roll number to remove: ").strip().lower()

        matches = [
            student
            for student in students
            if student.roll_number.lower() == roll_number
        ]
    elif choice == "2":
        name_keyword = input("Enter the name to search for: ").strip().lower()

        matches = [
            student
            for student in students
            if name_keyword in student.name.lower()
        ]
    else:
        print(_error("\nPlease choose either 1 or 2."))
        return

    if not matches:
        print(_warning("\nNo student matched that request."))
        return

    if len(matches) > 1:
        print(_info("\nMore than one student matched the name search."))

        for student in matches:
            print(
                f"- {student.name} | Roll: {student.roll_number} | "
                f"Class: {student.class_name}"
            )

        roll_number = input(
            "Enter the roll number of the student you want to delete: "
        ).strip().lower()

        matches = [
            student
            for student in matches
            if student.roll_number.lower() == roll_number
        ]

        if not matches:
            print(_error("\nThat roll number was not part of the matched names."))
            return

    student = matches[0]
    confirm = input(
        f"Delete {student.name} ({student.roll_number})? (y/n): "
    ).lower()

    if confirm == "y":
        students.remove(student)
        print(_success("\nStudent record removed from the register."))
    else:
        print(_warning("\nDeletion cancelled."))


# -----------------------------
# VIEW
# -----------------------------

def view_all_students(students):

    if not students:
        print(_warning("\nNo student records available."))
        return

    print(_info("\nCurrent Student Register"))

    from tabulate import tabulate

    rows = []

    for student in students:
        rows.append(
            [
                student.roll_number,
                student.name,
                student.class_name,
                student.section,
                ", ".join(student.subjects),
                student.overall_grade,
                _format_number(student.cgpa),
                _format_number(student.percentage),
            ]
        )

    print(tabulate(rows, headers=["Roll", "Name", "Class", "Section", "Subjects", "Grade", "CGPA", "Percent"], tablefmt="fancy_grid"))


# -----------------------------
# PDF REPORT
# -----------------------------

def generate_pdf_report(students):

    if not students:
        print(_warning("\nNo student records available."))
        return

    student = _choose_student_for_report(students)

    if student is None:
        return

    create_directories()

    filename = (
        f"student_report_{student.roll_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    pdf_path = os.path.join(REPORT_FOLDER, filename)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(15, 15, 15)
    pdf.set_title("Student Result Report")

    pdf.add_page()
    pdf.set_line_width(0.4)
    pdf.rect(10, 10, 190, 277)

    pdf.set_font("Arial", "B", 17)
    pdf.cell(0, 10, "Student Report", ln=True, align="C")

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 7, f"Name: {student.name}    Roll Number: {student.roll_number}", ln=True, border=1)
    pdf.cell(0, 7, f"Class: {student.class_name}    Section: {student.section}", ln=True, border=1)

    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Subject Performance", ln=True, border=1)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(82, 9, "Subject", 1)
    pdf.cell(34, 9, "Marks", 1, align="C")
    pdf.cell(34, 9, "Grade", 1, align="C")

    pdf.ln()

    pdf.set_font("Arial", "", 11)

    for subject in student.subjects:

        pdf.cell(82, 9, subject, 1)
        pdf.cell(34, 9, _format_number(student.marks.get(subject, 0)), 1, align="C")
        pdf.cell(34, 9, student.grades.get(subject, student.calculate_grade(student.marks.get(subject, 0))), 1, align="C")

        pdf.ln()

    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Summary", ln=True, border=1)

    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 7, f"Overall Grade: {student.overall_grade}", ln=True, border=1)
    pdf.cell(0, 7, f"CGPA: {_format_number(student.cgpa)}", ln=True, border=1)
    pdf.cell(0, 7, f"Percentage: {_format_number(student.percentage)}%", ln=True, border=1)

    pdf.ln(2)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Remarks", ln=True, border=1)

    pdf.set_font("Arial", "", 11)
    pdf.multi_cell(0, 6, student.get_remarks(), border=1)

    pdf.ln(4)

    pdf.set_font("Arial", "I", 11)
    pdf.multi_cell(0, 6, "All the best. Keep learning, keep growing.", border=1)

    pdf.output(pdf_path)

    print(_success("\nPDF report generated successfully."))
    print(pdf_path)