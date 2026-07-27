import csv
import json
from student import Student
from fpdf import FPDF

def save_to_csv(students: List[Student], filename: str):
    try:
        with open(filename, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Name", "Roll No", "Subjects", "Marks"])
            for s in students:
                writer.writerow([s.name, s.roll_no, ",".join(s.subjects), ",".join(map(str, s.marks))])
    except Exception as e:
        print(f"Error saving to CSV: {e}")

def load_from_csv(filename: str) -> List[Student]:
    try:
        students = []
        with open(filename, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                name = row['Name']
                roll_no = row['Roll No']
                subjects = row['Subjects'].split(',')
                marks = list(map(float, row['Marks'].split(',')))
                students.append(Student(name, roll_no, subjects, marks))
        return students
    except Exception as e:
        print(f"Error loading from CSV: {e}")
        return []

def save_to_json(students: List[Student], filename: str):
    try:
        data = [s.to_dict() for s in students]
        with open(filename, 'w') as file:
            json.dump(data, file, indent=4)
    except Exception as e:
        print(f"Error saving to JSON: {e}")

def load_from_json(filename: str) -> List[Student]:
    try:
        with open(filename, 'r') as file:
            data = json.load(file)
            return [Student.from_dict(d) for d in data]
    except Exception as e:
        print(f"Error loading from JSON: {e}")
        return []

def generate_pdf(student: Student, filename: str):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=f"Student Result Report", ln=True, align='C')
        pdf.ln(10)
        pdf.cell(200, 10, txt=f"Name: {student.name}", ln=True)
        pdf.cell(200, 10, txt=f"Roll No: {student.roll_no}", ln=True)
        pdf.ln(5)
        for i, subj in enumerate(student.subjects):
            pdf.cell(200, 10, txt=f"{subj}: {student.marks[i]}", ln=True)
        pdf.ln(5)
        pdf.cell(200, 10, txt=f"Total: {student.total()}", ln=True)
        pdf.cell(200, 10, txt=f"Percentage: {student.percentage():.2f}%", ln=True)
        pdf.cell(200, 10, txt=f"Grade: {student.grade()}", ln=True)
        pdf.cell(200, 10, txt=f"CGPA: {student.cgpa()}", ln=True)
        pdf.output(filename)
    except Exception as e:
        print(f"Error generating PDF: {e}")
