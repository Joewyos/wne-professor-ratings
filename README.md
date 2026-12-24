# WNE Professor Ratings

Author: Joseph Willy Yose  
Student number: 499890

## Research Goal

Explore how course workload and teaching ratings vary across selected courses and instructors in the University of Warsaw WNE Data Science and Business Analytics winter semester. Participant ratings are summarized by course and instructor.

## Dataset and Data Collection

The course names, codes, hours, ECTS, and course descriptions are based on the official WNE DSBA curriculum. Instructor-course pairings are based on the winter-semester course roster.

The initial database includes 56 ratings under seven respondent codes, S01–S07. The rating scores, dates, and comments were transcribed from the participant CSV supplied for this project: each participant rated eight teaching assignments on quality, clarity, and difficulty. Participant codes are stored for provenance; names are not stored or shown. New application reviews are saved with the signed-in account and a timestamp.

## Dataset Link

Official WNE full-time DSBA curriculum:  
https://www.wne.uw.edu.pl/application/files/9517/7332/0593/S2-DS.pdf

## Project File Structure

```text
Yose_Joseph_Willy_499890_Project/
├── app.py
├── database.py
├── charts.py
├── setup_database.py
├── requirements.txt
└── README.md
```

The optional `photos/` folder contains nine Professor Photos. Keep it beside `setup_database.py`. On startup, the script matches filenames to teacher names and adds missing images to SQLite. Existing portraits take priority. Without a portrait the profile displays initials.

The setup script includes 56 review records as seed values. The application creates `app.db` locally. Keep the database and photo files out of the code-only Moodle archive.

## Recommended Execution Order

1. `setup_database.py` creates the SQLite tables and seeds the course, professor, teaching-assignment, and 56 participant-rating records from the supplied responses. It uses pandas to clean and type the course rows.
2. `database.py` contains connection, account, review, and professor-directory functions.
3. `charts.py` groups review data and builds NumPy calculations and five Matplotlib/Seaborn visualizations.
4. `app.py` builds the Streamlit screens and calls the other modules.

## What Each File Does

- `setup_database.py` creates the database schema automatically and inserts the initial curriculum, professor roster, and participant ratings once.
- `database.py` handles SQLite connections, login and registration, SQL joins, review saving and deletion, and professor listings.
- `charts.py` calculates rating summaries and draws the interactive analysis plots.
- `app.py` provides the Streamlit login, professor, review, and student-ratings pages.
- `requirements.txt` lists the Python packages needed to run the project.
- `README.md` documents the research goal, dataset, setup, and limitations.

## Installation Instructions

Open this folder in VS Code and run:

```bash
python -m pip install -r requirements.txt
```

## Running the Streamlit Application

```bash
python -m streamlit run app.py
```

On first launch, `app.py` calls `setup_database.initialize_database()`. This creates `app.db`, creates the tables if needed, and seeds the curriculum, professor roster, and supplied participant ratings. To check a fresh setup, remove the local `app.db` and start the application again.

## Public Streamlit Application Link

Not deployed yet. After deploying to Streamlit Community Cloud, replace this line with the public application URL: **[deployment link pending]**.

## Data Limitations

The official curriculum is real-world institutional data. The rating table contains seven coded participants and eight teaching assignments (56 individual rating records). The supplied responses include ratings, dates, and comments, but no demographic information. The seven participants are a small convenience sample and may not represent the whole cohort. The lecturer should confirm that the curriculum dataset meets the course’s real-world dataset requirement. A public deployment URL must be added after successful deployment.

## Moodle Submission Reminder

Submit the final ZIP archive through Moodle by the stated deadline. The project instructions say submissions through other channels are not accepted.
