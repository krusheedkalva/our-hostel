
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# DATABASE CONNECTION
def get_connection():
    return sqlite3.connect("hostel.db")


# CREATE DATABASE TABLES
def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    # STUDENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hostel_id TEXT,
            student_name TEXT,
            room_number INTEGER,
            room_type TEXT,
            gender TEXT,
            facilities TEXT,
            joining_date TEXT,
            leaving_date TEXT,
            hostel_fee REAL,
            address TEXT
        )
    """)

    # ROOMS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_number INTEGER PRIMARY KEY,
            room_type TEXT,
            capacity INTEGER
        )
    """)

    # FEES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            student_name TEXT,
            amount REAL,
            payment_date TEXT,
            payment_status TEXT
        )
    """)

    conn.commit()
    conn.close()


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# STUDENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        hostel_id = request.form.get("hostel_id")
        student_name = request.form.get("student_name")
        room_number = request.form.get("room_number")
        room_type = request.form.get("room_type")
        gender = request.form.get("gender")
        facilities = ", ".join(request.form.getlist("facilities"))
        joining_date = request.form.get("joining_date")
        leaving_date = request.form.get("leaving_date")
        hostel_fee = request.form.get("hostel_fee")
        address = request.form.get("address")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students
            (hostel_id, student_name, room_number, room_type,
            gender, facilities, joining_date, leaving_date,
            hostel_fee, address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            hostel_id, student_name, room_number, room_type,
            gender, facilities, joining_date, leaving_date,
            hostel_fee, address
        ))

        conn.commit()
        conn.close()

        return """
        <h2>Student Registered Successfully!</h2>
        <a href="/register">Register Another Student</a>
        <br><a href="/">Back to Home</a>
        """

    return render_template("register.html")


# STUDENT DETAILS
@app.route("/students")
def students():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    student_records = cursor.fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=student_records
    )


# ROOM MANAGEMENT
@app.route("/rooms", methods=["GET", "POST"])
def rooms():

    conn = get_connection()
    cursor = conn.cursor()

    message = ""

    if request.method == "POST":

        room_number = request.form.get("room_number")
        room_type = request.form.get("room_type")
        capacity = request.form.get("capacity")

        try:
            cursor.execute("""
                INSERT INTO rooms
                (room_number, room_type, capacity)
                VALUES (?, ?, ?)
            """, (room_number, room_type, capacity))

            conn.commit()
            message = "Room Added Successfully!"

        except sqlite3.IntegrityError:
            message = "This Room Number Already Exists!"

    cursor.execute("""
        SELECT
            rooms.room_number,
            rooms.room_type,
            rooms.capacity,
            COUNT(students.id)
        FROM rooms
        LEFT JOIN students
        ON rooms.room_number = students.room_number
        GROUP BY rooms.room_number
    """)

    room_records = cursor.fetchall()

    conn.close()

    return render_template(
        "rooms.html",
        rooms=room_records,
        message=message
    )


# ROOM DETAILS
@app.route("/room_details")
def room_details():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT room_number, room_type, capacity
        FROM rooms
        ORDER BY room_number
    """)

    room_records = cursor.fetchall()

    conn.close()

    return render_template(
        "room_details.html",
        rooms=room_records
    )


# HOSTEL FEE MANAGEMENT
@app.route("/fees", methods=["GET", "POST"])
def fees():

    conn = get_connection()
    cursor = conn.cursor()

    message = ""

    if request.method == "POST":

        student_id = request.form.get("student_id")
        amount = request.form.get("amount")
        payment_date = request.form.get("payment_date")
        payment_status = request.form.get("payment_status")

        cursor.execute(
            "SELECT student_name FROM students WHERE id = ?",
            (student_id,)
        )

        student = cursor.fetchone()

        if student and amount:
            cursor.execute("""
                INSERT INTO fees
                (student_id, student_name, amount,
                payment_date, payment_status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                student_id,
                student[0],
                amount,
                payment_date,
                payment_status
            ))

            conn.commit()
            message = "Fee Details Saved Successfully!"
        else:
            message = "Please select a valid student and enter the amount."

    cursor.execute("SELECT id, student_name FROM students")
    student_records = cursor.fetchall()

    conn.close()

    return render_template(
        "fees.html",
        students=student_records,
        message=message
    )


# FEE DETAILS
@app.route("/fee_details")
def fee_details():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fees ORDER BY id DESC")
    fee_records = cursor.fetchall()

    conn.close()

    return render_template(
        "fee_details.html",
        fees=fee_records
    )


# TEST PAGE
@app.route("/test")
def test():
    return "HOSTEL PROJECT IS WORKING!"


# RUN APPLICATION
if __name__ == "__main__":
    create_database()
    app.run(debug=True)
