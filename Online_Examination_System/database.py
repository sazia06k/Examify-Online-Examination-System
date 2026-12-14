
import sqlite3
import hashlib
from pathlib import Path


# ---------------- DATABASE LOCATION ----------------

BASE_DIR = Path(__file__).resolve().parent

DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "examination.db"


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ---------------- INITIALIZE DATABASE ----------------

def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Students
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Admins
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    # Subjects
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            duration_minutes INTEGER NOT NULL DEFAULT 30,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CHECK (duration_minutes > 0)
        )
    """)

    # Questions - preserve the old columns and their order
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            marks INTEGER DEFAULT 1
        )
    """)

    # Results
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            total_marks INTEGER NOT NULL,
            percentage REAL NOT NULL,
            exam_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    # Retain old exam settings table for compatibility
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exam_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            duration_minutes INTEGER NOT NULL
                CHECK (duration_minutes > 0)
        )
    """)

    # ---------------- MIGRATE OLD DATABASE ----------------

    # Add subject_id to existing questions if necessary
    cursor.execute("PRAGMA table_info(questions)")
    question_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    if "subject_id" not in question_columns:
        cursor.execute("""
            ALTER TABLE questions
            ADD COLUMN subject_id INTEGER
        """)

    # Add subject to existing results if necessary
    cursor.execute("PRAGMA table_info(results)")
    result_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    if "subject" not in result_columns:
        cursor.execute("""
            ALTER TABLE results
            ADD COLUMN subject TEXT NOT NULL DEFAULT 'General'
        """)

    # Move old question subjects into the subjects table
    cursor.execute("""
        SELECT DISTINCT TRIM(subject) AS subject_name
        FROM questions
        WHERE subject IS NOT NULL
          AND TRIM(subject) != ''
    """)

    old_subjects = cursor.fetchall()

    # Use the old global duration for migrated subjects if available
    cursor.execute("""
        SELECT duration_minutes
        FROM exam_settings
        WHERE id = 1
    """)

    old_setting = cursor.fetchone()
    old_duration = (
        old_setting["duration_minutes"]
        if old_setting else 30
    )

    for item in old_subjects:

        subject_name = item["subject_name"]

        cursor.execute("""
            INSERT OR IGNORE INTO subjects
            (name, duration_minutes)
            VALUES (?, ?)
        """, (subject_name, old_duration))

    # Connect old questions to their new subject records
    cursor.execute("""
        UPDATE questions
        SET subject_id = (
            SELECT subjects.id
            FROM subjects
            WHERE LOWER(TRIM(subjects.name)) =
                  LOWER(TRIM(questions.subject))
        )
        WHERE subject_id IS NULL
    """)

    connection.commit()
    connection.close()

    print("Examify database initialized successfully!")


# ---------------- SUBJECT MANAGEMENT ----------------

def add_subject(name):

    name = name.strip()

    if not name:
        return False

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO subjects (name)
            VALUES (?)
        """, (name,))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_subjects():

    connection = get_connection()

    subjects = connection.execute("""
        SELECT *
        FROM subjects
        ORDER BY name COLLATE NOCASE
    """).fetchall()

    connection.close()

    return subjects


def get_subject_by_name(name):

    connection = get_connection()

    subject = connection.execute("""
        SELECT *
        FROM subjects
        WHERE LOWER(name) = LOWER(?)
    """, (name.strip(),)).fetchone()

    connection.close()

    return subject


def delete_subject(subject_id):

    connection = get_connection()

    try:
        # Do not delete subjects that already have questions
        count = connection.execute("""
            SELECT COUNT(*)
            FROM questions
            WHERE subject_id = ?
        """, (subject_id,)).fetchone()[0]

        if count > 0:
            return False

        connection.execute("""
            DELETE FROM subjects
            WHERE id = ?
        """, (subject_id,))

        connection.commit()
        return True

    finally:
        connection.close()


# ---------------- SUBJECT EXAM DURATION ----------------

def save_subject_duration(subject_id, duration_minutes):

    try:
        duration_minutes = int(duration_minutes)

        if duration_minutes <= 0:
            return False

    except (ValueError, TypeError):
        return False

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE subjects
        SET duration_minutes = ?
        WHERE id = ?
    """, (duration_minutes, subject_id))

    connection.commit()
    success = cursor.rowcount > 0
    connection.close()

    return success


def get_exam_duration(subject=None):

    connection = get_connection()

    if subject is not None:

        result = connection.execute("""
            SELECT duration_minutes
            FROM subjects
            WHERE LOWER(name) = LOWER(?)
        """, (subject,)).fetchone()

    else:
        # Compatibility with the previous global timer
        result = connection.execute("""
            SELECT duration_minutes
            FROM exam_settings
            WHERE id = 1
        """).fetchone()

    connection.close()

    return result["duration_minutes"] if result else None


# Old global duration functions retained for compatibility

def save_exam_duration(duration_minutes):

    try:
        duration_minutes = int(duration_minutes)

        if duration_minutes <= 0:
            return False

    except (ValueError, TypeError):
        return False

    connection = get_connection()

    connection.execute("""
        INSERT INTO exam_settings (id, duration_minutes)
        VALUES (1, ?)
        ON CONFLICT(id)
        DO UPDATE SET duration_minutes = excluded.duration_minutes
    """, (duration_minutes,))

    connection.commit()
    connection.close()

    return True


# ---------------- QUESTION MANAGEMENT ----------------

def add_question(subject, question, a, b, c, d, answer, marks=1):

    subject_record = get_subject_by_name(subject)

    if subject_record is None:
        raise ValueError("Please create the subject before adding questions.")

    answer = answer.upper().strip()
    marks = int(marks)

    if answer not in ("A", "B", "C", "D"):
        raise ValueError("Correct answer must be A, B, C or D.")

    if marks <= 0:
        raise ValueError("Marks must be greater than zero.")

    connection = get_connection()

    connection.execute("""
        INSERT INTO questions (
            subject,
            question,
            option_a,
            option_b,
            option_c,
            option_d,
            correct_answer,
            marks,
            subject_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        subject_record["name"],
        question,
        a,
        b,
        c,
        d,
        answer,
        marks,
        subject_record["id"]
    ))

    connection.commit()
    connection.close()


def get_questions(subject=None):

    connection = get_connection()


    if subject:

        questions = connection.execute("""
            SELECT *
            FROM questions
            WHERE subject_id = ?
               OR (
                   subject_id IS NULL
                   AND LOWER(subject) = LOWER(?)
               )
            ORDER BY id
        """, (
            subject["id"] if isinstance(subject, sqlite3.Row) else
            get_subject_by_name(subject)["id"],
            subject["name"] if isinstance(subject, sqlite3.Row) else subject
        )).fetchall()

    else:

        questions = connection.execute("""
            SELECT *
            FROM questions
            ORDER BY subject, id
        """).fetchall()

    return questions
# DELETE QUESTION FUNCTION
def delete_question(question_id):
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM questions WHERE id = ?",
            (question_id,)
        )

        connection.commit()
        deleted = cursor.rowcount > 0

        connection.close()
        return deleted

    except Exception as error:
        print("Error deleting question:", error)
        return False



# ---------------- ADMIN LOGIN ----------------

def admin_exists():

    connection = get_connection()

    result = connection.execute("""
        SELECT COUNT(*) AS total
        FROM admins
    """).fetchone()

    connection.close()

    return result["total"] > 0


def create_admin(username, password):

    username = username.strip()

    if not username or not password:
        return False

    password_hash = hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO admins (username, password_hash)
            VALUES (?, ?)
        """, (username, password_hash))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def verify_admin(username, password):

    password_hash = hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()

    connection = get_connection()

    admin = connection.execute("""
        SELECT *
        FROM admins
        WHERE username = ?
          AND password_hash = ?
    """, (username.strip(), password_hash)).fetchone()

    connection.close()

    return admin


# ---------------- STUDENT REGISTRATION ----------------

def register_student(full_name, email, phone, password_hash):

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO students
            (full_name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
        """, (full_name, email, phone, password_hash))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_student_by_email(email):

    connection = get_connection()

    student = connection.execute("""
        SELECT *
        FROM students
        WHERE email = ?
    """, (email,)).fetchone()

    connection.close()

    return student


# ---------------- SAVE EXAMINATION RESULT ----------------

def save_result(student_id, score, total_marks, subject="General"):

    percentage = (
        (score / total_marks) * 100
        if total_marks > 0 else 0
    )

    connection = get_connection()

    connection.execute("""
        INSERT INTO results
        (student_id, score, total_marks, percentage, subject)
        VALUES (?, ?, ?, ?, ?)
    """, (
        student_id,
        score,
        total_marks,
        percentage,
        subject
    ))

    connection.commit()
    connection.close()


# ---------------- STUDENT EXAMINATION HISTORY ----------------

def get_student_results(student_id):

    connection = get_connection()

    results = connection.execute("""
        SELECT *
        FROM results
        WHERE student_id = ?
        ORDER BY exam_date DESC
    """, (student_id,)).fetchall()

    connection.close()

    return results


# ---------------- RUN DATABASE INITIALIZATION ----------------

if __name__ == "__main__":
    initialize_database()