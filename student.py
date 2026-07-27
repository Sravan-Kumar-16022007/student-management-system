from typing import List, Dict
import csv

class Student:
    def __init__(self, name: str, roll_no: str, subjects: List[str], marks: List[float]):
        self.name = name
        self.roll_no = roll_no
        self.subjects = subjects
        self.marks = marks

    def total(self) -> float:
        return sum(self.marks)

    def percentage(self) -> float:
        return (self.total() / (len(self.subjects) * 100)) * 100

    def grade(self) -> str:
        percent = self.percentage()
        if percent >= 90:
            return 'A'
        elif percent >= 80:
            return 'B'
        elif percent >= 70:
            return 'C'
        elif percent >= 60:
            return 'D'
        else:
            return 'F'

    def cgpa(self) -> float:
        total_credits = len(self.subjects)
        if total_credits == 0:
            return 0.0
        total_points = sum([self._grade_point(m) for m in self.marks])
        return round(total_points / total_credits, 2)

    def _grade_point(self, mark: float) -> int:
        if mark >= 90:
            return 10
        elif mark >= 80:
            return 9
        elif mark >= 70:
            return 8
        elif mark >= 60:
            return 7
        elif mark >= 50:
            return 6
        else:
            return 0

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "roll_no": self.roll_no,
            "subjects": self.subjects,
            "marks": self.marks
        }

    @classmethod
    def from_dict(cls, data: Dict):
        return cls(data["name"], data["roll_no"], data["subjects"], data["marks"])
