# ==========================
# IMPORTS
# ==========================
from flask import Flask, render_template, request, redirect, session, send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook
import os
import qrcode
import mysql.connector

from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    send_file
)

from werkzeug.utils import secure_filename

from reportlab.pdfgen import canvas

from openpyxl import Workbook


# ==========================
# FLASK APP
# ==========================

app = Flask(__name__)

app.secret_key = "student_management_secret"

app.config["UPLOAD_FOLDER"] = "static/uploads"


# ==========================
# MYSQL CONNECTION
# ==========================

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="sql123",
    database="student_management"
)

mycursor = mydb.cursor()

print("MySQL Connected:", mydb.is_connected())


# ==========================
# HOME / DASHBOARD
# ==========================

@app.route("/")
def home():

    # Login check
    if "user" not in session:
        return redirect("/login")


    # --------------------------
    # Total Students
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students"
    )

    total_students = mycursor.fetchone()[0]


    # --------------------------
    # BSc IT
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students WHERE course=%s",
        ("BSc IT",)
    )

    bscit_students = mycursor.fetchone()[0]


    # --------------------------
    # BMS
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students WHERE course=%s",
        ("BMS",)
    )

    bms_students = mycursor.fetchone()[0]


    # --------------------------
    # BSc CS
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students WHERE course=%s",
        ("BSc CS",)
    )

    bsccs_students = mycursor.fetchone()[0]


    # --------------------------
    # BSc Data Science
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students WHERE course=%s",
        ("BSc Data Science",)
    )

    datasci_students = mycursor.fetchone()[0]


    # --------------------------
    # Admin Details
    # --------------------------

    mycursor.execute(
        "SELECT * FROM admin LIMIT 1"
    )

    admin = mycursor.fetchone()


    # --------------------------
    # Notice Count
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM notice"
    )

    notice_count = mycursor.fetchone()[0]


    # --------------------------
    # Recent Students
    # --------------------------

    mycursor.execute("""
        SELECT id, name, course
        FROM students
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_students = mycursor.fetchall()


    # --------------------------
    # Chart Data
    # --------------------------

    labels = [
        "BSc IT",
        "BMS",
        "BSc CS",
        "BSc Data Science"
    ]

    values = [
        bscit_students,
        bms_students,
        bsccs_students,
        datasci_students
    ]


    # --------------------------
    # Dashboard
    # --------------------------

    return render_template(
        "index.html",

        total_students=total_students,

        bscit_students=bscit_students,

        bms_students=bms_students,

        bsccs_students=bsccs_students,

        datasci_students=datasci_students,

        admin=admin,

        recent_students=recent_students,

        notice_count=notice_count,

        labels=labels,

        values=values
    )
# ==========================
# ADD STUDENT
# ==========================

@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        # Student Details
        name = request.form["student_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        course = request.form["course"]

        # Photo
        photo = request.files.get("photo")

        filename = None

        if photo and photo.filename != "":

            filename = secure_filename(photo.filename)

            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

        # Insert Student
        query = """
            INSERT INTO students
            (
                name,
                email,
                phone,
                course,
                photo
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s
            )
        """

        values = (
            name,
            email,
            phone,
            course,
            filename
        )

        mycursor.execute(query, values)

        mydb.commit()

        return redirect("/view_students")

    return render_template("add_student.html")

# ==========================
# VIEW STUDENTS
# ==========================

@app.route("/view_students")
def view_students():

    if "user" not in session:
        return redirect("/login")


    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course,
            photo,
            rank_no
        FROM students
        ORDER BY id DESC
    """)


    students = mycursor.fetchall()


    return render_template(
        "view_students.html",
        students=students
    )


# ==========================
# SEARCH STUDENT
# ==========================

@app.route("/search_student")
def search_student():

    if "user" not in session:
        return redirect("/login")


    search = request.args.get(
        "search",
        ""
    )


    if search:

        query = """
            SELECT
                id,
                name,
                email,
                phone,
                course,
                photo,
                rank_no
            FROM students
            WHERE
                name LIKE %s
                OR email LIKE %s
                OR phone LIKE %s
                OR course LIKE %s
            ORDER BY id DESC
        """

        keyword = "%" + search + "%"


        mycursor.execute(
            query,
            (
                keyword,
                keyword,
                keyword,
                keyword
            )
        )


    else:

        mycursor.execute("""
            SELECT
                id,
                name,
                email,
                phone,
                course,
                photo,
                rank_no
            FROM students
            ORDER BY id DESC
        """)


    students = mycursor.fetchall()


    return render_template(
        "search_student.html",
        students=students,
        search=search
    )


# ==========================
# DELETE STUDENT
# ==========================

@app.route("/delete_student/<int:id>")
def delete_student(id):

    if "user" not in session:
        return redirect("/login")


    mycursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    mydb.commit()


    return redirect("/view_students")


# ==========================
# UPDATE STUDENT
# ==========================

@app.route(
    "/update_student/<int:id>",
    methods=["GET", "POST"]
)
def update_student(id):

    if "user" not in session:
        return redirect("/login")


    # --------------------------
    # Get Student
    # --------------------------

    mycursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = mycursor.fetchone()


    if not student:
        return "Student not found"


    # --------------------------
    # Update
    # --------------------------

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        phone = request.form["phone"]

        course = request.form["course"]


        # --------------------------
        # New Photo
        # --------------------------

        photo = request.files.get("photo")


        if photo and photo.filename != "":

            filename = secure_filename(
                photo.filename
            )


            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )


            query = """
                UPDATE students
                SET
                    name=%s,
                    email=%s,
                    phone=%s,
                    course=%s,
                    photo=%s
                WHERE id=%s
            """


            values = (
                name,
                email,
                phone,
                course,
                filename,
                id
            )


        else:

            query = """
                UPDATE students
                SET
                    name=%s,
                    email=%s,
                    phone=%s,
                    course=%s
                WHERE id=%s
            """


            values = (
                name,
                email,
                phone,
                course,
                id
            )


        mycursor.execute(
            query,
            values
        )

        mydb.commit()


        return redirect("/view_students")


    return render_template(
        "update_student.html",
        student=student
    )
# ==========================
# LOGIN
# ==========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]


        # Check admin login

        mycursor.execute("""
            SELECT *
            FROM admin
            WHERE username=%s
            AND password=%s
        """, (username, password))


        admin = mycursor.fetchone()


        if admin:

            session["user"] = username

            return redirect("/")


        return render_template(
            "login.html",
            error="Invalid username or password"
        )


    return render_template(
        "login.html"
    )


# ==========================
# LOGOUT
# ==========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# ==========================
# CHANGE PASSWORD
# ==========================

@app.route(
    "/change_password",
    methods=["GET", "POST"]
)
def change_password():

    if "user" not in session:
        return redirect("/login")


    if request.method == "POST":

        old_password = request.form[
            "old_password"
        ]

        new_password = request.form[
            "new_password"
        ]

        confirm_password = request.form[
            "confirm_password"
        ]


        # Check old password

        mycursor.execute("""
            SELECT password
            FROM admin
            WHERE username=%s
        """, (session["user"],))


        result = mycursor.fetchone()


        if not result:

            return render_template(
                "change_password.html",
                error="Admin not found"
            )


        if old_password != result[0]:

            return render_template(
                "change_password.html",
                error="Old password is incorrect"
            )


        # Confirm password

        if new_password != confirm_password:

            return render_template(
                "change_password.html",
                error="New passwords do not match"
            )


        # Update password

        mycursor.execute("""
            UPDATE admin
            SET password=%s
            WHERE username=%s
        """, (
            new_password,
            session["user"]
        ))


        mydb.commit()


        return redirect("/")


    return render_template(
        "change_password.html"
    )


# ==========================
# EDIT ADMIN PROFILE
# ==========================

@app.route(
    "/edit_profile",
    methods=["GET", "POST"]
)
def edit_profile():

    if "user" not in session:
        return redirect("/login")


    # --------------------------
    # Save Changes
    # --------------------------

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        phone = request.form["phone"]


        photo = request.files.get("photo")


        # --------------------------
        # New Photo
        # --------------------------

        if photo and photo.filename != "":

            filename = secure_filename(
                photo.filename
            )


            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )


            query = """
                UPDATE admin
                SET
                    name=%s,
                    email=%s,
                    phone=%s,
                    photo=%s
                WHERE username=%s
            """


            values = (
                name,
                email,
                phone,
                filename,
                session["user"]
            )


        # --------------------------
        # Without New Photo
        # --------------------------

        else:

            query = """
                UPDATE admin
                SET
                    name=%s,
                    email=%s,
                    phone=%s
                WHERE username=%s
            """


            values = (
                name,
                email,
                phone,
                session["user"]
            )


        mycursor.execute(
            query,
            values
        )

        mydb.commit()


        return redirect("/")


    # --------------------------
    # Get Admin
    # --------------------------

    mycursor.execute("""
        SELECT *
        FROM admin
        WHERE username=%s
    """, (session["user"],))


    admin = mycursor.fetchone()


    return render_template(
        "edit_profile.html",
        admin=admin
    )
# ==========================
# FEES
# ==========================

@app.route("/fees")
def fees():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            students.id,
            students.name,
            COALESCE(fees.total_fees, 0),
            COALESCE(fees.paid_fees, 0)
        FROM students
        LEFT JOIN fees
        ON students.id = fees.student_id
        ORDER BY students.id DESC
    """)

    data = mycursor.fetchall()

    return render_template(
        "fees.html",
        data=data
    )


# ==========================
# ADD FEES
# ==========================

@app.route(
    "/add_fees/<int:id>",
    methods=["GET", "POST"]
)
def add_fees(id):

    if "user" not in session:
        return redirect("/login")


    mycursor.execute(
        "SELECT id, name FROM students WHERE id=%s",
        (id,)
    )

    student = mycursor.fetchone()


    if not student:
        return "Student not found"


    if request.method == "POST":

        total_fees = float(
            request.form["total_fees"]
        )

        paid_fees = float(
            request.form["paid_fees"]
        )


        # Check existing fee record

        mycursor.execute("""
            SELECT id
            FROM fees
            WHERE student_id=%s
        """, (id,))


        existing = mycursor.fetchone()


        if existing:

            mycursor.execute("""
                UPDATE fees
                SET
                    total_fees=%s,
                    paid_fees=%s
                WHERE student_id=%s
            """, (
                total_fees,
                paid_fees,
                id
            ))


        else:

            mycursor.execute("""
                INSERT INTO fees
                (
                    student_id,
                    total_fees,
                    paid_fees
                )
                VALUES (%s, %s, %s)
            """, (
                id,
                total_fees,
                paid_fees
            ))


        mydb.commit()


        return redirect("/fees")


    return render_template(
        "add_fees.html",
        student=student
    )


# ==========================
# VIEW FEES
# ==========================

@app.route("/view_fees")
def view_fees():

    if "user" not in session:
        return redirect("/login")


    mycursor.execute("""
        SELECT
            students.id,
            students.name,
            COALESCE(fees.total_fees, 0),
            COALESCE(fees.paid_fees, 0),
            (
                COALESCE(fees.total_fees, 0)
                -
                COALESCE(fees.paid_fees, 0)
            ) AS pending
        FROM students
        LEFT JOIN fees
        ON students.id = fees.student_id
        ORDER BY students.id DESC
    """)


    data = mycursor.fetchall()


    return render_template(
        "view_fees.html",
        data=data
    )


# ==========================
# DELETE FEES
# ==========================

@app.route("/delete_fees/<int:id>")
def delete_fees(id):

    if "user" not in session:
        return redirect("/login")


    mycursor.execute("""
        DELETE FROM fees
        WHERE student_id=%s
    """, (id,))


    mydb.commit()


    return redirect("/fees")


# ==========================
# MARKS MANAGEMENT
# ==========================

@app.route("/marks")
def marks():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name
        FROM students
        ORDER BY id DESC
    """)

    students = mycursor.fetchall()

    return render_template(
        "marks.html",
        students=students
    )


# ==========================
# ADD MARKS
# ==========================

@app.route("/add_marks/<int:id>", methods=["GET", "POST"])
def add_marks(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute(
        "SELECT id, name FROM students WHERE id=%s",
        (id,)
    )

    student = mycursor.fetchone()

    if not student:
        return "Student not found"


    if request.method == "POST":

        subject1 = int(request.form["subject1"])
        subject2 = int(request.form["subject2"])
        subject3 = int(request.form["subject3"])

        total = subject1 + subject2 + subject3

        percentage = total / 3


        if percentage >= 90:
            grade = "A+"

        elif percentage >= 75:
            grade = "A"

        elif percentage >= 60:
            grade = "B"

        elif percentage >= 50:
            grade = "C"

        else:
            grade = "Fail"


        mycursor.execute("""
            INSERT INTO marks
            (
                student_id,
                student_name,
                subject1,
                subject2,
                subject3,
                total,
                percentage,
                grade
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            student[0],
            student[1],
            subject1,
            subject2,
            subject3,
            total,
            percentage,
            grade
        ))

        mydb.commit()

        return redirect("/view_marks")


    return render_template(
        "add_marks.html",
        student=student
    )


# ==========================
# VIEW MARKS
# ==========================

@app.route("/view_marks")
def view_marks():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            student_id,
            student_name,
            subject1,
            subject2,
            subject3,
            total,
            percentage,
            grade
        FROM marks
        ORDER BY total DESC
    """)

    marks = mycursor.fetchall()


    # Update Rank
    rank = 1

    for row in marks:

        mycursor.execute("""
            UPDATE students
            SET rank_no=%s
            WHERE id=%s
        """,
        (
            rank,
            row[0]
        ))

        rank += 1


    mydb.commit()


    return render_template(
        "view_marks.html",
        marks=marks
    )



# ==========================
# DELETE MARKS
# ==========================

@app.route("/delete_marks/<int:id>")
def delete_marks(id):

    if "user" not in session:
        return redirect("/login")


    mycursor.execute("""
        DELETE FROM marks
        WHERE student_id=%s
    """, (id,))


    mydb.commit()


    return redirect("/view_marks")
# =================================================
# ATTENDANCE
# =================================================

@app.route("/attendance")
def attendance():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name
        FROM students
        ORDER BY id DESC
    """)

    students = mycursor.fetchall()

    return render_template(
        "attendance.html",
        students=students
    )


# =================================================
# MARK ATTENDANCE
# =================================================

@app.route(
    "/mark_attendance/<int:id>/<status>"
)
def mark_attendance(id, status):

    if "user" not in session:
        return redirect("/login")

    # Get student

    mycursor.execute("""
        SELECT
            id,
            name
        FROM students
        WHERE id=%s
    """, (id,))

    student = mycursor.fetchone()

    if not student:
        return "Student not found"


    # Insert attendance

    mycursor.execute("""
        INSERT INTO attendance
        (
            student_id,
            student_name,
            attendance_date,
            status
        )
        VALUES (%s, %s, CURDATE(), %s)
    """, (
        student[0],
        student[1],
        status
    ))

    mydb.commit()


    return redirect("/attendance")


# =================================================
# VIEW ATTENDANCE
# =================================================

@app.route("/view_attendance")
def view_attendance():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            student_id,
            student_name,
            attendance_date,
            status
        FROM attendance
        ORDER BY attendance_date DESC, id DESC
    """)

    attendance_data = mycursor.fetchall()


    return render_template(
        "view_attendance.html",
        attendance=attendance_data
    )


# =================================================
# DELETE ATTENDANCE
# =================================================

@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        DELETE FROM attendance
        WHERE id=%s
    """, (id,))

    mydb.commit()

    return redirect("/view_attendance")

# =================================================
# NOTICE BOARD
# =================================================

@app.route("/notice")
def notice():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            title,
            message,
            notice_date
        FROM notice
        ORDER BY notice_date DESC, id DESC
    """)

    notices = mycursor.fetchall()

    return render_template(
        "notice.html",
        notices=notices
    )


# =================================================
# ADD NOTICE
# =================================================

@app.route("/add_notice", methods=["GET", "POST"])
def add_notice():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        title = request.form["title"]
        message = request.form["message"]
        notice_date = request.form["notice_date"]

        mycursor.execute("""
            INSERT INTO notice
            (
                title,
                message,
                notice_date
            )
            VALUES (%s, %s, %s)
        """, (
            title,
            message,
            notice_date
        ))

        mydb.commit()

        return redirect("/notice")

    return render_template("add_notice.html")


# =================================================
# DELETE NOTICE
# =================================================

@app.route("/delete_notice/<int:id>")
def delete_notice(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        DELETE FROM notice
        WHERE id=%s
    """, (id,))

    mydb.commit()

    return redirect("/notice")
# =================================================
# ID CARD
# =================================================

@app.route("/id_card/<int:id>")
def id_card(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course,
            photo
        FROM students
        WHERE id=%s
    """, (id,))

    student = mycursor.fetchone()

    if not student:
        return "Student not found"

    return render_template(
        "id_card.html",
        student=student
    )


# =================================================
# BONAFIDE
# =================================================

@app.route("/bonafide/<int:id>")
def bonafide(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course
        FROM students
        WHERE id=%s
    """, (id,))

    student = mycursor.fetchone()

    if not student:
        return "Student not found"

    return render_template(
        "bonafide.html",
        student=student
    )


# =================================================
# REPORT CARD
# =================================================

@app.route("/report_card/<int:id>")
def report_card(id):

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            student_name,
            subject1,
            subject2,
            subject3,
            total,
            percentage,
            grade
        FROM marks
        WHERE student_id=%s
        ORDER BY total DESC
        LIMIT 1
    """, (id,))

    marks = mycursor.fetchone()

    mycursor.execute("""
        SELECT
            id,
            name,
            course
        FROM students
        WHERE id=%s
    """, (id,))

    student = mycursor.fetchone()

    if not student:
        return "Student not found"

    return render_template(
        "report_card.html",
        student=student,
        marks=marks
    )


# =================================================
# EXPORT STUDENTS TO EXCEL
# =================================================

@app.route("/export_students")
def export_students():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course
        FROM students
        ORDER BY id
    """)

    students = mycursor.fetchall()

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Students"


    # Header

    sheet.append([
        "ID",
        "Name",
        "Email",
        "Phone",
        "Course"
    ])


    # Data

    for student in students:

        sheet.append([
            student[0],
            student[1],
            student[2],
            student[3],
            student[4]
        ])


    file_path = "students.xlsx"

    workbook.save(file_path)


    return send_file(
        file_path,
        as_attachment=True,
        download_name="students.xlsx"
    )


# =================================================
# STUDENT REPORT PDF
# =================================================

@app.route("/student_report_pdf")
def student_report_pdf():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course
        FROM students
        ORDER BY id
    """)

    students = mycursor.fetchall()


    file_path = "student_report.pdf"


    pdf = canvas.Canvas(file_path)

    pdf.setTitle(
        "Student Management Report"
    )


    # Title

    pdf.setFont(
        "Helvetica-Bold",
        18
    )

    pdf.drawString(
        180,
        800,
        "Student Management Report"
    )


    # Date

    pdf.setFont(
        "Helvetica",
        10
    )

    pdf.drawString(
        450,
        780,
        str(date.today())
    )


    y = 740


    # Table Header

    pdf.setFont(
        "Helvetica-Bold",
        10
    )

    pdf.drawString(40, y, "ID")
    pdf.drawString(70, y, "Name")
    pdf.drawString(220, y, "Email")
    pdf.drawString(380, y, "Phone")
    pdf.drawString(460, y, "Course")


    y -= 20


    # Students

    pdf.setFont(
        "Helvetica",
        9
    )


    for student in students:

        pdf.drawString(
            40,
            y,
            str(student[0])
        )

        pdf.drawString(
            70,
            y,
            str(student[1])[:20]
        )

        pdf.drawString(
            220,
            y,
            str(student[2])[:25]
        )

        pdf.drawString(
            380,
            y,
            str(student[3])
        )

        pdf.drawString(
            460,
            y,
            str(student[4])[:18]
        )


        y -= 18


        # New page

        if y < 50:

            pdf.showPage()

            y = 800


    pdf.save()


    return send_file(
        file_path,
        as_attachment=True,
        download_name="student_report.pdf"
    )
# =================================================
# UPDATE STUDENT RANK
# =================================================

@app.route("/update_ranks")
def update_ranks():

    if "user" not in session:
        return redirect("/login")

    # Get students according to total marks

    mycursor.execute("""
        SELECT
            student_id,
            total
        FROM marks
        ORDER BY total DESC
    """)

    students = mycursor.fetchall()


    # Assign ranks

    rank = 1

    for student in students:

        mycursor.execute("""
            UPDATE students
            SET rank_no=%s
            WHERE id=%s
        """, (
            rank,
            student[0]
        ))

        rank += 1


    mydb.commit()


    return redirect("/view_students")


# =================================================
# ANALYTICS
# =================================================

@app.route("/analytics")
def analytics():

    if "user" not in session:
        return redirect("/login")


    # --------------------------
    # Total Students
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM students"
    )

    total_students = mycursor.fetchone()[0]


    # --------------------------
    # Total Marks Records
    # --------------------------

    mycursor.execute(
        "SELECT COUNT(*) FROM marks"
    )

    total_marks = mycursor.fetchone()[0]


    # --------------------------
    # Average Percentage
    # --------------------------

    mycursor.execute(
        "SELECT AVG(percentage) FROM marks"
    )

    result = mycursor.fetchone()[0]

    average_percentage = (
        round(float(result), 2)
        if result is not None
        else 0
    )


    # --------------------------
    # Course Statistics
    # --------------------------

    mycursor.execute("""
        SELECT
            course,
            COUNT(*)
        FROM students
        GROUP BY course
    """)

    course_data = mycursor.fetchall()


    labels = [
        row[0]
        for row in course_data
    ]

    values = [
        row[1]
        for row in course_data
    ]


    # --------------------------
    # Grade Statistics
    # --------------------------

    mycursor.execute("""
        SELECT
            grade,
            COUNT(*)
        FROM marks
        GROUP BY grade
    """)

    grade_data = mycursor.fetchall()


    grade_labels = [
        row[0]
        for row in grade_data
    ]

    grade_values = [
        row[1]
        for row in grade_data
    ]


    return render_template(
        "analytics.html",

        total_students=total_students,

        total_marks=total_marks,

        average_percentage=average_percentage,

        labels=labels,

        values=values,

        grade_labels=grade_labels,

        grade_values=grade_values
    )


# =================================================
# SEARCH STUDENT BY ID
# =================================================

@app.route("/student/<int:id>")
def student_details(id):

    if "user" not in session:
        return redirect("/login")


    mycursor.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            course,
            photo,
            rank_no
        FROM students
        WHERE id=%s
    """, (id,))


    student = mycursor.fetchone()


    if not student:
        return "Student not found"


    return render_template(
        "student_details.html",
        student=student
    )
# ==========================
# EXPORT STUDENTS PDF
# ==========================

@app.route("/export_pdf")
def export_pdf():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT id, name, email, phone, course
        FROM students
        ORDER BY id
    """)

    students = mycursor.fetchall()

    file_path = "students_report.pdf"

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    title = Paragraph(
        "Student Management System - Student Report",
        styles["Title"]
    )

    data = [
        ["ID", "Name", "Email", "Phone", "Course"]
    ]

    for student in students:

        data.append([
            student[0],
            student[1],
            student[2],
            student[3],
            student[4]
        ])

    table = Table(data)

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.blue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ])
    )

    doc.build([
        title,
        table
    ])

    return send_file(
        file_path,
        as_attachment=True
    )

# ==========================
# EXPORT STUDENTS EXCEL
# ==========================

@app.route("/export_excel")
def export_excel():

    if "user" not in session:
        return redirect("/login")

    mycursor.execute("""
        SELECT id, name, email, phone, course
        FROM students
        ORDER BY id
    """)

    students = mycursor.fetchall()

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Students"

    # Header

    sheet.append([
        "ID",
        "Name",
        "Email",
        "Phone",
        "Course"
    ])

    # Data

    for student in students:

        sheet.append([
            student[0],
            student[1],
            student[2],
            student[3],
            student[4]
        ])

    # Column Width

    sheet.column_dimensions["A"].width = 10
    sheet.column_dimensions["B"].width = 25
    sheet.column_dimensions["C"].width = 30
    sheet.column_dimensions["D"].width = 18
    sheet.column_dimensions["E"].width = 25

    file_path = "students_report.xlsx"

    workbook.save(file_path)

    return send_file(
        file_path,
        as_attachment=True
    )
# =================================================
# RUN FLASK APPLICATION
# =================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )
if __name__ == "__main__":
 app.run(...)