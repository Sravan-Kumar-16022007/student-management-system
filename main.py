import os
import csv
import json
from datetime import datetime
from tabulate import tabulate
from fpdf import FPDF

# Colorama for colored output (install with: pip install colorama)
from colorama import init, Fore, Style
init(autoreset=True)

class Student:
    def __init__(self, name, roll_no, section, subjects, marks):
        self.name = name
        self.roll_no = roll_no
        self.section = section
        self.subjects = subjects
        self.marks = marks
        self.total = sum(marks)
        self.percentage = round((self.total / (len(subjects) * 100)) * 100, 2)
        self.grade = self.calculate_grade()
        self.cgpa = self.calculate_cgpa()

    def calculate_grade(self):
        if self.percentage >= 90:
            return "A+"
        elif self.percentage >= 80:
            return "A"
        elif self.percentage >= 70:
            return "B"
        elif self.percentage >= 60:
            return "C"
        elif self.percentage >= 50:
            return "D"
        else:
            return "F"

    def calculate_cgpa(self):
        if self.percentage >= 90:
            return 4.0
        elif self.percentage >= 80:
            return 3.7
        elif self.percentage >= 70:
            return 3.3
        elif self.percentage >= 60:
            return 3.0
        elif self.percentage >= 50:
            return 2.7
        else:
            return 0.0

class StudentManager:
    def __init__(self):
        self.students = []
        self.report_folder = "reports"
        if not os.path.exists(self.report_folder):
            os.makedirs(self.report_folder)

    def _build_student_from_data(self, name, roll_no, section, subjects, marks):
        cleaned_subjects = [str(subject).strip() for subject in subjects if str(subject).strip()]
        cleaned_marks = [float(mark) for mark in marks]
        return Student(name.strip(), roll_no.strip(), section.strip() if section else "N/A", cleaned_subjects, cleaned_marks)

    def load_from_csv(self, filename="students.csv"):
        if not os.path.exists(filename):
            print(f"\n{Fore.YELLOW}CSV file not found: {filename}{Style.RESET_ALL}")
            return

        try:
            loaded_students = []
            with open(filename, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    name = row.get('Name', '').strip()
                    roll_no = row.get('Roll No', '').strip()
                    section = row.get('Section', 'N/A').strip() or 'N/A'
                    subjects = [item.strip() for item in row.get('Subjects', '').split(',') if item.strip()]
                    marks = [float(item.strip()) for item in row.get('Marks', '').split(',') if item.strip()]

                    if name and roll_no and subjects and marks:
                        loaded_students.append(self._build_student_from_data(name, roll_no, section, subjects, marks))

            self.students = loaded_students
            print(f"\n{Fore.GREEN}Student records have been loaded successfully from CSV. Total records: {len(self.students)}{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred while loading CSV data: {e}{Style.RESET_ALL}")

    def load_from_json(self, filename="students.json"):
        if not os.path.exists(filename):
            print(f"\n{Fore.YELLOW}JSON file not found: {filename}{Style.RESET_ALL}")
            return

        try:
            with open(filename, 'r', encoding='utf-8') as file:
                data = json.load(file)

            loaded_students = []
            for item in data:
                name = item.get('name', '').strip()
                roll_no = item.get('roll_no', '').strip()
                section = item.get('section', 'N/A').strip() if item.get('section') else 'N/A'
                subjects = item.get('subjects', [])
                marks = item.get('marks', [])

                if name and roll_no and subjects and marks:
                    loaded_students.append(self._build_student_from_data(name, roll_no, section, subjects, marks))

            self.students = loaded_students
            print(f"\n{Fore.GREEN}Student records have been loaded successfully from JSON. Total records: {len(self.students)}{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred while loading JSON data: {e}{Style.RESET_ALL}")

    def find_student_for_report(self, query):
        normalized_query = query.strip().lower()

        exact_roll_matches = [s for s in self.students if s.roll_no.lower() == normalized_query]
        if exact_roll_matches:
            return exact_roll_matches[0]

        exact_name_matches = [s for s in self.students if s.name.lower() == normalized_query]
        if len(exact_name_matches) == 1:
            return exact_name_matches[0]

        partial_matches = [
            s for s in self.students
            if normalized_query in s.name.lower() or normalized_query in s.roll_no.lower()
        ]

        if len(partial_matches) == 1:
            return partial_matches[0]

        return partial_matches

    def get_valid_input(self, prompt, input_type=str, min_value=None, max_value=None):
        while True:
            try:
                user_input = input_type(input(prompt))
                if min_value is not None and user_input < min_value:
                    print(f"Please enter a value of at least {min_value}.")
                    continue
                if max_value is not None and user_input > max_value:
                    print(f"Please enter a value no greater than {max_value}.")
                    continue
                return user_input
            except ValueError:
                print("The input is not valid. Please enter a correct value.")

    def get_valid_string(self, prompt):
        while True:
            user_input = input(prompt).strip()
            if user_input:
                return user_input
            print("This field cannot be left blank. Please enter a value.")

    def add_student(self):
        print("\n--- Add Student ---")
        print("Enter the student details below.")
        
        name = self.get_valid_string("Student name: ")
        roll_no = self.get_valid_string("Roll number: ")
        section = self.get_valid_string("Section: ")
        
        num_subjects = self.get_valid_input("Number of subjects: ", int, 1)
        
        subjects = []
        marks = []
        
        for i in range(num_subjects):
            subject_name = self.get_valid_string(f"Enter name of subject {i+1}: ")
            subject_mark = self.get_valid_input(
                f"Marks for {subject_name} (0-100): ", 
                int, 0, 100
            )
            subjects.append(subject_name)
            marks.append(subject_mark)
        
        student = Student(name, roll_no, section, subjects, marks)
        self.students.append(student)
        print(f"\n{Fore.GREEN}Student record for {name} has been added successfully.{Style.RESET_ALL}")

    def view_all_students(self):
        if not self.students:
            print(f"\n{Fore.YELLOW}No student records are currently available.{Style.RESET_ALL}")
            return
        
        print("\n--- All Students ---")
        table_data = []
        for student in self.students:
            subjects_str = ', '.join(student.subjects)
            marks_str = ', '.join(map(str, student.marks))
            
            table_data.append([
                student.name,
                student.roll_no,
                student.section,
                subjects_str,
                marks_str,
                student.total,
                f"{student.percentage}%",
                student.grade,
                student.cgpa
            ])
        
        headers = ["Name", "Roll No", "Section", "Subjects", "Marks", "Total", "Percentage", "Grade", "CGPA"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    def search_student(self):
        if not self.students:
            print(f"\n{Fore.YELLOW}No student records are currently available.{Style.RESET_ALL}")
            return
        
        print("\n--- Search Student ---")
        print("Choose one of the search options below.")
        print("1. Search by name")
        print("2. Search by roll number")
        print("3. Search by percentage range")
        
        choice = self.get_valid_input("Select an option (1-3): ", int, 1, 3)
        
        if choice == 1:
            search_name = self.get_valid_string("Enter the student name to search: ")
            results = [s for s in self.students if search_name.lower() in s.name.lower()]
            
        elif choice == 2:
            search_roll = self.get_valid_string("Enter the roll number to search: ")
            results = [s for s in self.students if search_roll.lower() == s.roll_no.lower()]
            
        else:
            min_percent = self.get_valid_input("Minimum percentage: ", float, 0, 100)
            max_percent = self.get_valid_input("Maximum percentage: ", float, 0, 100)
            if min_percent > max_percent:
                print("The minimum percentage cannot be greater than the maximum percentage.")
                return
            results = [s for s in self.students if min_percent <= s.percentage <= max_percent]
        
        if not results:
            print(f"\n{Fore.YELLOW}No matching student records were found.{Style.RESET_ALL}")
            return
        
        print(f"\n--- Search Results ({len(results)} found) ---")
        table_data = []
        for student in results:
            subjects_str = ', '.join(student.subjects)
            marks_str = ', '.join(map(str, student.marks))
            
            table_data.append([
                student.name,
                student.roll_no,
                student.section,
                subjects_str,
                marks_str,
                student.total,
                f"{student.percentage}%",
                student.grade,
                student.cgpa
            ])
        
        headers = ["Name", "Roll No", "Section", "Subjects", "Marks", "Total", "Percentage", "Grade", "CGPA"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    def save_to_csv(self):
        if not self.students:
            print(f"\n{Fore.YELLOW}There are no student records to export.{Style.RESET_ALL}")
            return
        
        filename = f"{self.report_folder}/students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['Name', 'Roll No', 'Section', 'Subjects', 'Marks', 'Total', 'Percentage', 'Grade', 'CGPA'])
                
                for student in self.students:
                    subjects_str = ', '.join(student.subjects)
                    marks_str = ', '.join(map(str, student.marks))
                    writer.writerow([
                        student.name,
                        student.roll_no,
                        student.section,
                        subjects_str,
                        marks_str,
                        student.total,
                        f"{student.percentage}%",
                        student.grade,
                        student.cgpa
                    ])
            
            print(f"\n{Fore.GREEN}The data has been exported successfully to: {filename}{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred while exporting the data: {e}{Style.RESET_ALL}")

    def save_to_json(self):
        if not self.students:
            print(f"\n{Fore.YELLOW}There are no student records to export.{Style.RESET_ALL}")
            return
        
        filename = f"{self.report_folder}/students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            data = []
            for student in self.students:
                student_data = {
                    'name': student.name,
                    'roll_no': student.roll_no,
                    'section': student.section,
                    'subjects': student.subjects,
                    'marks': student.marks,
                    'total': student.total,
                    'percentage': student.percentage,
                    'grade': student.grade,
                    'cgpa': student.cgpa
                }
                data.append(student_data)
            
            with open(filename, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4)
            
            print(f"\n{Fore.GREEN}The data has been exported successfully to: {filename}{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred while exporting the data: {e}{Style.RESET_ALL}")

    def generate_pdf_report(self):
        if not self.students:
            print(f"\n{Fore.YELLOW}No student records are available to generate a PDF report.{Style.RESET_ALL}")
            return
        
        print("\n--- Generate PDF Report ---")
        print("Enter the student name or roll number for whom the report should be generated.")
        
        student_query = self.get_valid_string("Student name or roll number: ")
        student = self.find_student_for_report(student_query)

        if isinstance(student, list):
            if not student:
                print(f"\n{Fore.YELLOW}No student matches were found for the input provided.{Style.RESET_ALL}")
                return

            print("More than one match was found. Please use the roll number to identify the student more precisely.")
            for item in student:
                print(f"- {item.name} ({item.roll_no})")
            return

        filename = f"{self.report_folder}/{student.name}_report.pdf"
        
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", "B", 16)
            
            # Title
            pdf.cell(0, 10, "STUDENT REPORT CARD", 0, 1, 'C')
            pdf.ln(10)
            
            # Student details
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, f"Name: {student.name}", 0, 1)
            pdf.cell(0, 10, f"Roll Number: {student.roll_no}", 0, 1)
            pdf.cell(0, 10, f"Section: {student.section}", 0, 1)
            pdf.ln(5)
            
            # Subjects and marks
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "Subject-wise Marks:", 0, 1)
            pdf.set_font("Arial", "", 10)
            
            for i, (subject, mark) in enumerate(zip(student.subjects, student.marks)):
                pdf.cell(0, 8, f"{i+1}. {subject}: {mark}/100", 0, 1)
            
            pdf.ln(5)
            
            # Summary
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "Summary:", 0, 1)
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 8, f"Total Marks: {student.total}/100", 0, 1)
            pdf.cell(0, 8, f"Percentage: {student.percentage}%", 0, 1)
            pdf.cell(0, 8, f"Grade: {student.grade}", 0, 1)
            pdf.cell(0, 8, f"CGPA: {student.cgpa}", 0, 1)
            
            pdf.output(filename)
            print(f"\n{Fore.GREEN}The PDF report has been generated successfully: {filename}{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred while generating the PDF report: {e}{Style.RESET_ALL}")

    def run(self):
        print("=== Student Management System ===")
        
        while True:
            print("\n--- Main Menu ---")
            print("1. Add Student")
            print("2. View All Students")
            print("3. Search Student")
            print("4. Load from CSV")
            print("5. Load from JSON")
            print("6. Export to CSV")
            print("7. Export to JSON")
            print("8. Generate PDF Report")
            print("9. Exit")
            
            print("Choose an option from the menu below.")
            choice = self.get_valid_input("Select an option (1-9): ", int, 1, 9)
            
            if choice == 1:
                self.add_student()
            elif choice == 2:
                self.view_all_students()
            elif choice == 3:
                self.search_student()
            elif choice == 4:
                self.load_from_csv()
            elif choice == 5:
                self.load_from_json()
            elif choice == 6:
                self.save_to_csv()
            elif choice == 7:
                self.save_to_json()
            elif choice == 8:
                self.generate_pdf_report()
            elif choice == 9:
                print(f"\n{Fore.GREEN}Thank you for using the Student Management System.{Style.RESET_ALL}")
                break

def main():
    try:
        manager = StudentManager()
        manager.run()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.RED}The program was interrupted by the user.{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}An unexpected error occurred: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
