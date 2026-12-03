from functools import total_ordering
print("================================")
print("     STUDENT DASHBOARD")
print("================================")
NumberofStudents = int(input("Enter number of students: "))
for i in range(NumberofStudents):
    print("\n===== STUDENT", i+1, "DETAILS =====")
    # Reading Student Information
    Studentid = int(input("Enter Student ID: "))
    Studentname = input("Enter your name: ")
    Subject1 = input("Enter your subject1: ")
    Subject2 = input("Enter your subject2: ")
    Subject3 = input("Enter your subject3: ")
    NumofHrspersubject1 = int(input("Enter hours for subject1: "))
    NumofHrspersubject2 = int(input("Enter hours for subject2: "))
    NumofHrspersubject3 = int(input("Enter hours for subject3: "))
    Date = input("Enter your date: ")
    total_hours = (NumofHrspersubject1 +
                   NumofHrspersubject2 +
                   NumofHrspersubject3)

    average_hours = total_hours / 3
 #print("\n===== STUDENT REPORT =====")

    print("Student ID:", Studentid)
    print("Student Name:", Studentname)
    print("Subject 1:", Subject1)
    print("Subject 2:", Subject2)
    print("Subject 3:", Subject3)

    print("Hours for Subject 1:", NumofHrspersubject1)
    print("Hours for Subject 2:", NumofHrspersubject2)
    print("Hours for Subject 3:", NumofHrspersubject3)
    print("Date:", Date)
    print("Total hours:", total_hours)
    print("Average hours:", average_hours)

    # Applying Conditional Statements

    if total_hours >= 9:
        print("You are maintaining a good study schedule!")
    else:
        print("You have to increase the number of study hours!")
# Student Study Pattern Tracker

print("================================")
print("       STUDENT DASHBOARD")
print("================================")

# LAMBDA FUNCTIONS

calculate_average = lambda total, subjects: total / subjects

study_status = lambda total: "Good Study Schedule" if total >= 9 else "Increase Study Hours"


# Empty list to store all student records
student = []


# Function 1: Accept student details

def get_student_details():

    studentid = int(input("Enter Student ID: "))
    studentname = input("Enter Student Name: ")

    sub1 = input("Enter Subject 1: ")
    sub2 = input("Enter Subject 2: ")

    HrsforSub1 = int(input("Enter Hours for Subject 1: "))
    HrsforSub2 = int(input("Enter Hours for Subject 2: "))

    # Create dictionary
    student_record = {}

    student_record["studentid"] = studentid
    student_record["studentname"] = studentname
    student_record["sub1"] = sub1
    student_record["sub2"] = sub2
    student_record["HrsforSub1"] = HrsforSub1
    student_record["HrsforSub2"] = HrsforSub2

    return student_record


# Function 2: Calculate total and average hours

def calculate_hours(student_record):

    total = student_record["HrsforSub1"] + student_record["HrsforSub2"]

    # Calling Lambda Functions
    average = calculate_average(total, 2)

    status = study_status(total)

    student_record["total"] = total
    student_record["average"] = average
    student_record["status"] = status


# Function 3: Display all student records

def display_students():

    if len(student) == 0:
        print("\nNo student records available.")
        return

    print("\n========== STUDENT RECORDS ==========")

    for s in student:

        print("\nStudent ID:", s["studentid"])
        print("Student Name:", s["studentname"])
        print("Subject 1:", s["sub1"])
        print("Subject 2:", s["sub2"])
        print("Hours for Subject 1:", s["HrsforSub1"])
        print("Hours for Subject 2:", s["HrsforSub2"])
        print("Total Hours:", s["total"])
        print("Average Hours:", s["average"])
        print("Study Status:", s["status"])

        print("--------------------------------")


# Function 4: Search student using ID

def search_student():

    search_id = int(input("Enter Student ID to Search: "))

    found = False

    for s in student:

        if s["studentid"] == search_id:

            print("\nStudent Found!")
            print("Student Name:", s["studentname"])
            print("Total Hours:", s["total"])
            print("Average Hours:", s["average"])
            print("Study Status:", s["status"])

            found = True
            break

    if not found:
        print("Student Record Not Found.")


# Function 5: Main Menu

def main():

    while True:

        print("\n========== STUDENT DASHBOARD MENU ==========")
        print("1. Add Student Record")
        print("2. Display All Student Records")
        print("3. Search Student Record")
        print("4. Exit")

        choice = input("Enter Your Choice: ")

        if choice == "1":

            print("\nEnter Student Details")

            student_record = get_student_details()

            calculate_hours(student_record)

            student.append(student_record)

            print("\nStudent Record Added Successfully!")

        elif choice == "2":

            display_students()

        elif choice == "3":

            search_student()

        elif choice == "4":

            print("\nThank You for Using Student Dashboard!")
            break

        else:

            print("\nInvalid Choice! Please Select 1 to 4.")


# Calling Main Function

main()