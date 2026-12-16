
import streamlit as st
import sqlite3

# Page configuration
st.set_page_config(
    page_title="Student Grade Management",
    page_icon="🎓",
    layout="wide"
)

# Header
st.title("🎓 Student Grade Management System")
st.caption("Manage student details, marks and grades")

# Database connection
def connect():
    return sqlite3.connect("students.db")


# Create database and update columns
def create_table():

    conn = connect()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            roll_no TEXT,
            physics INTEGER DEFAULT 0,
            chemistry INTEGER DEFAULT 0,
            maths INTEGER DEFAULT 0,
            english INTEGER DEFAULT 0,
            computer INTEGER DEFAULT 0
        )
    """)

    # Check existing columns
    existing = [
        row[1] for row in
        conn.execute("PRAGMA table_info(students)").fetchall()
    ]

    # Add missing columns
    required = {
        "name": "TEXT",
        "roll_no": "TEXT",
        "physics": "INTEGER DEFAULT 0",
        "chemistry": "INTEGER DEFAULT 0",
        "maths": "INTEGER DEFAULT 0",
        "english": "INTEGER DEFAULT 0",
        "computer": "INTEGER DEFAULT 0"
    }

    for column, datatype in required.items():

        if column not in existing:
            conn.execute(
                f"ALTER TABLE students ADD COLUMN {column} {datatype}"
            )

    conn.commit()
    conn.close()


create_table()


# Calculate Grade
def get_grade(percentage):

    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 40:
        return "D"
    else:
        return "F"


# Calculate Pass or Fail
def get_result(marks):

    if all(mark >= 35 for mark in marks):
        return "Pass"

    return "Fail"


# Calculate total, percentage, grade and result
def calculate(row):

    marks = list(row[3:8])

    total = sum(marks)
    percentage = total / 5
    grade = get_grade(percentage)
    result = get_result(marks)

    return total, percentage, grade, result


# Fetch all students
def get_students():

    conn = connect()

    students = conn.execute("""
        SELECT id, name, roll_no, physics, chemistry,
        maths, english, computer
        FROM students
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return students


# Validate marks
def valid_marks(marks):

    return all(0 <= mark <= 100 for mark in marks)


# Sidebar
st.sidebar.title("📚 Navigation")

menu = st.sidebar.radio(
    "Select Menu",
    [
        "Dashboard",
        "Add Student",
        "View Students",
        "Edit Student",
        "Delete Student"
    ]
)


# ---------------- DASHBOARD ----------------


# Dashboard
if menu == "Dashboard":

    st.header("📊 Student Dashboard")

    students = get_students()

    if students:

        st.subheader("Student Records")

        records = []

        for row in students:

            total, percentage, grade, result = calculate(row)

            records.append({
                "Name": row[1],
                "Roll No": row[2],
                "Physics": row[3],
                "Chemistry": row[4],
                "Maths": row[5],
                "English": row[6],
                "Computer": row[7],
                "Total": f"{total}/500",
                "Percentage": f"{percentage:.2f}%",
                "Grade": grade,
                "Result": result
            })

        st.dataframe(
            records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No student records available.")



# ---------------- ADD STUDENT ----------------

elif menu == "Add Student":

    st.header("➕ Add Student")

    with st.form("add_student_form"):

        name = st.text_input("Student Name")
        roll = st.text_input("Roll Number")

        physics = st.number_input("Physics", 0, 100, 0)
        chemistry = st.number_input("Chemistry", 0, 100, 0)
        maths = st.number_input("Maths", 0, 100, 0)
        english = st.number_input("English", 0, 100, 0)
        computer = st.number_input("Computer", 0, 100, 0)

        submit = st.form_submit_button("Add Student")

        if submit:

            marks = [
                physics, chemistry, maths,
                english, computer
            ]

            if not name.strip() or not roll.strip():

                st.error("Enter student name and roll number.")

            elif not valid_marks(marks):

                st.error("Marks must be between 0 and 100.")

            else:

                conn = connect()

                existing = conn.execute(
                    "SELECT id FROM students WHERE roll_no = ?",
                    (roll,)
                ).fetchone()

                if existing:

                    st.error("Roll number already exists.")

                else:

                    conn.execute("""
                        INSERT INTO students (
                            name, roll_no, physics, chemistry,
                            maths, english, computer
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        name, roll, physics, chemistry,
                        maths, english, computer
                    ))

                    conn.commit()

                    st.success("Student added successfully!")

                conn.close()


# ---------------- VIEW STUDENTS ----------------

elif menu == "View Students":

    st.header("📋 View Students")

    students = get_students()

    if students:

        for row in students:

            total, percentage, grade, result = calculate(row)

            with st.expander(f"{row[1]} - {row[2]}"):

                st.write("Physics:", row[3])
                st.write("Chemistry:", row[4])
                st.write("Maths:", row[5])
                st.write("English:", row[6])
                st.write("Computer:", row[7])

                st.write("Total Marks:", total, "/ 500")
                st.write("Percentage:", f"{percentage:.2f}%")
                st.write("Grade:", grade)
                st.write("Result:", result)

    else:

        st.info("No students available.")


# ---------------- EDIT STUDENT ----------------

elif menu == "Edit Student":

    st.header("✏️ Edit Student")

    students = get_students()

    if students:

        selected = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}"
        )

        student = next(
            row for row in students
            if row[0] == selected[0]
        )

        with st.form("edit_student_form"):

            name = st.text_input("Student Name", student[1])
            roll = st.text_input("Roll Number", student[2])

            physics = st.number_input(
                "Physics", 0, 100, int(student[3])
            )

            chemistry = st.number_input(
                "Chemistry", 0, 100, int(student[4])
            )

            maths = st.number_input(
                "Maths", 0, 100, int(student[5])
            )

            english = st.number_input(
                "English", 0, 100, int(student[6])
            )

            computer = st.number_input(
                "Computer", 0, 100, int(student[7])
            )

            update = st.form_submit_button("Update Student")

            if update:

                marks = [
                    physics, chemistry, maths,
                    english, computer
                ]

                if not name.strip() or not roll.strip():

                    st.error("Enter student name and roll number.")

                elif not valid_marks(marks):

                    st.error("Marks must be between 0 and 100.")

                else:

                    conn = connect()

                    duplicate = conn.execute("""
                        SELECT id FROM students
                        WHERE roll_no = ? AND id != ?
                    """, (roll, student[0])).fetchone()

                    if duplicate:

                        st.error("Roll number already exists.")

                    else:

                        conn.execute("""
                            UPDATE students SET
                            name = ?,
                            roll_no = ?,
                            physics = ?,
                            chemistry = ?,
                            maths = ?,
                            english = ?,
                            computer = ?
                            WHERE id = ?
                        """, (
                            name, roll, physics, chemistry,
                            maths, english, computer, student[0]
                        ))

                        conn.commit()

                        st.success("Student updated successfully!")

                        st.rerun()

                    conn.close()

    else:

        st.info("No students available.")


# ---------------- DELETE STUDENT ----------------

elif menu == "Delete Student":

    st.header("🗑️ Delete Student")

    students = get_students()

    if students:

        selected = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}"
        )

        confirm = st.checkbox("Confirm Delete")

        if st.button("Delete Student"):

            if confirm:

                conn = connect()

                conn.execute(
                    "DELETE FROM students WHERE roll_no = ?",
                    (selected[2],)
                )

                conn.commit()
                conn.close()

                st.success("Student deleted successfully!")

                st.rerun()

            else:

                st.warning("Please confirm before deleting.")

    else:

        st.info("No students available.")


# Footer
st.divider()

st.caption("Developed using Python, Streamlit and SQLite")
