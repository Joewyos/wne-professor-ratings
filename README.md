# WNE Professor Ratings

Joseph Willy Yose · Student number 499890  
University of Warsaw · Faculty of Economic Sciences · DSBA · Winter 2026/27

## Public Streamlit Application Link

[Open WNE Professor Ratings](https://wne-dsba-ratings.streamlit.app/)

Select **Create account** to register, then **Log in**. Open **Student ratings** to filter the results by instructor. On **Professors**, select a course and instructor to read feedback or add, edit or delete your own review.

## Research Goal

How do average teaching quality, clarity and perceived difficulty vary across the selected courses and instructors? Each score ranges from 1 to 5. Higher difficulty means a more challenging course.

## Dataset and Data Collection

The [official WNE full-time DSBA curriculum](https://www.wne.uw.edu.pl/application/files/9517/7332/0593/S2-DS.pdf) provides course information, including scheduled hours and ECTS credits. Teaching assignments come from the winter group roster. The curriculum does not contain student ratings.

Data collection method (structured interviews or questionnaire to 7 DSBA Students). The supplied review contains 56 rows across seven respondent and eight course–instructor pairs. Each row includes three scores, a date and a comment. The setup script stores these records as Python values and inserts them into SQLite on first launch. New submissions are linked to an account and timestamp.

## Project Files and Recommended Reading Order

1. `setup_database.py` cleans course records with pandas, creates the SQLite tables and loads the starting records.
2. `database.py` handles authentication, activity logs, professor listings and review changes. SQL joins connect reviews to instructors and courses.
3. `charts.py` groups reviews with pandas and calculates column averages with NumPy. Five plots show teaching quality, clarity, average course difficulty, the distribution of difficulty scores and the running average of quality.
4. `app.py` runs the Streamlit interface, manages session state and connects the forms to the database and charts.
5. `requirements.txt` lists the dependencies.
6. `README.md` describes the project, data sources and setup.

## Installation and Execution

Open a terminal in the folder containing `app.py`. Install the dependencies first, then launch the app.

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

On Windows with the Python launcher, use these commands.

```bash
py -3 -m pip install -r requirements.txt
py -3 -m streamlit run app.py
```

Run only `app.py` through Streamlit. It calls `setup_database.initialize_database()` automatically. The first run creates `app.db` beside the scripts. Later runs reuse it. To try a fresh installation without losing accounts or reviews, extract the project into a new folder.

Professor portraits are loaded from the local photos folder. If the images are unavailable locally, the application
automatically downloads them from the GitHub repository and stores them in SQLite. If a photo cannot be retrieved,
the professor's initials are displayed.

GitHub repository:
https://github.com/Joewyos/wne-professor-ratings

## Data Limitations

The initial 56 reviews represent seven respondent only, so the results cannot be generalized to the entire cohort. The dashboard combines the initial records with later submissions. The running average follows database insertion order and should not be read as a chronological trend. Local SQLite changes on Streamlit Community Cloud may be lost when the app is rebuilt.
