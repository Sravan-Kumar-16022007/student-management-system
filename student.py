"""
student.py

Contains the Student class used by the Student Result Management System.
"""

from datetime import datetime

from colorama import Fore, Style
from tabulate import tabulate


class Student:
    def __init__(
        self,
        name,
        roll_number,
        class_name,
        section,
        subjects,
        marks,
        date_added=None
    ):
        self.name = name.strip()
        self.roll_number = roll_number.strip()
        self.class_name = (
            "" if class_name is None else str(class_name)
        ).strip() or "Not specified"
        self.section = section.strip().upper()

        self.subjects = self._normalize_subjects(subjects)
        self.marks = {
            subject: float(marks.get(subject, 0))
            for subject in self.subjects
        }

        self.grades = {}

        self.total_marks = 0
        self.average = 0.0
        self.percentage = 0.0
        self.overall_grade = ""
        self.cgpa = 0.0

        self.date_added = (
            date_added
            if date_added
            else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        self.calculate_result()

    def calculate_result(self):
        """Calculate total, average, grades and CGPA."""

        if not self.subjects:
            self.total_marks = 0
            self.average = 0.0
            self.percentage = 0.0
            self.grades = {}
            self.overall_grade = "F"
            self.cgpa = 0.0
            return

        self.total_marks = sum(self.marks.get(subject, 0) for subject in self.subjects)
        self.average = round(self.total_marks / len(self.subjects), 2)
        self.percentage = self.average

        self.grades = {}

        for subject in self.subjects:
            self.grades[subject] = self.calculate_grade(self.marks.get(subject, 0))

        self.overall_grade = self.calculate_grade(self.average)

        self.cgpa = round(self.average / 25, 2)

        if self.cgpa > 4.0:
            self.cgpa = 4.0

    def get_remarks(self):
        weak_subjects = [
            subject
            for subject in self.subjects
            if self.marks.get(subject, 0) < 60
        ]

        if weak_subjects:
            subject_list = ", ".join(weak_subjects)
            return (
                f"You are lacking in {subject_list}. "
                "Focus on these subjects a little more."
            )

        return "A steady performance overall. Keep the momentum going."

    @staticmethod
    def calculate_grade(mark):
        """Return grade for a given mark."""

        if mark >= 90:
            return "A+"

        if mark >= 80:
            return "A"

        if mark >= 70:
            return "B"

        if mark >= 60:
            return "C"

        if mark >= 50:
            return "D"

        return "F"

    @staticmethod
    def _normalize_subjects(subjects):
        normalized = []

        for item in subjects or []:
            subject = str(item).strip()

            if subject and subject not in normalized:
                normalized.append(subject)

        return normalized

    def _subject_rows(self):
        rows = []

        for subject in self.subjects:
            mark = self.marks.get(subject, 0)
            grade = self.grades.get(subject, self.calculate_grade(mark))

            rows.append(
                [
                    subject,
                    f"{mark:.2f}".rstrip("0").rstrip("."),
                    grade,
                ]
            )

        return rows

    def display(self):
        """Print complete student details."""

        status_color = Fore.GREEN if self.overall_grade != "F" else Fore.RED

        print("\n" + status_color + "Student Record Snapshot" + Style.RESET_ALL)

        summary_table = [
            ["Name", self.name],
            ["Roll Number", self.roll_number],
            ["Class", self.class_name],
            ["Section", self.section],
            ["Subjects", ", ".join(self.subjects) if self.subjects else "None"],
            ["Total Marks", self.total_marks],
            ["Percentage", f"{self.percentage:.2f}%"],
            ["Overall Grade", self.overall_grade],
            ["CGPA", f"{self.cgpa:.2f}"],
            ["Remark", self.get_remarks()],
        ]

        print(tabulate(summary_table, headers=["Field", "Value"], tablefmt="fancy_grid"))

        if self.subjects:
            subject_table = self._subject_rows()
            print(tabulate(subject_table, headers=["Subject", "Marks", "Grade"], tablefmt="fancy_grid"))

    def to_dict(self):
        """Convert object into dictionary."""

        return {
            "name": self.name,
            "roll_number": self.roll_number,
            "class_name": self.class_name,
            "section": self.section,
            "subjects": self.subjects,
            "marks": self.marks,
            "grades": self.grades,
            "total_marks": self.total_marks,
            "average": self.average,
            "percentage": self.percentage,
            "overall_grade": self.overall_grade,
            "cgpa": self.cgpa,
            "date_added": self.date_added,
        }

    @classmethod
    def from_dict(cls, data):
        """Create Student object from dictionary."""

        subjects = data.get("subjects")

        if not subjects:
            marks_data = data.get("marks", {}) or {}
            subjects = list(marks_data.keys())

        student = cls(
            name=data["name"],
            roll_number=data["roll_number"],
            class_name=data.get("class_name", data.get("class", data.get("standard", ""))),
            section=data.get("section", ""),
            subjects=subjects,
            marks=data.get("marks", {}),
            date_added=data.get("date_added"),
        )

        student.grades = data.get("grades", student.grades)
        student.total_marks = data.get(
            "total_marks",
            student.total_marks
        )
        student.average = data.get(
            "average",
            student.average
        )
        student.percentage = data.get(
            "percentage",
            student.average
        )
        student.overall_grade = data.get(
            "overall_grade",
            student.overall_grade
        )
        student.cgpa = data.get(
            "cgpa",
            student.cgpa
        )

        return student

    @classmethod
    def create_student(cls):
        """Create a student object from user input."""

        print("\nAdd New Student Record")
        print("-" * 30)

        while True:
            name = input("Student Name (enter the full name): ").strip()

            if name:
                break

            print("Name cannot be blank.")

        while True:
            roll_number = input(
                "Roll Number (unique student ID): "
            ).strip()

            if roll_number:
                break

            print("Roll number cannot be blank.")

        while True:
            class_name = input(
                "Class / Standard (for example 10-A or 12): "
            ).strip()

            if class_name:
                break

            print("Class cannot be blank.")

        while True:
            section = input("Section (A/B/C/D): ").strip().upper()

            if section in ("A", "B", "C", "D"):
                break

            print("Invalid section.")

        while True:
            subject_text = input(
                "Enter subjects separated by commas (example: Mathematics, Science, English): "
            ).strip()

            subjects = cls._normalize_subjects(
                item.strip() for item in subject_text.split(",") if item.strip()
            )

            if subjects:
                break

            print("Please enter at least one subject.")

        marks = {}

        for subject in subjects:

            while True:

                try:
                    value = float(
                        input(f"What are the marks for {subject} (0-100): ")
                    )

                    if 0 <= value <= 100:
                        marks[subject] = value
                        break

                    print("Marks must be between 0 and 100.")

                except ValueError:
                    print("Enter a valid number.")

        return cls(
            name=name,
            roll_number=roll_number,
            class_name=class_name,
            section=section,
            subjects=subjects,
            marks=marks,
        )