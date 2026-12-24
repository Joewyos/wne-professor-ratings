from contextlib import closing
from PIL import Image
import streamlit as st
import database as sql
import charts
import setup_database

st.set_page_config(page_title="WNE reviews", layout="wide")
state = st.session_state


def sign_in(db):
    st.title("Rate my professor")
    login, register = st.tabs(["Log in", "Create account"])

    with login.form("login", clear_on_submit=True):
        name = st.text_input("Username").strip().lower()
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            user = sql.login(db, name, password)
            if user is None:
                st.error("Incorrect username or password.")
            else:
                state.account = (user, name)
                sql.log(db, name, "login")
                st.rerun()

    with register.form("register", clear_on_submit=True):
        name = st.text_input("Username").strip().lower()
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Create account"):
            if not name or not password.strip():
                st.error("Enter a username and password.")
            elif sql.register(db, name, password):
                st.success("Account created. Open Log in.")
            else:
                st.error("Username already taken.")


def add_professor(directory):
    st.title("Add professor")
    with st.form("add"):
        name = st.text_input("Full name").strip()
        course = st.selectbox("Winter course", directory.courses())
        photo = st.file_uploader("Photo (optional, up to 2 MB)", type=["jpg","jpeg","png","webp"])
        if not st.form_submit_button("Add and review"):
            return

    if not name:
        st.error("Enter the professor's name.")
        return
    try:
        if photo:
            if photo.size > 2 * 1024 * 1024:
                raise ValueError("Choose a photo up to 2 MB.")
            with Image.open(photo, formats=["PNG","JPEG","WEBP"]) as image:
                if image.width * image.height > 12000000 or image.is_animated:
                    raise ValueError("Choose a still image up to 12 megapixels.")
                image.load()
            photo = photo.getvalue()
        state.new_id = directory.add(name, course, photo)
        st.rerun()
    except ValueError as error:
        st.error(str(error))
    except (OSError, Image.DecompressionBombError):
        st.error("Choose a valid photo.")


def review_form(db, user, assignment):
    old = sql.my_review(db, user, assignment)
    quality, clarity, difficulty, comment = old or (3, 3, 3, "")
    with st.form(f"review_{assignment}"):
        st.subheader("Edit your review" if old else "Add your review")
        quality = st.slider("Teaching quality", 1, 5, quality)
        clarity = st.slider("Clarity", 1, 5, clarity)
        difficulty = st.slider("Difficulty", 1, 5, difficulty)
        comment = st.text_area("Comment", comment, max_chars=500)
        if st.form_submit_button("Save review"):
            sql.save_review(db, user, assignment, (quality, clarity, difficulty), comment.strip())
            state.message = "Review saved."
            st.rerun()
    if old and st.button("Delete my review"):
        sql.delete_review(db, user, assignment)
        state.message = "Review deleted."
        st.rerun()


def professors(db, directory, user):
    st.title("Rate my professor")
    search = st.text_input("Find a course or professor")
    labels = {}
    default = 0
    for item in directory.listings().itertuples():
        label = f"{item.course} · {item.name} · {item.code}"
        if search.lower() in label.lower():
            if item.id == state.get("preferred", 5):
                default = len(labels)
            labels[label] = item
    if not labels:
        st.info("No matches.")
        return

    options = list(labels)
    selected = st.selectbox("Course and instructor", options, index=default)
    item = labels[selected]
    photo, info = st.columns([1, 5])
    if item.image:
        photo.image(item.image, width=130)
    else:
        photo.header("".join(word[0] for word in item.name.split()[:2]).upper())
    info.subheader(item.name)
    info.write(f"{item.course} · {item.hours} hours · {item.first_term_ects} ECTS")
    info.caption(item.tools)

    data = sql.feedback(db)
    reviews = data[data.assignment == item.id]
    charts.summary(reviews)
    left, right = st.columns(2)
    with left:
        review_form(db, user, item.id)
    right.subheader("Feedback")
    if reviews.empty:
        right.info("No reviews yet.")
    for row in reviews.sort_values("ts", ascending=False).itertuples():
        with right.container(border=True):
            if row.ts:
                st.caption(row.ts[:10])
            st.write(f"Quality {row.quality} · Clarity {row.clarity} · Difficulty {row.difficulty}")
            st.text(row.comment)


def main(db):
    st.caption("WNE UW · Data Science and Business Analytics · Winter 2026/27")
    if "account" not in state:
        sign_in(db)
        return

    user, name = state.account
    directory = sql.ProfessorDirectory(db)
    st.sidebar.header("DSBA reviews")
    st.sidebar.text("Signed in as " + name)
    if "new_id" in state:
        state.page = "Professors"
        state.preferred = state.new_id
        del state.new_id
        st.success("Professor added. You can now submit a review.")
    page = st.sidebar.radio("Explore", ["Professors", "Add professor", "Student ratings"], key="page")
    if st.sidebar.button("Log out"):
        sql.log(db, name, "logout")
        state.clear()
        st.rerun()
    if "message" in state:
        st.success(state.pop("message"))
    if page == "Professors":
        professors(db, directory, user)
    elif page == "Add professor":
        add_professor(directory)
    else:
        charts.ratings(sql.feedback(db))


setup_database.initialize_database()

with closing(sql.connect()) as connection:
    main(connection)
