import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import streamlit as st


def summary(data):
    count, quality, difficulty = st.columns(3)
    count.metric("Reviews", len(data))
    if data.empty:
        quality.metric("Quality", "—")
        difficulty.metric("Difficulty", "—")
        return

    # Each row has two scores. Average each column of the matrix.
    scores = data[["quality", "difficulty"]].to_numpy()
    averages = np.mean(scores, axis=0)
    quality.metric("Quality", f"{averages[0]:.2f} / 5")
    difficulty.metric("Difficulty", f"{averages[1]:.2f} / 5")


def bar_chart(values, title):
    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    values = values.sort_values()
    bars = ax.barh(values.index, values, color="#00796E")
    ax.bar_label(bars, fmt="%.2f", padding=4)
    ax.set(title=title, xlim=(0, 5.8), xlabel="Average out of 5")
    sns.despine()
    st.pyplot(fig)
    plt.close(fig)


def ratings(data):
    st.title("Student ratings")
    names = st.multiselect("Filter by instructor", sorted(data.instructor.unique()))
    if names:
        data = data[data.instructor.isin(names)]
    if data.empty:
        st.info("No ratings yet.")
        return
    generated = int(data["sample"].sum())
    if generated:
        st.caption(f"Includes {generated} generated demo reviews. These are not student submissions.")
    
    groups = data.groupby(["instructor", "course"])
    table = groups[["quality", "clarity", "difficulty"]].mean()
    table["reviews"] = groups.size()
    table = table.sort_values(["quality", "reviews"], ascending=False)
    st.dataframe(table.round(2).reset_index(), hide_index=True)
    summary(data)

    left, right = st.columns(2)
    with left:
        bar_chart(data.groupby("instructor").quality.mean(), "Teaching quality")
        bar_chart(data.groupby("course").difficulty.mean(), "Course difficulty")
    with right:
        bar_chart(data.groupby("instructor").clarity.mean(), "Clarity")
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        sns.countplot(data=data, x="difficulty", order=[1, 2, 3, 4, 5], ax=ax, color="#285585")
        ax.set(title="Difficulty scores", xlabel="1 = easy, 5 = hard", ylabel="Reviews")
        st.pyplot(fig)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 3), layout="constrained")
    average = data.quality.expanding().mean()
    ax.plot(range(1, len(data) + 1), average, color="#00796E", marker=".")
    ax.set(title="Running average of teaching quality", xlabel="Reviews included", ylim=(0, 5.2))
    st.pyplot(fig)
    plt.close(fig)

