import csv
import os

# csv files
ATTENDANCE_FILE = 'attendance.csv'
GRADES_FILE = 'grades.csv'
STUDENTS_FILE = 'students.csv'
FACULTY_FILE = 'faculty.csv'
TAS_FILE = 'tas.csv'
ADMINS_FILE = 'admins.csv'
COURSES_FILE = 'courses.csv'
STUDENT_COURSES_FILE = 'student_courses.csv'  

admins = []

def initialize_data():
    global admins
    
    admins = [{"Username": "Admin", "Email": "admin@iiit.ac.in", "Password": "admin123"}]

    # intializing data files if not present
    if not os.path.exists(ATTENDANCE_FILE):
        with open(ATTENDANCE_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['Student ID', 'Course ID', 'Date', 'Status'])

    if not os.path.exists(GRADES_FILE):
        with open(GRADES_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['Student ID', 'Course ID', 'Quiz 1', 'Quiz 2', 'Mid Sem', 'End Sem', 'Project', 'Assignment'])

    if not os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['ID', 'Name', 'Email', 'Password'])

    if not os.path.exists(FACULTY_FILE):
        with open(FACULTY_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['Name', 'Email', 'Password']) 

    if not os.path.exists(TAS_FILE):
        with open(TAS_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['Name', 'Email', 'Password'])

    if not os.path.exists(ADMINS_FILE):
        with open(ADMINS_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["Username", "Email", "Password"])
            writer.writeheader()
            for admin in admins:
                writer.writerow(admin)

    if not os.path.exists(COURSES_FILE):
        with open(COURSES_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Course ID', 'Course Name', 'Faculty Email', 'TA Email'])
            # Predefine some courses with assigned faculty and TA
            predefined_courses = []
            writer.writerows(predefined_courses)

    if not os.path.exists(STUDENT_COURSES_FILE):
        with open(STUDENT_COURSES_FILE, 'w', newline='') as f:
            csv.writer(f).writerow(['Student ID', 'Course ID'])

# Authentication
def authenticate(file, email, password, key_field='Email'):
    try:
        with open(file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row[key_field].lower() == email.lower() and row['Password'] == password:
                    return row
    except FileNotFoundError:
        print(f"Error: {file} not found.")
    return None

# Main Dashboard
def login():
    print("\nWelcome to the Academic Management System")
    print("1. Student Login")
    print("2. Faculty Login")
    print("3. TA Login")
    print("4. Admin Login")

    choice = input("Enter your choice: ")
    if choice == "1":
        student_login()
    elif choice == "2":
        faculty_login()
    elif choice == "3":
        ta_login()
    elif choice == "4":
        admin_login()
    else:
        print("Invalid choice! Please try again.")
        login()

# Student login
def student_login():
    email = input("Enter Email: ")
    password = input("Enter Password: ")
    user = authenticate(STUDENTS_FILE, email, password)
    if user:
        print(f"Welcome, {user['Name']}!")
        student_menu(user['ID'])
    else:
        print("Invalid credentials! Try again.")
        login()

# Faculty login
def faculty_login():
    email = input("Enter Email: ")
    password = input("Enter Password: ")
    user = authenticate(FACULTY_FILE, email, password)
    if user:
        # Find courses assigned to this faculty
        courses = get_courses_by_faculty_email(email)
        if courses:
            print(f"Welcome, {user['Name']}! You are assigned to the following courses:")
            for idx, course in enumerate(courses, 1):
                print(f"{idx}. {course['Course ID']} - {course['Course Name']}")
            faculty_menu(email, courses)
        else:
            print("No courses assigned to you.")
            login()
    else:
        print("Invalid credentials! Try again.")
        login()

# TA login
def ta_login():
    email = input("Enter Email: ")
    password = input("Enter Password: ")
    user = authenticate(TAS_FILE, email, password)
    if user:
        # Find courses assigned to this TA
        courses = get_courses_by_ta_email(email)
        if courses:
            print(f"Welcome {user['Name']}! You are assigned to the following courses:")
            for idx, course in enumerate(courses, 1):
                print(f"{idx}. {course['Course ID']} - {course['Course Name']}")
            ta_menu(email, courses)
        else:
            print("No courses assigned to you.")
            login()
    else:
        print("Invalid credentials! Try again.")
        login()

# Admin login
def admin_login():
    email = input("Enter Email: ")
    password = input("Enter Password: ")
    user = authenticate(ADMINS_FILE, email, password, key_field='Email')
    if user:
        print("Welcome, Admin!")
        admin_menu()
    else:
        print("Invalid credentials! Try again.")
        login()

def register_course(student_id):
    available_courses = []
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not is_student_registered(student_id, row['Course ID']):
                available_courses.append(row)

    if not available_courses:
        print("No available courses for registration or already registered for all courses.")
        return

    print("\nAvailable Courses:")
    for idx, course in enumerate(available_courses, start=1):
        print(f"{idx}. {course['Course ID']} - {course['Course Name']} (Faculty: {course['Faculty Email']}, TA: {course['TA Email']})")

    try:
        choice = int(input(f"Select a course to register (1-{len(available_courses)}): "))
        if choice < 1 or choice > len(available_courses):
            print("Invalid choice!")
        else:
            course = available_courses[choice - 1]
            course_id = course['Course ID']
            with open(STUDENT_COURSES_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([student_id, course_id])

            with open(GRADES_FILE, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([student_id, course_id, '', '', '', '', '', ''])

            print(f"Successfully registered for {course['Course Name']} (Course ID: {course_id}).")
    except ValueError:
        print("Invalid input! Please enter a number.")

def is_student_registered(student_id, course_id):
    with open(STUDENT_COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id and row['Course ID'] == course_id:
                return True
    return False

def view_enrolled_courses(student_id):
    # Check if the student is enrolled in any courses
    enrolled_courses = []
    with open(STUDENT_COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id:
                enrolled_courses.append(row['Course ID'])

    if not enrolled_courses:
        print("You are not enrolled in any courses.")
        return

    print("\nYou are currently enrolled in the following courses:")
    for idx, course_id in enumerate(enrolled_courses, 1):
        course_name = get_course_name(course_id)
        print(f"{idx}. {course_id} - {course_name}")


# Student Dashboard
def student_menu(student_id):
    while True:
        print("\nStudent Dashboard")
        print("1. View Attendance")
        print("2. View Grades")
        print("3. Register for Course")
        print("4. View Enrolled Courses")
        print("5. View My Report")
        print("6. Logout")

        choice = input("Enter your choice: ")
        if choice == "1":
            view_attendance(student_id)
        elif choice == "2":
            view_grades(student_id)
        elif choice == "3":
            register_course(student_id)
        elif choice == "4":
            view_enrolled_courses(student_id)
        elif choice == "5":
            view_student_report(student_id)
        elif choice == "6":
            print("Logging out...")
            break
        else:
            print("Invalid choice! Please try again.")

# Faculty Dashboard
def faculty_menu(email, courses):
    while True:
        print("\nFaculty Dashboard")
        print("Your Courses:")
        for idx, course in enumerate(courses, 1):
            print(f"{idx}. {course['Course ID']} - {course['Course Name']}")
        course_choice = input("Select the course to manage (or 'logout' to exit): ")
        if course_choice.lower() == 'logout':
            print("Logging out...")
            break
        try:
            course_idx = int(course_choice) - 1
            if 0 <= course_idx < len(courses):
                selected_course_id = courses[course_idx]['Course ID']
                faculty_course_menu(email, selected_course_id)
            else:
                print("Invalid choice! Please try again.")
        except ValueError:
            print("Invalid input! Please enter a number.")

def faculty_course_menu(email, course_id):
    while True:
        print(f"\nFaculty Course Dashboard (Course ID: {course_id})")
        print("1. View Attendance")
        print("2. Add Attendance")
        print("3. Remove Attendance")
        print("4. View Grades")
        print("5. Add Grades (Not for Assignments)")
        print("6. Remove Grades")
        print("7. Back to Course Selection")
        choice = input("Enter your choice: ")
        if choice == "1":
            view_attendance_by_course(course_id)
        elif choice == "2":
            add_attendance(course_id, role='faculty')
        elif choice == "3":
            remove_attendance(course_id)
        elif choice == "4":
            view_grades_by_student(course_id)
        elif choice == "5":
            add_grades(email, course_id, role='faculty')
        elif choice == "6":
            remove_grades(email, course_id, role='faculty')
        elif choice == "7":
            break
        else:
            print("Invalid choice! Try again.")

# TA Dashboard
def ta_menu(email, courses):
    while True:
        print("\nTA Dashboard")
        print("Your Courses:")
        for idx, course in enumerate(courses, 1):
            print(f"{idx}. {course['Course ID']} - {course['Course Name']}")
        course_choice = input("Select the course to manage (or 'logout' to exit): ")
        if course_choice.lower() == 'logout':
            print("Logging out...")
            break
        try:
            course_idx = int(course_choice) - 1
            if 0 <= course_idx < len(courses):
                selected_course_id = courses[course_idx]['Course ID']
                ta_course_menu(email, selected_course_id)
            else:
                print("Invalid choice! Please try again.")
        except ValueError:
            print("Invalid input! Please enter a number.")

def ta_course_menu(email, course_id):
    while True:
        print(f"\nTA Course Dashboard (Course ID: {course_id})")
        print("1. Assign Grade")
        print("2. Remove Grade")
        print("3. Back to Course Selection")
        choice = input("Enter your choice: ")

        if choice == "1":
            assign_grade(course_id)
        elif choice == "2":
            remove_grade(course_id)
        elif choice == "3":
            break
        else:
            print("Invalid choice! Try again.")

def assign_grade(course_id):
    student_id = input("Enter Student ID: ")
    grade = input("Enter Grade: ")

    # Verifying if the student is registered for the course
    if not is_student_registered(student_id, course_id):
        print(f"Student ID {student_id} is not registered for the course: {course_id}.")
        return

    # Assign grade in grades.csv
    updated = False
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades = list(reader)

    for row in grades:
        if row['Student ID'] == student_id and row['Course ID'] == course_id:
            row['Assignment'] = grade
            updated = True
            break

    if updated:
        with open(GRADES_FILE, 'w', newline='') as f:
            fieldnames = ['Student ID', 'Course ID', 'Quiz 1', 'Quiz 2', 'Mid Sem', 'End Sem', 'Project', 'Assignment']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(grades)
        print(f"Grade assigned for Student ID: {student_id} in Course: {course_id}.")
    else:
        print("Failed to assign grade.")

def remove_grade(course_id):
    student_id = input("Enter Student ID to remove grade for: ")

    # Verifying if the student is registered for the course
    if not is_student_registered(student_id, course_id):
        print(f"Student ID {student_id} is not registered for the course: {course_id}.")
        return

    # Remove grade from grades.csv
    updated = False
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades = list(reader)

    for row in grades:
        if row['Student ID'] == student_id and row['Course ID'] == course_id:
            row['Assignment'] = ''
            updated = True
            break

    if updated:
        with open(GRADES_FILE, 'w', newline='') as f:
            fieldnames = ['Student ID', 'Course ID', 'Quiz 1', 'Quiz 2', 'Mid Sem', 'End Sem', 'Project', 'Assignment']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(grades)
        print(f"Grade removed for Student ID: {student_id} in Course: {course_id}.")
    else:
        print("Failed to remove grade.")

# Admin Dashboard
def admin_menu():
    while True:
        print("\nAdmin Dashboard")
        print("1. View All Users")
        print("2. Add Users")
        print("3. Remove Users")
        print("4. Add Course")
        print("5. Update Course")
        print("6. Generate Student Report")
        print("7. View All Courses")
        print("8. Logout")
        choice = input("Enter your choice: ")
        if choice == "1":
            view_all_users()
        elif choice == "2":
            add_user()
        elif choice == "3":
            remove_user()
        elif choice == "4":
            add_course()
        elif choice == "5":
            update_course()
        elif choice == "6":
            generate_student_report()
        elif choice == "7":
            view_all_courses()
        elif choice == "8":
            print("Logging out...")
            break
        else:
            print("Invalid choice! Try again.")

def view_all_users():
    print("\nAll Users in the System:")

    print("\nStudents:")
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                print(f"ID: {row['ID']}, Name: {row['Name']}, Email: {row['Email']}")
    else:
        print("No students available.")

    print("\nFaculty:")
    if os.path.exists(FACULTY_FILE):
        with open(FACULTY_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                print(f"Name: {row['Name']}, Email: {row['Email']}")
    else:
        print("No faculty members available.")

    print("\nTAs:")
    if os.path.exists(TAS_FILE):
        with open(TAS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                print(f"Name: {row['Name']}, Email: {row['Email']}")
    else:
        print("No TAs available.")

    print("\nAdmins:")
    if os.path.exists(ADMINS_FILE):
        with open(ADMINS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                print(f"Username: {row['Username']}, Email: {row['Email']}")
    else:
        print("No admins available.")

def add_user():
    user_type = input("Enter User Type (Student/Faculty/TA/Admin): ").lower()
    if user_type == "student":
        student_id = input("Enter Student ID: ")
        name = input("Enter Name: ")
        email = input("Enter Email: ")
        password = input("Enter Password: ")
        with open(STUDENTS_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([student_id, name, email, password])
        print("Student added successfully!")
    elif user_type == "faculty":
        name = input("Enter Name: ")
        email = input("Enter Email: ")
        password = input("Enter Password: ")
        with open(FACULTY_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, email, password])
        print("Faculty added successfully!")
    elif user_type == "ta":
        name = input("Enter Name: ")
        email = input("Enter Email: ")
        password = input("Enter Password: ")
        with open(TAS_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, email, password])
        print("TA added successfully!")
    elif user_type == "admin":
        username = input("Enter Username: ")
        email = input("Enter Email: ")
        password = input("Enter Password: ")
        with open(ADMINS_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([username, email, password])
        print("Admin added successfully!")
    else:
        print("Invalid user type!")

def remove_user():
    user_type = input("Enter User Type (Student/Faculty/TA/Admin): ").lower()
    if user_type == "student":
        student_id = input("Enter Student ID to remove: ")
        with open(STUDENTS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = [row for row in reader if row['ID'] != student_id]

        with open(STUDENTS_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        with open(STUDENT_COURSES_FILE, 'r') as f:
            reader = csv.DictReader(f)
            sc_fieldnames = reader.fieldnames
            course_rows = [row for row in reader if row['Student ID'] != student_id]

        with open(STUDENT_COURSES_FILE, 'w', newline='') as f:
            sc_writer = csv.DictWriter(f, fieldnames=sc_fieldnames)
            sc_writer.writeheader()
            sc_writer.writerows(course_rows)

        print("Student removed successfully!")

    elif user_type == "faculty":
        email = input("Enter Faculty Email to remove: ")
        with open(FACULTY_FILE, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = [row for row in reader if row['Email'].lower() != email.lower()]

        with open(FACULTY_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        with open(COURSES_FILE, 'r') as f:
            reader = csv.DictReader(f)
            c_fieldnames = reader.fieldnames
            courses = list(reader)

        for course in courses:
            if course['Faculty Email'].lower() == email.lower():
                course['Faculty Email'] = ''

        with open(COURSES_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=c_fieldnames)
            writer.writeheader()
            writer.writerows(courses)

        print("Faculty removed successfully!")

    elif user_type == "ta":
        email = input("Enter TA Email to remove: ")
        with open(TAS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = [row for row in reader if row['Email'].lower() != email.lower()]

        with open(TAS_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        with open(COURSES_FILE, 'r') as f:
            reader = csv.DictReader(f)
            c_fieldnames = reader.fieldnames
            courses = list(reader)

        for course in courses:
            if course['TA Email'].lower() == email.lower():
                course['TA Email'] = ''

        with open(COURSES_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=c_fieldnames)
            writer.writeheader()
            writer.writerows(courses)

        print("TA removed successfully!")

    elif user_type == "admin":
        username = input("Enter Admin Username to remove: ")
        with open(ADMINS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = [row for row in reader if row['Username'].lower() != username.lower()]

        with open(ADMINS_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        print("Admin removed successfully!")

    else:
        print("Invalid user type!")

def add_course():
    course_id = input("Enter Course ID: ")
    course_name = input("Enter Course Name: ")
    faculty_email = input("Enter Faculty Email: ")
    ta_email = input("Enter TA Email: ")

    # Verify if faculty and TA exist
    if not user_exists(FACULTY_FILE, faculty_email):
        print("Faculty email does not exist. Please add the faculty first.")
        return
    if not user_exists(TAS_FILE, ta_email):
        print("TA email does not exist. Please add the TA first.")
        return

    with open(COURSES_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([course_id, course_name, faculty_email, ta_email])

    print(f"Course {course_name} (Course ID: {course_id}) has been added successfully!")

def update_course():
    course_id = input("Enter Course ID to update: ")
    courses = []
    course_found = False

    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Course ID'].lower() == course_id.lower():
                course_found = True
                print(f"Current Course Name: {row['Course Name']}")
                new_name = input("Enter new Course Name (leave blank to keep current): ")
                if new_name:
                    row['Course Name'] = new_name

                print(f"Current Faculty Email: {row['Faculty Email']}")
                new_faculty = input("Enter new Faculty Email (leave blank to keep current): ")
                if new_faculty:
                    if user_exists(FACULTY_FILE, new_faculty):
                        row['Faculty Email'] = new_faculty
                    else:
                        print("Faculty email does not exist. Keeping current faculty.")

                print(f"Current TA Email: {row['TA Email']}")
                new_ta = input("Enter new TA Email (leave blank to keep current): ")
                if new_ta:
                    if user_exists(TAS_FILE, new_ta):
                        row['TA Email'] = new_ta
                    else:
                        print("TA email does not exist. Keeping current TA.")

            courses.append(row)

    if course_found:
        with open(COURSES_FILE, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['Course ID', 'Course Name', 'Faculty Email', 'TA Email'])
            writer.writeheader()
            writer.writerows(courses)
        print(f"Course {course_id} has been updated successfully!")
    else:
        print(f"Course ID {course_id} not found.")

def user_exists(file, email, key_field='Email'):
    try:
        with open(file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row[key_field].lower() == email.lower():
                    return True
    except FileNotFoundError:
        print(f"Error: {file} not found.")
    return False

def view_all_courses():
    # Check if courses file exists
    if not os.path.exists(COURSES_FILE):
        print("No courses available.")
        return

    # Read all courses into a list
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        courses = list(reader)

    if not courses:
        print("No courses available.")
        return

    # Create a mapping of faculty email to faculty name for quick lookup
    faculty_map = {}
    if os.path.exists(FACULTY_FILE):
        with open(FACULTY_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                faculty_map[row['Email'].lower()] = row['Name']

    # Create a mapping of TA email to TA name for quick lookup
    ta_map = {}
    if os.path.exists(TAS_FILE):
        with open(TAS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                ta_map[row['Email'].lower()] = row['Name']

    # Create a mapping of student_id to (student_name, student_email)
    student_map = {}
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                student_map[row['ID']] = (row['Name'], row['Email'])

    # For listing who opted for each course, we will read student_courses
    course_students = {}
    if os.path.exists(STUDENT_COURSES_FILE):
        with open(STUDENT_COURSES_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cid = row['Course ID']
                sid = row['Student ID']
                if cid not in course_students:
                    course_students[cid] = []
                course_students[cid].append(sid)

    print("\n--- All Courses Information ---")
    for course in courses:
        course_id = course['Course ID']
        course_name = course['Course Name']
        faculty_email = course['Faculty Email']
        ta_email = course['TA Email']

        faculty_name = faculty_map.get(faculty_email.lower(), "Unknown Faculty") if faculty_email else "No Faculty Assigned"
        ta_name = ta_map.get(ta_email.lower(), "Unknown TA") if ta_email else "No TA Assigned"

        print(f"\nCourse ID: {course_id}")
        print(f"Course Name: {course_name}")
        print(f"Faculty: {faculty_name} ({faculty_email})" if faculty_email else "Faculty: Not Assigned")
        print(f"TA: {ta_name} ({ta_email})" if ta_email else "TA: Not Assigned")

        # Print the students who opted for this course
        enrolled_students = course_students.get(course_id, [])
        if enrolled_students:
            print("Enrolled Students:")
            for sid in enrolled_students:
                name, email = student_map.get(sid, ("Unknown Student", "Unknown Email"))
                print(f"- {name} (ID: {sid}, Email: {email})")
        else:
            print("No students have enrolled for this course.")

def view_attendance_by_course(course_id):
    print(f"\nAttendance Records for Course: {course_id}")

    with open(ATTENDANCE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        found = False

        # Check and print all attendance records for the course
        for row in reader:
            if row['Course ID'] == course_id:
                print(f"Student ID: {row['Student ID']}, Date: {row['Date']}, Status: {row['Status']}")
                found = True

        if not found:
            print("No attendance records found for this course.")

def view_attendance(student_id):
    # Find the courses the student is enrolled in
    courses = []
    with open(STUDENT_COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id:
                courses.append(row['Course ID'])

    if not courses:
        print("No courses registered.")
        return

    # Show the list of courses the student is enrolled in
    print("\nYour Registered Courses:")
    for idx, course_id in enumerate(courses, 1):
        course_name = get_course_name(course_id)
        print(f"{idx}. {course_id} - {course_name}")

    # Let the student choose a course
    try:
        course_choice = int(input(f"Select the course to view attendance (1-{len(courses)}): "))
        if course_choice < 1 or course_choice > len(courses):
            print("Invalid choice! Please try again.")
            return
    except ValueError:
        print("Invalid input! Please enter a number.")
        return

    # Get the course ID from the list based on the student's choice
    course_id = courses[course_choice - 1]
    course_name = get_course_name(course_id)
    print(f"\nAttendance Records for Course: {course_name} (Course ID: {course_id})")

    # print attendance records for the chosen course
    with open(ATTENDANCE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        found = False
        for row in reader:
            if row['Student ID'] == student_id and row['Course ID'] == course_id:
                print(f"Date: {row['Date']}, Status: {row['Status']}")
                found = True

        if not found:
            print("No attendance records found for this course.")

def get_course_name(course_id):
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Course ID'] == course_id:
                return row['Course Name']
    return "Unknown Course"

def view_grades(student_id):
    # Find the courses the student is enrolled in
    courses = []
    with open(STUDENT_COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id:
                courses.append(row['Course ID'])

    if not courses:
        print("No courses registered.")
        return

    # Show the list of courses the student is enrolled in
    print("\nYour Registered Courses:")
    for idx, course_id in enumerate(courses, 1):
        course_name = get_course_name(course_id)
        print(f"{idx}. {course_id} - {course_name}")

    # Let the student choose a course
    try:
        course_choice = int(input(f"Select the course to view grades (1-{len(courses)}): "))
        if course_choice < 1 or course_choice > len(courses):
            print("Invalid choice! Please try again.")
            return
    except ValueError:
        print("Invalid input! Please enter a number.")
        return

    # Get the course ID from the list based on the student's choice
    course_id = courses[course_choice - 1]
    course_name = get_course_name(course_id)
    print(f"\nGrades for Course: {course_name} (Course ID: {course_id})")

    # print grades for the chosen course in a columnar format
    found = False
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id and row['Course ID'] == course_id:
                found = True
                print(f"\n{'Exam':<15}{'Grade':<10}")
                print("-" * 25)
                print(f"{'Quiz 1':<15}{row['Quiz 1']:<10}")
                print(f"{'Quiz 2':<15}{row['Quiz 2']:<10}")
                print(f"{'Mid Sem':<15}{row['Mid Sem']:<10}")
                print(f"{'End Sem':<15}{row['End Sem']:<10}")
                print(f"{'Project':<15}{row['Project']:<10}")
                print(f"{'Assignment':<15}{row['Assignment']:<10}")
                break

    if not found:
        print(f"No grades found for Course ID {course_id}.")

def view_student_report(student_id):
    # Verify if the student exists
    student_name = get_student_name(student_id)
    if not student_name:
        print(f"Student ID {student_id} does not exist.")
        return

    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades_data = list(reader)

    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        courses = {row['Course ID']: row['Course Name'] for row in reader}

    # Filter grades for the specific student
    student_grades = [row for row in grades_data if row['Student ID'] == student_id]

    if not student_grades:
        print("No grades data found for your enrolled courses.")
        return

    report = []

    for grade_entry in student_grades:
        course_id = grade_entry['Course ID']
        course_name = courses.get(course_id, "Unknown Course")

        percentage = calculate_percentage(grade_entry)
        if percentage is None:
            letter_grade = "Incomplete Grades"
            percentage_display = "N/A"
        else:
            letter_grade = assign_letter_grade(percentage)
            percentage_display = f"{percentage:.2f}%"

        report.append({
            'Course ID': course_id,
            'Course Name': course_name,
            'Percentage': percentage_display,
            'Letter Grade': letter_grade
        })

    # Display the report
    print(f"\n--- Your Report ---")
    print(f"\n{'Course ID':<15}{'Course Name':<30}{'Percentage':<15}{'Letter Grade':<15}")
    print("-" * 75)
    for entry in report:
        print(f"{entry['Course ID']:<15}{entry['Course Name']:<30}{entry['Percentage']:<15}{entry['Letter Grade']:<15}")


def view_grades_by_student(course_id):
    student_id = input("Enter the Student ID to view grades: ")

    # Check if the student is enrolled in the faculty's course
    student_enrolled = False
    with open(STUDENT_COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id and row['Course ID'] == course_id:
                student_enrolled = True
                break

    if not student_enrolled:
        print(f"Student ID {student_id} is not enrolled in your course: {course_id}. Cannot view grades.")
        return

    # If the student is enrolled in the course, retrieve their grades
    course_name = get_course_name(course_id)
    print(f"\nGrades for Student ID {student_id} in Course: {course_name} (Course ID: {course_id})")

    found = False
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Student ID'] == student_id and row['Course ID'] == course_id:
                found = True
                # Print grades in a table format (columns)
                print(f"\n{'Exam':<15}{'Grade':<10}")
                print("-" * 25)
                print(f"{'Quiz 1':<15}{row['Quiz 1']:<10}")
                print(f"{'Quiz 2':<15}{row['Quiz 2']:<10}")
                print(f"{'Mid Sem':<15}{row['Mid Sem']:<10}")
                print(f"{'End Sem':<15}{row['End Sem']:<10}")
                print(f"{'Project':<15}{row['Project']:<10}")
                print(f"{'Assignment':<15}{row['Assignment']:<10}")
                break

    if not found:
        print(f"No grades found for Student ID {student_id} in Course: {course_id}.")

def add_attendance(course_id, role='faculty'):
    student_id = input("Enter Student ID: ")
    date = input("Enter Date (YYYY-MM-DD): ")

    # Verify if the student is registered for the course
    if not is_student_registered(student_id, course_id):
        print(f"Student ID {student_id} is not registered for the course: {course_id}.")
        return

    # Read all existing attendance records
    with open(ATTENDANCE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Check if the attendance for this student, course, and date already exists
    existing_attendance = [row for row in rows if row['Student ID'] == student_id and row['Date'] == date and row['Course ID'] == course_id]

    if existing_attendance:
        # If attendance exists for the same course, ask if the user wants to overwrite
        print(f"Attendance for Student ID: {student_id} on {date} already exists for course: {course_id}.")
        overwrite = input("Do you want to overwrite this attendance? (yes/no): ").strip().lower()
        if overwrite != "yes":
            print("Attendance not updated.")
            return
        # Remove existing attendance entry
        rows = [row for row in rows if not (row['Student ID'] == student_id and row['Date'] == date and row['Course ID'] == course_id)]

    # Ask for attendance status (Present or Absent)
    status = input("Enter Attendance Status (P for Present, A for Absent): ").strip().upper()

    if status not in ['P', 'A']:
        print("Invalid status! Please enter 'P' for Present or 'A' for Absent.")
        return

    # Add or update attendance entry for the specified course
    rows.append({'Student ID': student_id, 'Course ID': course_id, 'Date': date, 'Status': status})

    # Write back to the attendance file
    with open(ATTENDANCE_FILE, 'w', newline='') as f:
        fieldnames = ['Student ID', 'Course ID', 'Date', 'Status']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Attendance for Student ID: {student_id} on {date} has been successfully marked as '{status}' for Course: {course_id}.")

def remove_attendance(course_id):
    student_id = input("Enter Student ID to remove attendance for: ")
    date = input("Enter Date to remove attendance for (YYYY-MM-DD): ")

    # Read the existing attendance data
    with open(ATTENDANCE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        rows = [row for row in reader if not (row['Student ID'] == student_id and row['Course ID'] == course_id and row['Date'] == date)]

    # Rewrite the attendance data with the removed entry
    with open(ATTENDANCE_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['Student ID', 'Course ID', 'Date', 'Status'])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Attendance for Student ID {student_id} in Course: {course_id} on {date} has been removed.")

def add_grades(email, course_id, role='faculty'):
    # Validate that the user is assigned to the course
    assigned_courses = get_courses_by_faculty_email(email) if role == 'faculty' else get_courses_by_admin_email(email)
    if not any(course['Course ID'] == course_id for course in assigned_courses):
        print("You are not assigned to this course!")
        return

    # Choose grade component
    component = input("Enter Grade Component (Quiz 1/Quiz 2/Mid Sem/End Sem/Project/Assignment): ").strip()

    # Ensure that only admins can add grades for assignments
    if component.lower() == 'assignment' and role != 'admin':
        print("You are not authorized to add grades for assignments!")
        return

    # Get the student ID and validate the course
    student_id = input("Enter Student ID: ")

    # Check if the student is enrolled in the course
    if not is_student_registered(student_id, course_id):
        print(f"Student ID {student_id} is not enrolled in your course: {course_id}. Cannot assign grade.")
        return

    # Now that we have validated that the student is enrolled in the user's course, proceed to add the grade.
    print(f"Assigning {component} grade for Student ID: {student_id} in Course: {course_id}.")

    # Read existing grades to check if the student already has a record in this course
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades = list(reader)

    grade_row = None
    for row in grades:
        if row['Student ID'] == student_id and row['Course ID'] == course_id:
            grade_row = row
            break

    # If no existing grade record is found, create a new row
    if not grade_row:
        grade_row = {
            'Student ID': student_id,
            'Course ID': course_id,
            'Quiz 1': '',
            'Quiz 2': '',
            'Mid Sem': '',
            'End Sem': '',
            'Project': '',
            'Assignment': ''
        }
        grades.append(grade_row)

    grade_value = input(f"Enter grade for {component}: ").strip()

    # Validate that the grade is a numeric value between 0 and 100
    if not grade_value.isdigit():
        print("Invalid grade! Please enter a numeric value.")
        return
    grade_value = float(grade_value)
    if grade_value < 0 or grade_value > 100:
        print("Invalid grade! Please enter a value.")
        return

    if component == 'Quiz 1':
        grade_row['Quiz 1'] = grade_value
    elif component == 'Quiz 2':
        grade_row['Quiz 2'] = grade_value
    elif component == 'Mid Sem':
        grade_row['Mid Sem'] = grade_value
    elif component == 'End Sem':
        grade_row['End Sem'] = grade_value
    elif component == 'Project':
        grade_row['Project'] = grade_value
    elif component == 'Assignment':
        grade_row['Assignment'] = grade_value
    else:
        print("Invalid grade component!")
        return

    # Write the updated data back to the grades file
    with open(GRADES_FILE, 'w', newline='') as f:
        fieldnames = ['Student ID', 'Course ID', 'Quiz 1', 'Quiz 2', 'Mid Sem', 'End Sem', 'Project', 'Assignment']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(grades)

    print(f"{component} grade for Student ID {student_id} in Course: {course_id} has been successfully assigned!")

def remove_grades(email, course_id, role='faculty'):
    student_id = input("Enter Student ID to remove grade for: ")

    # Check if the student is enrolled in the user's course
    if not is_student_registered(student_id, course_id):
        print(f"Student ID {student_id} is not enrolled in your course: {course_id}.")
        return

    # Remove grade from grades.csv
    updated = False
    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades = list(reader)

    for row in grades:
        if row['Student ID'] == student_id and row['Course ID'] == course_id:
            row['Quiz 1'] = ''
            row['Quiz 2'] = ''
            row['Mid Sem'] = ''
            row['End Sem'] = ''
            row['Project'] = ''
            row['Assignment'] = ''
            updated = True
            break

    if updated:
        with open(GRADES_FILE, 'w', newline='') as f:
            fieldnames = ['Student ID', 'Course ID', 'Quiz 1', 'Quiz 2', 'Mid Sem', 'End Sem', 'Project', 'Assignment']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(grades)
        print(f"All grades removed for Student ID: {student_id} in Course: {course_id}.")
    else:
        print("Failed to remove grades.")

def get_courses_by_faculty_email(email):
    courses = []
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['Faculty Email'].lower() == email.lower():
                courses.append(row)
    return courses

def get_courses_by_admin_email(email):
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)

def get_courses_by_ta_email(email):
    courses = []
    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['TA Email'].lower() == email.lower():
                courses.append(row)
    return courses

def calculate_percentage(grades):
    weights = {
        'Quiz 1': 10,
        'Quiz 2': 10,
        'Mid Sem': 15,
        'End Sem': 25,
        'Project': 25,
        'Assignment': 15
    }

    # Calculate the weighted sum
    weighted_sum = 0
    for component, weight in weights.items():
        grade = grades.get(component, '')
        if grade.strip() == '':
            return None  # Incomplete grades
        try:
            grade_value = float(grade)
        except ValueError:
            print(f"Invalid grade value for {component}: {grade}")
            return None
        
        # Validate the grade value (should be between 0 and 100)
        if grade_value < 0 or grade_value > 100:
            print(f"Invalid grade value for {component}: {grade_value} (must be between 0 and 100)")
            return None

        weighted_sum += grade_value * weight

    # Since total weights sum up to 100, divide by 100 to get percentage
    percentage = weighted_sum / 100.0
    return percentage

def assign_letter_grade(percentage):
    if 90 <= percentage <= 100:
        return "A+"
    elif 80 <= percentage < 90:
        return "A-"
    elif 70 <= percentage < 80:
        return "B+"
    elif 60 <= percentage < 70:
        return "B-"
    elif 50 <= percentage < 60:
        return "C+"
    elif 40 <= percentage < 50:
        return "C-"
    elif 30 <= percentage < 40:
        return "D"
    else:
        return "F"

def generate_student_report():
    print("\n--- Generate Student Report ---")
    student_id = input("Enter the Student ID to generate report for: ")

    # Verify if the student exists
    student_name = get_student_name(student_id)
    if not student_name:
        print(f"Student ID {student_id} does not exist.")
        return

    with open(GRADES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        grades_data = list(reader)

    with open(COURSES_FILE, 'r') as f:
        reader = csv.DictReader(f)
        courses = {row['Course ID']: row['Course Name'] for row in reader}

    # Filter grades for the specific student
    student_grades = [row for row in grades_data if row['Student ID'] == student_id]

    if not student_grades:
        print(f"No grades data found for Student ID {student_id}.")
        return

    report = []

    for grade_entry in student_grades:
        course_id = grade_entry['Course ID']
        course_name = courses.get(course_id, "Unknown Course")

        percentage = calculate_percentage(grade_entry)
        if percentage is None:
            letter_grade = "Incomplete Grades"
            percentage_display = "N/A"
        else:
            letter_grade = assign_letter_grade(percentage)
            percentage_display = f"{percentage:.2f}%"

        report.append({
            'Course ID': course_id,
            'Course Name': course_name,
            'Percentage': percentage_display,
            'Letter Grade': letter_grade
        })

    # Display the report
    print(f"\n--- Report for {student_name} (Student ID: {student_id}) ---")
    print(f"\n{'Course ID':<15}{'Course Name':<30}{'Percentage':<15}{'Letter Grade':<15}")
    print("-" * 75)
    for entry in report:
        print(f"{entry['Course ID']:<15}{entry['Course Name']:<30}{entry['Percentage']:<15}{entry['Letter Grade']:<15}")

def get_student_name(student_id):
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['ID'] == student_id:
                    return row['Name']
    return None

if __name__ == "__main__":
    initialize_data()
    while True:
        login()
