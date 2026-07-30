from student import Student
from colorama import init as colorama_init
from colorama import Fore, Style

from utils import (
    view_all_students,
    search_student,
    delete_student,
    save_to_csv,
    load_from_csv,
    save_to_json,
    load_from_json,
    generate_pdf_report,
    create_directories,
)


def print_header():
    print("\n" + Fore.CYAN + "=" * 40)
    print(Fore.CYAN + " STUDENT RESULT MANAGEMENT SYSTEM ")
    print(Fore.CYAN + "=" * 40 + Style.RESET_ALL)


def print_menu():
    print(Fore.YELLOW + "\n1. Add Student Record (capture name, roll, class, section and marks)")
    print(Fore.YELLOW+"2. View All Students (show the full register)")
    print(Fore.YELLOW+"3. Search / Filter Student (search by name, roll, subject or grade)")
    print(Fore.YELLOW+"4. Delete Student (remove by name or roll number)")
    print(Fore.YELLOW+"5. Save to CSV (write a backup copy)")
    print(Fore.YELLOW+"6. Load from CSV (restore records from CSV)")
    print(Fore.YELLOW+"7. Save to JSON (write a backup copy)")
    print(Fore.YELLOW+"8. Load from JSON (restore records from JSON)")
    print(Fore.YELLOW+"9. Generate PDF Report (build a polished report)")
    print(Fore.YELLOW+"10. Exit (close the program)" + Style.RESET_ALL)


def load_existing_data():
    students = load_from_json()

    if students:
        print(Fore.GREEN + f"\nLoaded {len(students)} student record(s) from JSON." + Style.RESET_ALL)
        return students

    students = load_from_csv()

    if students:
        print(Fore.GREEN + f"\nLoaded {len(students)} student record(s) from CSV." + Style.RESET_ALL)
        return students

    return []


def main():
    colorama_init(autoreset=True)

    create_directories()

    students = load_existing_data()

    while True:

        print_header()
        print_menu()

        choice = input("\nEnter your choice : ").strip()

        if choice == "1":

            student = Student.create_student()

            duplicate = False

            for item in students:

                if item.roll_number == student.roll_number:
                    duplicate = True
                    break

            if duplicate:
                print(Fore.RED + "\nThat roll number is already on the books." + Style.RESET_ALL)

            else:
                students.append(student)
                print(Fore.GREEN + "\nStudent record added to the ledger." + Style.RESET_ALL)

        elif choice == "2":

            view_all_students(students)

        elif choice == "3":

            search_student(students)

        elif choice == "4":

            delete_student(students)

        elif choice == "5":

            save_to_csv(students)

        elif choice == "6":

            students = load_from_csv()

            print(Fore.GREEN + f"\nRestored {len(students)} student record(s) from CSV." + Style.RESET_ALL)

        elif choice == "7":

            save_to_json(students)

        elif choice == "8":

            students = load_from_json()

            print(Fore.GREEN + f"\nRestored {len(students)} student record(s) from JSON." + Style.RESET_ALL)

        elif choice == "9":

            generate_pdf_report(students)

        elif choice == "10":

            print(Fore.CYAN + "\nThank you for using the Student Result Management System." + Style.RESET_ALL)
            break

        else:

            print(Fore.RED + "\nInvalid choice. Please enter a number between 1 and 10." + Style.RESET_ALL)


if __name__ == "__main__":
    main()