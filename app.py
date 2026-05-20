from flask import Flask, request, jsonify, session, redirect
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "secure_exam_secret_key"

# ======================
# DATABASE CONNECTION
# ======================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Pramoda@123",
    database="secure_exam_system"
)

cursor = db.cursor(dictionary=True)

# ======================
# HOME
# ======================

from flask import render_template
@app.route("/")
def home():

    return render_template("index.html")
 

# ======================
# STUDENT LOGIN
# ======================

@app.route("/login", methods=["POST"])
def login():

    student_id = request.form["student_id"]
    password = request.form["password"]

    query = """
    SELECT * FROM STUDENT
    WHERE Student_id=%s
    """

    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    if student:

        # Plain password comparison
        # Replace with hashed passwords later

        if student["Password"] == password:

            session["student_id"] = student_id

            return redirect("/dashboard")

    return "Invalid Login"

# ======================
# DASHBOARD
# ======================

@app.route("/dashboard")
def dashboard():

    if "student_id" not in session:
        return redirect("/")

    student_id = session["student_id"]

    cursor.execute("SELECT * FROM EXAM")

    exams = cursor.fetchall()

    html = f"""
    <h2>Welcome Student {student_id}</h2>

    <h3>Available Exams</h3>
    """

    for exam in exams:

        html += f"""
        <p>
        Exam ID: {exam['Exam_id']} |
        Subject: {exam['Subject']} |
        Date: {exam['Exam_date']}
        </p>
        """

    html += f"""
    <hr>

    <h3>Generate Exam Token</h3>

    <form action="/generate_token" method="POST">

        Exam ID:
        <input type="number" name="exam_id">

        <button type="submit">
            Generate Token
        </button>

    </form>

    <hr>

    <h3>Validate Token</h3>

    <form action="/validate_token" method="POST">

        Token:
        <input type="text" name="token">

        <button type="submit">
            Validate
        </button>

    </form>

    <hr>

    <a href="/logout">Logout</a>
    """

    return html

# ======================
# GENERATE TOKEN
# ======================

@app.route("/generate_token", methods=["POST"])
def generate_token():

    if "student_id" not in session:
        return redirect("/")

    student_id = session["student_id"]
    exam_id = request.form["exam_id"]

    try:

        cursor.callproc(
            "GenerateToken",
            [student_id, exam_id]
        )

        token = None

        for result in cursor.stored_results():
            token = result.fetchone()

        db.commit()

        return f"""
        <h2>Token Generated Successfully</h2>

        <h3>Your Token:</h3>

        <h1>{token['token']}</h1>

        <a href="/dashboard">
            Back
        </a>
        """

    except Exception as e:

        return f"Error: {str(e)}"

# ======================
# VALIDATE TOKEN
# ======================

@app.route("/validate_token", methods=["POST"])
def validate_token():

    token = request.form["token"]

    try:

        cursor.callproc(
            "ValidateToken",
            [token]
        )

        status = None

        for result in cursor.stored_results():
            status = result.fetchone()

        db.commit()

        return f"""
        <h2>Token Validation Result</h2>

        <h1>{status['Status']}</h1>

        <a href="/dashboard">
            Back
        </a>
        """

    except Exception as e:

        return f"Error: {str(e)}"

# ======================
# VIEW LOGIN LOGS
# ======================

@app.route("/logs")
def logs():

    cursor.execute("""
    SELECT * FROM LOGIN_LOGS
    ORDER BY Login_time DESC
    """)

    logs = cursor.fetchall()

    html = """
    <h2>Login Logs</h2>
    <table border=1 cellpadding=10>

    <tr>
        <th>Log ID</th>
        <th>Student ID</th>
        <th>Login Time</th>
        <th>Status</th>
    </tr>
    """

    for log in logs:

        html += f"""
        <tr>
            <td>{log['Log_id']}</td>
            <td>{log['Student_id']}</td>
            <td>{log['Login_time']}</td>
            <td>{log['Status']}</td>
        </tr>
        """

    html += "</table>"

    return html

# ======================
# LOGOUT
# ======================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

# ======================
# RUN SERVER
# ======================

if __name__ == "__main__":

    app.run(
        debug=True
    )