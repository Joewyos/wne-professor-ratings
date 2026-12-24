from pathlib import Path
import sqlite3
import secrets
import hashlib
import pandas as pd

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "app.db"


def connect():
    db = sqlite3.connect(DB_PATH.as_uri() + "?mode=rw", uri=True)
    # Check that linked IDs exist when saving rows.
    db.execute("PRAGMA foreign_keys = ON")
    return db


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()


def register(db, username, password):
    salt = secrets.token_hex(16)
    try:
        with db:
            db.execute("INSERT INTO users(username,password) VALUES (?,?)",
                       (username, salt + ":" + digest(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False


def login(db, username, password):
    row = db.execute("SELECT id,password FROM users WHERE username=?", (username,)).fetchone()
    if row:
        salt, stored = row[1].split(":")
        if secrets.compare_digest(stored, digest(password, salt)):
            return row[0]
    return None


def log(db, username, action):
    with db:
        db.execute("INSERT INTO user_actions(username,action) VALUES (?,?)", (username, action))


def save_review(db, user, teaching, scores, comment):
    with db:
        db.execute("""
            INSERT INTO reviews(user_id,teaching_id,quality,clarity,difficulty,comment)
            VALUES (?,?,?,?,?,?)
            ON CONFLICT(user_id,teaching_id) DO UPDATE SET
            quality=excluded.quality, clarity=excluded.clarity,
            difficulty=excluded.difficulty, comment=excluded.comment, ts=CURRENT_TIMESTAMP
        """, (user, teaching, *scores, comment))


def feedback(db):
    data = pd.read_sql_query("""
        SELECT p.name AS instructor,c.course,r.quality,r.clarity,r.difficulty,r.comment,r.ts,t.id AS assignment
        FROM reviews r JOIN teaching t ON t.id=r.teaching_id
        JOIN teachers p ON p.id=t.teacher_id JOIN courses c ON c.id=t.course_id
        ORDER BY r.id
    """, db)
    # Prepare the review data before calculating averages.
    data["comment"] = data["comment"].fillna("").str.strip()
    for column in ["quality", "clarity", "difficulty"]:
        data[column] = data[column].astype(int)

    return data

class ProfessorDirectory:
    def __init__(self, db):
        self.db = db

    def courses(self):
        rows = self.db.execute("SELECT course FROM courses ORDER BY course")
        return [row[0] for row in rows]

    def add(self, name, course, photo):
        with self.db:
            for row in self.db.execute("SELECT name FROM teachers"):
                if row[0].lower() == name.lower():
                    name = row[0]
                    break
            self.db.execute("INSERT OR IGNORE INTO teachers(name) VALUES (?)", (name,))
            teacher_id = self.db.execute("SELECT id FROM teachers WHERE name=?", (name,)).fetchone()[0]
            course_id = self.db.execute("SELECT id FROM courses WHERE course=?", (course,)).fetchone()[0]

            result = self.db.execute(
                "INSERT OR IGNORE INTO teaching(course_id, teacher_id) VALUES (?, ?)",
                (course_id, teacher_id)
            )
            if result.rowcount == 0:
                raise ValueError("This professor already teaches that course.")
            if photo:
                self.db.execute("INSERT OR IGNORE INTO portraits VALUES (?, ?)", (teacher_id, photo))
            return result.lastrowid

    def listings(self):
        return pd.read_sql_query("""
            SELECT t.id, p.name, c.course, c.code, c.hours, c.first_term_ects, c.tools, f.image, COUNT(r.id) AS review_count
            FROM teaching t
            JOIN teachers p ON p.id = t.teacher_id
            JOIN courses c ON c.id = t.course_id
            LEFT JOIN portraits f ON f.teacher_id = p.id
            LEFT JOIN reviews r ON r.teaching_id = t.id
            GROUP BY t.id
            ORDER BY c.course, p.name
        """, self.db)


def my_review(db, user, assignment):
    return db.execute("""
        SELECT quality, clarity, difficulty, comment FROM reviews
        WHERE user_id = ? AND teaching_id = ?
    """, (user, assignment)).fetchone()


def delete_review(db, user, assignment):
    with db:
        db.execute("DELETE FROM reviews WHERE user_id=? AND teaching_id=?", (user, assignment))
