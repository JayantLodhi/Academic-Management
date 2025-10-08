# Academic Management System

Lightweight **CLI-based academic management system** implemented in **Python**, using **CSV files** for persistent storage.

---

### 👥 Authors  
- **Jayant Lodhi** (2024210009)  

---

## 📘 Project Summary
This repository contains a **command-line Academic Management System** that supports four user roles:

- **Student**
- **Faculty**
- **Teaching Assistant (TA)**
- **Admin**

Each role has its own permissions for viewing or updating academic records. The project demonstrates **role-based access**, **file handling**, and **data management** using CSV files.

---

## 🚀 Key Features
- 🔑 Role-based login: Student, Faculty, TA, Admin.
- 🎓 **Students:** view attendance, grades, and register for courses.
- 👩‍🏫 **Faculty:** manage attendance, add/remove non-assignment grades, view course grades.
- 🧑‍💻 **TAs:** manage *assignment* grades for assigned courses.
- 🛠 **Admin:** manage users, courses, and generate reports.
- 📁 Data stored in CSV files for easy inspection and portability.

---

## ⚙️ Assumptions & Limitations
- CSV storage only — no database or concurrent access.
- Passwords stored in plain text (not secure).
- Minimal input validation.
- Designed for single-user CLI operation.
- `initialize_data()` must be called once to set up CSVs and default admin.

---

## 📂 Project Structure
| File / CSV | Purpose |
|-------------|----------|
| `main.py` | Entry point (CLI menus). |
| `students.csv` | Student credentials and data. |
| `faculty.csv` | Faculty credentials. |
| `tas.csv` | Teaching Assistant credentials. |
| `admins.csv` | Admin user data. |
| `courses.csv` | Course list and metadata. |
| `student_courses.csv` | Enrollments mapping (student_id, course_id). |
| `attendance.csv` | Attendance records. |
| `grades.csv` | Grades for exams, projects, assignments, etc. |

---

## 🧠 How It Works
1. User selects role and logs in.
2. The app authenticates using CSV data.
3. The corresponding role menu appears.
4. Each action updates or reads from the appropriate CSV file.

---

## ▶️ Usage — Quick Start
```bash
python3 main.py
```
If first time running, ensure CSVs are initialized using `initialize_data()`.

---


## 📜 Acknowledgements
this project was developed as the part of coursework / term project.

---
