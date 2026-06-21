from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import csv
import os

app = Flask(__name__)
app.secret_key = "placeprep_ai_secret_key"


@app.route("/")
def home():
    return render_template("HomePage.html")


@app.route("/login")
def login():
    return render_template("loginPage.html")


@app.route("/registration")
def registration():
    return render_template("Registration.html")








# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["POST"])
def register():

    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    # Check if email already exists
    cur.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    existing_user = cur.fetchone()

    if existing_user:
        conn.close()
        return "Email already registered!"

    # Insert user
    cur.execute(
        "INSERT INTO users(username,email,password) VALUES(?,?,?)",
        (username, email, password)
    )

    # Get newly created user id
    user_id = cur.lastrowid

    # Create default progress for Python
    cur.execute("""
    INSERT INTO user_progress(user_id,subject,current_level)
    VALUES(?,?,?)
    """,
    (
        user_id,
        "Python",
        "Easy"
    ))

    conn.commit()

    # Create Session
    session["user_id"] = user_id
    session["username"] = username
    session["email"] = email

    conn.close()

    return redirect(url_for("dashboard"))








# ---------------- LOGIN ---------------- #

@app.route("/Log", methods=["POST"])
def Log():

    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cur.fetchone()

    conn.close()

    if user:

        session["user_id"] = user[0]
        session["username"] = user[1]
        session["email"] = user[2]

        return redirect(url_for("dashboard"))

    return "Invalid Email or Password"







# ---------------- DASHBOARD ---------------- #

@app.route("/Dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    user_id = session["user_id"]

    # Total quizzes taken
    cur.execute("""
    SELECT COUNT(*)
    FROM quiz_attempts
    WHERE user_id=?
    """, (user_id,))

    completed_quizzes = cur.fetchone()[0]

    # Overall progress
    cur.execute("""
    SELECT SUM(score), SUM(total_questions)
    FROM quiz_attempts
    WHERE user_id=?
    """, (user_id,))

    result = cur.fetchone()

    obtained = result[0] or 0
    total = result[1] or 0

    overall_progress = 0

    if total > 0:
        overall_progress = round((obtained / total) * 100)

    # Subject wise progress
    progress = {}

    for subject in ["Python", "DBMS", "Aptitude"]:

        cur.execute("""
        SELECT SUM(score), SUM(total_questions)
        FROM quiz_attempts
        WHERE user_id=? AND subject=?
        """, (user_id, subject))

        result = cur.fetchone()

        obtained = result[0] or 0
        total = result[1] or 0

        if total == 0:
            progress[subject] = 0
        else:
            progress[subject] = round(
                (obtained / total) * 100
            )

    conn.close()

    return render_template(
        "Dashboard.html",
        username=session["username"],
        email=session["email"],
        completed_quizzes=completed_quizzes,
        overall_progress=overall_progress,
        python_score=progress["Python"],
        dbms_score=progress["DBMS"],
        aptitude_score=progress["Aptitude"]
    )








# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))









#--------------add_question------------------

@app.route("/add_question", methods=["POST"])
def add_question():

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
INSERT INTO questions
(subject,difficulty,question,option1,
 option2,option3,option4,correct_answer)
VALUES(?,?,?,?,?,?,?,?)
""",
(
    request.form["subject"],
    request.form["difficulty"],
    request.form["question"],
    request.form["option1"],
    request.form["option2"],
    request.form["option3"],
    request.form["option4"],
    request.form["correct_answer"]
))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))


@app.route("/add_question_page")
def add_question_page():

    if "admin" not in session:
        return redirect(url_for("admin"))

    return render_template("add_question.html")






#-------------admin_login-------------------

@app.route("/admin")
def admin():
    return render_template("admin_login.html")


@app.route("/admin_login", methods=["POST"])
def admin_login():

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM admin
    WHERE username=? AND password=?
    """,
    (username,password))

    admin = cur.fetchone()

    conn.close()

    if admin:

        session["admin"] = admin[1]

        return redirect(url_for("admin_dashboard"))

    return "Invalid Admin Login"









#--------------admin_dashboard------------------

@app.route("/admin_dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect(url_for("admin"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM questions")
    total_questions = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM quiz_attempts")
    total_attempts = cur.fetchone()[0]

    conn.close()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_questions=total_questions,
        total_attempts=total_attempts
    )



#-------------upload_csv_page-------------------


@app.route("/upload_csv_page")
def upload_csv_page():

    if "admin" not in session:
        return redirect(url_for("admin"))

    return render_template("upload_csv.html")


#-------------view_questions-------------------


@app.route("/view_questions")
def view_questions():

    if "admin" not in session:
        return redirect(url_for("admin"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()

    conn.close()

    return render_template(
        "view_questions.html",
        questions=questions
    )

#----------delete_question--------------

@app.route("/delete_question/<int:question_id>")
def delete_question(question_id):

    if "admin" not in session:
        return redirect(url_for("admin"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM questions WHERE id=?",
        (question_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("view_questions"))




#-------------submit_quiz-------------------
@app.route("/submit_python_quiz", methods=["POST"])
def submit_python_quiz():

    if "user_id" not in session:
        return redirect(url_for("login"))

    score = 0
    total_questions = 0

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    # Get user's current level
    cur.execute("""
    SELECT current_level
    FROM user_progress
    WHERE user_id=? AND subject='Python'
    """,
    (
        session["user_id"],
    ))

    result = cur.fetchone()

    if result:
        level = result[0]
    else:
        level = "Easy"

    # Get only questions shown to user
    cur.execute("""
    SELECT *
    FROM questions
    WHERE subject=? AND difficulty=?
    LIMIT 10
    """,
    (
        "Python",
        level
    ))

    questions = cur.fetchall()

    # Check answers
    for q in questions:

        total_questions += 1

        selected = request.form.get(f"q{q[0]}")

        if selected == q[8]:
            score += 1

    # Save attempt
    cur.execute("""
    INSERT INTO quiz_attempts
    (user_id,subject,score,total_questions)
    VALUES(?,?,?,?)
    """,
    (
        session["user_id"],
        "Python",
        score,
        total_questions
    ))

    wrong = total_questions - score

    if total_questions > 0:
        percentage = round((score / total_questions) * 100)
    else:
        percentage = 0

    # Upgrade level
    if percentage >= 70:

        if level == "Easy":
            new_level = "Medium"

        elif level == "Medium":
            new_level = "Hard"

        else:
            new_level = "Hard"

        cur.execute("""
        UPDATE user_progress
        SET current_level=?
        WHERE user_id=? AND subject='Python'
        """,
        (
            new_level,
            session["user_id"]
        ))

    conn.commit()
    conn.close()

    return render_template(
        "quiz_result.html",
        score=score,
        wrong=wrong,
        total=total_questions,
        percentage=percentage
    )
#---------------python_quiz-----------------

@app.route("/quiz/<subject>")
def quiz(subject):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT current_level
    FROM user_progress
    WHERE user_id=? AND subject=?
    """,
    (
        session["user_id"],
        subject
    ))

    result = cur.fetchone()

    if result:
        level = result[0]
    else:

        level = "Easy"

        cur.execute("""
        INSERT INTO user_progress
        (user_id,subject,current_level)
        VALUES(?,?,?)
        """,
        (
            session["user_id"],
            subject,
            "Easy"
        ))

        conn.commit()

    cur.execute("""
    SELECT *
    FROM questions
    WHERE subject=? AND difficulty=?
    ORDER BY RANDOM()
    LIMIT 10
    """,
    (
        subject,
        level
    ))

    questions = cur.fetchall()

    conn.close()

    return render_template(
        "quiz.html",
        questions=questions,
        subject=subject,
        level=level
    )
#----------------upload_csv-------------


@app.route("/upload_csv", methods=["POST"])
def upload_csv():

    if "admin" not in session:
        return redirect(url_for("admin"))

    file = request.files["csv_file"]

    if file.filename == "":
        return "No file selected"

    filepath = os.path.join("uploads", file.filename)

    os.makedirs("uploads", exist_ok=True)

    file.save(filepath)

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    with open(filepath, "r", encoding="utf-8") as csvfile:

        reader = csv.DictReader(csvfile)

        for row in reader:

            cur.execute("""
            INSERT INTO questions
            (subject,difficulty,question,option1,option2,
             option3,option4,correct_answer)
            VALUES(?,?,?,?,?,?,?,?)
            """,
            (
(
    row["subject"],
    row["difficulty"],
    row["question"],
    row["option1"],
    row["option2"],
    row["option3"],
    row["option4"],
    row["correct_answer"]
)
            ))

    conn.commit()
    conn.close()

    return redirect(url_for("view_questions"))


#---------------view_users-------------


@app.route("/view_users")
def view_users():

    if "admin" not in session:
        return redirect(url_for("adminF"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT id, username, email
    FROM users
    """)

    users = cur.fetchall()

    conn.close()

    return render_template(
        "view_users.html",
        users=users
    )


#---------------view_scores----------------

@app.route("/view_scores")
def view_scores():

    if "admin" not in session:
        return redirect(url_for("admin"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT DISTINCT users.id, users.username
    FROM users
    JOIN quiz_attempts
    ON users.id = quiz_attempts.user_id
    """)

    users = cur.fetchall()

    conn.close()

    return render_template(
        "view_scores.html",
        users=users
    )


#-----------------user_scores---------------------

@app.route("/user_scores/<int:user_id>")
def user_scores(user_id):

    if "admin" not in session:
        return redirect(url_for("adminS"))

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT username
    FROM users
    WHERE id=?
    """, (user_id,))

    username = cur.fetchone()[0]

    cur.execute("""
    SELECT subject, score, total_questions
    FROM quiz_attempts
    WHERE user_id=?
    """, (user_id,))

    scores = cur.fetchall()

    conn.close()

    return render_template(
        "user_scores.html",
        username=username,
        scores=scores
    )





@app.route("/submit_quiz/<subject>", methods=["POST"])
def submit_quiz(subject):

    conn = sqlite3.connect("DataBase.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT current_level
    FROM user_progress
    WHERE user_id=? AND subject=?
    """,
    (
        session["user_id"],
        subject
    ))

    level = cur.fetchone()[0]

    cur.execute("""
    SELECT *
    FROM questions
    WHERE subject=? AND difficulty=?
    """,
    (
        subject,
        level
    ))

    questions = cur.fetchall()

    score = 0
    total_questions = len(questions)

    for q in questions:

        selected = request.form.get(f"q{q[0]}")

        if selected == q[8]:
            score += 1

    percentage = round(
        (score / total_questions) * 100
    )

    cur.execute("""
    INSERT INTO quiz_attempts
    (user_id,subject,score,total_questions)
    VALUES(?,?,?,?)
    """,
    (
        session["user_id"],
        subject,
        score,
        total_questions
    ))

    if percentage >= 70:

        if level == "Easy":
            new_level = "Medium"

        elif level == "Medium":
            new_level = "Hard"

        else:
            new_level = "Hard"

        cur.execute("""
        UPDATE user_progress
        SET current_level=?
        WHERE user_id=? AND subject=?
        """,
        (
            new_level,
            session["user_id"],
            subject
        ))

    conn.commit()
    conn.close()

    return render_template(
        "quiz_result.html",
        score=score,
        wrong=total_questions-score,
        total=total_questions,
        percentage=percentage
    )


if __name__ == "__main__":
    app.run(debug=True)