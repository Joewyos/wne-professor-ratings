"""Create and seed app.db the first time the Streamlit app starts."""
from pathlib import Path
import sqlite3
from urllib.request import urlopen
from urllib.parse import quote

import pandas as pd

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS user_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    action TEXT NOT NULL,
    ts TEXT DEFAULT CURRENT_TIMESTAMP,
    details TEXT
);
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    course TEXT NOT NULL,
    area TEXT,
    method TEXT,
    hours INTEGER CHECK(hours > 0),
    first_term_ects INTEGER,
    code TEXT,
    tools TEXT
);
CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS teaching (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES courses(id),
    teacher_id INTEGER NOT NULL REFERENCES teachers(id),
    UNIQUE(course_id, teacher_id)
);
CREATE TABLE IF NOT EXISTS portraits (
    teacher_id INTEGER PRIMARY KEY REFERENCES teachers(id),
    image BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    teaching_id INTEGER NOT NULL REFERENCES teaching(id),
    quality INTEGER NOT NULL CHECK(quality BETWEEN 1 AND 5),
    clarity INTEGER NOT NULL CHECK(clarity BETWEEN 1 AND 5),
    difficulty INTEGER NOT NULL CHECK(difficulty BETWEEN 1 AND 5),
    comment TEXT CHECK(length(comment) <= 500),
    ts TEXT DEFAULT CURRENT_TIMESTAMP,
    respondent_code TEXT,
    CHECK(
    (user_id IS NOT NULL AND respondent_code IS NULL)
    OR
    (user_id IS NULL AND respondent_code IS NOT NULL)
),
    UNIQUE(user_id, teaching_id),
    UNIQUE(respondent_code, teaching_id)
);
"""

COURSES = [
    (2, "Applied Microeconomics", "Core", "Exam", 45, 5, "2400-DS1AMI", "Theory and problem sets"),
    (3, "Applied Macroeconomics", "Core", "Exam", 45, 5, "2400-DS1AMA", "Theory and problem sets"),
    (6, "R foundations", "Field", "Exam", 30, 3, "2400-DS1R", "R, RStudio, R Markdown and tidyverse"),
    (7, "Python and SQL", "Field", "Test/Project", 30, 4, "2400-DS1SQL", "Python, pandas, NumPy, Seaborn, Matplotlib, SQL, Streamlit and Django"),
    (9, "Statistics and Exploratory Data Analysis", "Field", "Exam/Project", 30, 5, "2400-DS1ST", "R or Python, depending on the lab group"),
    (10, "Introduction to Data Science", "Field", "Exam", 15, 3, "2400-DS1DS", "Overview of Python, R, SQL, Git, BI, cloud and generative AI"),
    (11, "Unsupervised Learning", "Field", "Project", 30, 3, "2400-DS1UL", "R for clustering, PCA, MDS and association rules"),
    (23, "Communication and Autopresentation", "Soft skills", "Credit", 30, 2, "2400-DS1CA", ""),
]

TEACHERS = [
    (1, "Tomasz Kopczewski"),
    (2, "Jan Hagemejer"),
    (3, "Mehmet Burak Turgut"),
    (4, "Monika Kot"),
    (5, "Ewa Weychert"),
    (6, "Marcin Chlebus"),
    (7, "Maciej Świtała"),
    (8, "Jacek Lewkowicz"),
    (9, "Jarosław Górski"),
]

# (teaching ID, course ID, teacher ID), based on the winter course roster.
ASSIGNMENTS = [
    (1, 2, 1), (2, 3, 2), (3, 3, 3), (4, 6, 4),
    (5, 7, 5), (6, 9, 6), (7, 10, 7), (8, 11, 8),
]

PARTICIPANT_REVIEWS = [
    ('S01', 5, 5, 4, 3, '2026-12-21', 'Really enjoyed the classes, especially the practical exercises 😊'),
    ('S02', 5, 4, 5, 4, '2026-12-21', 'Everything was explained quite clearly.'),
    ('S03', 5, 4, 4, 3, '2026-12-21', 'Great lectures and very useful examples!'),
    ('S04', 5, 5, 5, 2, '2026-12-21', 'One of my favorite courses this semester.'),
    ('S05', 5, 3, 3, 4, '2026-12-22', 'Learned a lot despite having no previous experience.'),
    ('S06', 5, 4, 4, 5, '2026-12-22', 'Very patient when answering questions 👍'),
    ('S07', 5, 5, 4, 3, '2026-12-22', 'The exercises helped me understand the theory better.'),
    ('S01', 7, 4, 4, 3, '2026-12-21', 'Good atmosphere during classes.'),
    ('S02', 7, 5, 4, 3, '2026-12-21', 'Challenging but definitely worth it.'),
    ('S03', 7, 4, 3, 4, '2026-12-21', 'The practical sessions were really helpful!'),
    ('S04', 7, 4, 5, 3, '2026-12-21', 'Pretty straightforward explanations.'),
    ('S05', 7, 3, 4, 4, '2026-12-22', 'Good balance between theory and practice.'),
    ('S06', 7, 5, 5, 2, '2026-12-22', 'Actually enjoyed doing the assignments 😂'),
    ('S07', 7, 4, 4, 3, '2026-12-22', 'Well organized and easy to follow.'),
    ('S01', 6, 4, 3, 4, '2026-12-21', 'Would recommend this course.'),
    ('S02', 6, 3, 4, 5, '2026-12-21', 'Overall pretty good, but some topics were difficult.'),
    ('S03', 6, 4, 4, 4, '2026-12-21', 'Took me a while to understand everything.'),
    ('S04', 6, 5, 4, 3, '2026-12-21', 'Some classes were easier to follow than others.'),
    ('S05', 6, 3, 3, 5, '2026-12-22', 'Decent course, just requires extra practice.'),
    ('S06', 6, 4, 3, 4, '2026-12-22', 'Quite a lot of information to absorb.'),
    ('S07', 6, 4, 5, 3, '2026-12-22', 'Interesting subject but not always easy.'),
    ('S01', 8, 4, 4, 5, '2026-12-21', 'The examples were helpful, especially before the test.'),
    ('S02', 8, 5, 4, 4, '2026-12-21', 'Not bad overall.'),
    ('S03', 8, 3, 3, 5, '2026-12-21', 'A bit challenging at first 😅'),
    ('S04', 8, 4, 5, 4, '2026-12-21', 'Good material, although the pace was sometimes fast.'),
    ('S05', 8, 4, 3, 5, '2026-12-22', 'Would appreciate more practical examples.'),
    ('S06', 8, 5, 4, 4, '2026-12-22', 'More step-by-step explanations would help.'),
    ('S07', 8, 4, 4, 3, '2026-12-22', 'Sometimes difficult to keep up with the material.'),
    ('S01', 1, 3, 3, 5, '2026-12-21', 'Could use more exercises before the exam.'),
    ('S02', 1, 4, 3, 4, '2026-12-21', 'Some topics needed more explanation.'),
    ('S03', 1, 3, 4, 4, '2026-12-21', 'Wish we had more time to practice during class.'),
    ('S04', 1, 5, 4, 3, '2026-12-21', 'The theory was interesting but quite demanding.'),
    ('S05', 1, 3, 3, 5, '2026-12-22', 'Had to review the material again at home.'),
    ('S06', 1, 4, 4, 4, '2026-12-22', 'More beginner-friendly examples would be nice.'),
    ('S07', 1, 4, 3, 4, '2026-12-22', 'Quite challenging for someone new to the subject 😭'),
    ('S01', 3, 4, 4, 4, '2026-12-21', 'Great course!'),
    ('S02', 3, 5, 5, 3, '2026-12-21', 'Pretty good 👍'),
    ('S03', 3, 4, 4, 4, '2026-12-21', 'Clear and useful.'),
    ('S04', 3, 4, 3, 3, '2026-12-21', 'Hard but interesting.'),
    ('S05', 3, 3, 4, 5, '2026-12-22', 'Enjoyed it :)'),
    ('S06', 3, 5, 4, 3, '2026-12-22', 'A bit overwhelming sometimes.'),
    ('S07', 3, 4, 5, 4, '2026-12-22', 'Good experience overall.'),
    ('S01', 2, 3, 3, 4, '2026-12-21', 'Lots to learn 😅'),
    ('S02', 2, 4, 4, 5, '2026-12-21', 'Very helpful!'),
    ('S03', 2, 4, 3, 4, '2026-12-21', 'Not my easiest subject.'),
    ('S04', 2, 5, 4, 3, '2026-12-21', 'Interesting classes.'),
    ('S05', 2, 3, 2, 5, '2026-12-22', 'More practice please 🙏'),
    ('S06', 2, 4, 4, 4, '2026-12-22', 'Satisfied overall.'),
    ('S07', 2, 3, 3, 5, '2026-12-22', 'Learned quite a lot.'),
    ('S01', 4, 5, 5, 2, '2026-12-21', 'No major complaints.'),
    ('S02', 4, 4, 4, 3, '2026-12-21', 'Good explanations.'),
    ('S03', 4, 5, 5, 3, '2026-12-21', 'Definitely challenging.'),
    ('S04', 4, 5, 4, 2, '2026-12-21', 'Useful for future projects.'),
    ('S05', 4, 4, 4, 4, '2026-12-22', 'Nice balance overall.'),
    ('S06', 4, 5, 5, 3, '2026-12-22', 'Easier than I expected 😄'),
    ('S07', 4, 4, 5, 2, '2026-12-22', 'Would take it again.'),
]


def participant_reviews():
    """Return the supplied participant responses for database seeding."""
    return [
        (None, assignment_id, quality, clarity, difficulty, comment, date, 0, respondent_code)
        for respondent_code, assignment_id, quality, clarity, difficulty, date, comment in PARTICIPANT_REVIEWS
    ]

def clean_courses():
    """Use pandas to clean and type the course records before insertion."""
    columns = ["id", "course", "area", "method", "hours", "first_term_ects", "code", "tools"]
    courses = pd.DataFrame(COURSES, columns=columns)
    courses["course"] = courses["course"].str.strip()
    courses["hours"] = pd.to_numeric(courses["hours"], errors="coerce")
    courses["first_term_ects"] = pd.to_numeric(courses["first_term_ects"], errors="coerce")
    courses = courses.dropna(subset=["id", "course", "hours"])
    courses = courses.drop_duplicates(subset=["id"])
    courses["id"] = courses["id"].astype(int)
    courses["hours"] = courses["hours"].astype(int)
    courses["first_term_ects"] = courses["first_term_ects"].fillna(0).astype(int)
    return courses


def load_portraits(db):
    folder = ROOT / "photos"

    base_url = "https://raw.githubusercontent.com/Joewyos/wne-professor-ratings/main/photos/"

    for teacher_id, name in TEACHERS:

        existing = db.execute(
            "SELECT teacher_id FROM portraits WHERE teacher_id = ?",
            (teacher_id,)
        ).fetchone()

        if existing:
            continue

        filename = name + ".webp"
        path = folder / filename

        try:
            if path.is_file():
                image = path.read_bytes()
            else:
                url = base_url + quote(filename)

                with urlopen(url, timeout=5) as response:
                    image = response.read()

            with db:
                db.execute("""
                    INSERT OR IGNORE INTO portraits(teacher_id, image)
                    VALUES (?, ?)
                """, (teacher_id, image))

        except OSError:
            continue


def initialize_database():
    """Create schema and seed the app once, if its course table is empty."""
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    try:
        db.executescript(SCHEMA)
        has_courses = db.execute("SELECT EXISTS(SELECT 1 FROM courses)").fetchone()[0]
        if has_courses:
            load_portraits(db)
            return

        clean = clean_courses()
        with db:
            db.executemany(
                "INSERT INTO courses VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                clean.itertuples(index=False, name=None),
            )
            db.executemany("INSERT INTO teachers(id, name) VALUES (?, ?)", TEACHERS)
            db.executemany(
                "INSERT INTO teaching(id, course_id, teacher_id) VALUES (?, ?, ?)",
                ASSIGNMENTS,
            )
            db.executemany(
                "INSERT INTO reviews(user_id, teaching_id, quality, clarity, difficulty, comment, ts, sample, respondent_code) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                participant_reviews(),
            )
        load_portraits(db)
    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database is ready: {DB_PATH}")
