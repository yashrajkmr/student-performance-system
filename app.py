import io
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Student Performance Analytics and Management System", layout="wide")
st.title("Student Performance Analytics and Management System")

CSV_FILE = "StudentPerformanceFactors - StudentPerformanceFactors.csv"
DB_FILE = "student_performance.db"


def get_category(score):
    # classify exam score into three buckets
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    return "Needs Improvement"


def load_data():
    raw = pd.read_csv(CSV_FILE)
    clean = raw.copy()

    # fill missing categorical values using mode
    for col in clean.columns:
        if clean[col].isna().sum() > 0:
            clean[col] = clean[col].fillna(clean[col].mode()[0])

    # add derived columns
    clean["study_efficiency"] = np.round(clean["Exam_Score"] / clean["Hours_Studied"], 2)
    clean["performance_category"] = clean["Exam_Score"].apply(get_category)
    return raw, clean


def setup_db(clean_df):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # student_id auto-generates a unique id for every record
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gender TEXT,
            age INTEGER,
            hours_studied INTEGER,
            attendance INTEGER,
            parental_involvement TEXT,
            access_to_resources TEXT,
            motivation_level TEXT,
            exam_score INTEGER,
            study_efficiency REAL,
            performance_category TEXT
        )
    """)

    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        rows = [
            (
                r["Gender"],
                18,
                int(r["Hours_Studied"]),
                int(r["Attendance"]),
                r["Parental_Involvement"],
                r["Access_to_Resources"],
                r["Motivation_Level"],
                int(r["Exam_Score"]),
                float(r["study_efficiency"]),
                r["performance_category"],
            )
            for _, r in clean_df.iterrows()
        ]
        cur.executemany(
            """
            INSERT INTO students (
                gender, age, hours_studied, attendance, parental_involvement,
                access_to_resources, motivation_level, exam_score,
                study_efficiency, performance_category
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
    conn.close()


raw_df, df = load_data()
setup_db(df)

if "msg" not in st.session_state:
    st.session_state.msg = ""

part = st.sidebar.radio(
    "Modules",
    ["1. NumPy & Pandas", "2. Data Exploration & Charts", "3. Database CRUD"],
)

# ---------------- MODULE 1 ----------------
if part == "1. NumPy & Pandas":
    st.header("1. NumPy & Pandas Analysis")

    st.subheader("First 10 Records")
    st.dataframe(raw_df.head(10))

    st.subheader("Dataset Info")
    buf = io.StringIO()
    raw_df.info(buf=buf)
    st.text(buf.getvalue())

    st.subheader("Missing Values")
    c1, c2 = st.columns(2)
    c1.write("Before cleaning:")
    c1.write(raw_df.isna().sum()[raw_df.isna().sum() > 0])
    c2.write("After cleaning (mode fill):")
    c2.write(df.isna().sum()[df.isna().sum() > 0])

    st.subheader("NumPy Statistics")
    scores = df["Exam_Score"].to_numpy()
    hours = df["Hours_Studied"].to_numpy()

    m1, m2, m3 = st.columns(3)
    m1.metric("Mean Exam Score", f"{np.mean(scores):.2f}")
    m2.metric("Median Exam Score", f"{np.median(scores):.2f}")
    m3.metric("Std Dev Exam Score", f"{np.std(scores):.2f}")

    m4, m5, m6 = st.columns(3)
    m4.metric("Min Hours Studied", int(np.min(hours)))
    m5.metric("Max Hours Studied", int(np.max(hours)))
    m6.metric("Scores Above 80", int(np.sum(scores > 80)))

    st.subheader("New Columns Preview")
    st.dataframe(df[["Hours_Studied", "Exam_Score", "study_efficiency", "performance_category"]].head(15))

# ---------------- MODULE 2 ----------------
elif part == "2. Data Exploration & Charts":
    st.header("2. Data Exploration & Visualization")

    st.sidebar.subheader("Filters")
    g_sel = st.sidebar.multiselect("Gender", df["Gender"].unique(), default=list(df["Gender"].unique()))
    p_sel = st.sidebar.multiselect(
        "Parental Involvement",
        df["Parental_Involvement"].unique(),
        default=list(df["Parental_Involvement"].unique()),
    )
    r_sel = st.sidebar.multiselect(
        "Access to Resources",
        df["Access_to_Resources"].unique(),
        default=list(df["Access_to_Resources"].unique()),
    )
    m_sel = st.sidebar.multiselect(
        "Motivation Level",
        df["Motivation_Level"].unique(),
        default=list(df["Motivation_Level"].unique()),
    )

    fdf = df[
        df["Gender"].isin(g_sel)
        & df["Parental_Involvement"].isin(p_sel)
        & df["Access_to_Resources"].isin(r_sel)
        & df["Motivation_Level"].isin(m_sel)
    ]

    if fdf.empty:
        st.warning("No matching records for current filter selection.")
    else:
        k1, k2, k3 = st.columns(3)
        k1.metric("Avg Exam Score", f"{fdf['Exam_Score'].mean():.2f}")
        k2.metric("Avg Attendance", f"{fdf['Attendance'].mean():.2f}%")
        k3.metric("Avg Study Hours", f"{fdf['Hours_Studied'].mean():.2f}")

        left, right = st.columns(2)

        with left:
            fig, ax = plt.subplots(figsize=(5, 3.8))
            g_avg = fdf.groupby("Gender")["Exam_Score"].mean()
            ax.bar(g_avg.index, g_avg.values)
            ax.set_title("Avg Exam Score by Gender")
            ax.set_ylabel("Avg Exam Score")
            ax.set_ylim(0, 100)
            st.pyplot(fig)

        with right:
            fig, ax = plt.subplots(figsize=(5.5, 3.8))
            p_cnt = fdf["performance_category"].value_counts()
            tot = p_cnt.sum()
            wedges, _ = ax.pie(p_cnt.values, startangle=90)
            labels = [f"{k} ({v}, {v / tot * 100:.1f}%)" for k, v in zip(p_cnt.index, p_cnt.values)]
            ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1, 0.5))
            ax.set_title("Performance Categories")
            plt.tight_layout()
            st.pyplot(fig)

        left2, right2 = st.columns(2)

        with left2:
            fig, ax = plt.subplots(figsize=(5, 3.8))
            ax.hist(fdf["Exam_Score"], bins=15, edgecolor="black")
            ax.set_title("Exam Score Distribution")
            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Students")
            st.pyplot(fig)

        with right2:
            fig, ax = plt.subplots(figsize=(5, 3.8))
            ax.scatter(fdf["Hours_Studied"], fdf["Exam_Score"], alpha=0.5)
            ax.set_title("Hours Studied vs Exam Score")
            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            st.pyplot(fig)

        st.subheader("Parental Involvement Summary")
        parent_summary = (
            fdf.groupby("Parental_Involvement")["Exam_Score"]
            .mean()
            .round(2)
            .reset_index(name="Avg_Exam_Score")
        )
        st.table(parent_summary)

        st.download_button(
            "Download Filtered CSV",
            fdf.to_csv(index=False).encode("utf-8"),
            "filtered_students.csv",
            "text/csv",
        )

# ---------------- MODULE 3 ----------------
elif part == "3. Database CRUD":
    st.header("3. SQLite Student Records")

    if st.session_state.msg:
        st.success(st.session_state.msg)

    t_read, t_add, t_upd, t_del = st.tabs(["View & Search", "Add", "Update", "Delete"])

    with t_add:
        with st.form("add_form"):
            gender = st.selectbox("Gender", ["Male", "Female"])
            age = st.number_input("Age", min_value=10, max_value=100, value=18)
            hours = st.number_input("Hours Studied", min_value=1, max_value=100, value=20)
            att = st.number_input("Attendance", min_value=0, max_value=100, value=85)
            parent = st.selectbox("Parental Involvement", ["Low", "Medium", "High"])
            res_acc = st.selectbox("Access to Resources", ["Low", "Medium", "High"])
            mot = st.selectbox("Motivation Level", ["Low", "Medium", "High"])
            score = st.number_input("Exam Score", min_value=0, max_value=100, value=75)
            if st.form_submit_button("Add Student"):
                eff = round(score / hours, 2)
                cat = get_category(score)
                conn = sqlite3.connect(DB_FILE)
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO students (
                        gender, age, hours_studied, attendance, parental_involvement,
                        access_to_resources, motivation_level, exam_score,
                        study_efficiency, performance_category
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (gender, int(age), int(hours), int(att), parent, res_acc, mot, int(score), float(eff), cat),
                )
                conn.commit()
                new_id = cur.lastrowid
                conn.close()
                st.session_state.msg = f"Added student with ID {new_id}."
                st.rerun()

    with t_upd:
        uid = st.number_input("Student ID to Update", min_value=1, step=1, value=1, key="u_id")
        with st.form("upd_form"):
            ugender = st.selectbox("Gender", ["Male", "Female"], key="u_gen")
            uage = st.number_input("Age", min_value=10, max_value=100, value=19, key="u_age")
            uhours = st.number_input("Hours Studied", min_value=1, max_value=100, value=25, key="u_hrs")
            uatt = st.number_input("Attendance", min_value=0, max_value=100, value=90, key="u_att")
            uscore = st.number_input("Exam Score", min_value=0, max_value=100, value=82, key="u_scr")
            if st.form_submit_button("Update Student"):
                eff = round(uscore / uhours, 2)
                cat = get_category(uscore)
                conn = sqlite3.connect(DB_FILE)
                cur = conn.cursor()
                cur.execute(
                    """
                    UPDATE students
                    SET gender=?, age=?, hours_studied=?, attendance=?,
                        exam_score=?, study_efficiency=?, performance_category=?
                    WHERE student_id=?
                    """,
                    (ugender, int(uage), int(uhours), int(uatt), int(uscore), float(eff), cat, int(uid)),
                )
                conn.commit()
                cnt = cur.rowcount
                conn.close()
                st.session_state.msg = f"Updated student ID {int(uid)}." if cnt else f"ID {int(uid)} not found."
                st.rerun()

    with t_del:
        did = st.number_input("Student ID to Delete", min_value=1, step=1, value=1, key="d_id")
        if st.button("Delete Student"):
            conn = sqlite3.connect(DB_FILE)
            cur = conn.cursor()
            cur.execute("DELETE FROM students WHERE student_id=?", (int(did),))
            conn.commit()
            cnt = cur.rowcount
            conn.close()
            st.session_state.msg = f"Deleted student ID {int(did)}." if cnt else f"ID {int(did)} not found."
            st.rerun()

    with t_read:
        sid = st.number_input("Search by Student ID", min_value=1, step=1, value=1, key="s_id")
        if st.button("Search"):
            conn = sqlite3.connect(DB_FILE)
            found = pd.read_sql_query("SELECT * FROM students WHERE student_id=?", conn, params=(int(sid),))
            conn.close()
            if found.empty:
                st.warning("No student found with that ID.")
            else:
                st.dataframe(found)

        st.subheader("All Records (Latest 50)")
        conn = sqlite3.connect(DB_FILE)
        all_rows = pd.read_sql_query("SELECT * FROM students ORDER BY student_id DESC LIMIT 50", conn)
        conn.close()
        st.dataframe(all_rows)