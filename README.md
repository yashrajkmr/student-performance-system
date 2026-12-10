# Student Performance Analytics and Management System

An interactive Streamlit web application built using NumPy, Pandas, Matplotlib, and SQLite3 to analyze student performance factors and manage student records.

## Features
- **Module 1 (NumPy & Pandas):** Data inspection, missing value imputation using mode, NumPy statistical metrics, and derived features (`Study_Efficiency` and `Performance_Category`).
- **Module 2 (Data Exploration & Visualization):** Interactive filters, KPI summary cards, Matplotlib visualizations (Bar, Pie, Histogram, Scatter), parental involvement comparison table, and CSV export.
- **Module 3 (SQLite Database Management):** Auto-generated unique `Student_ID` primary key, parameterized SQL queries for Create, Read, Update, Delete (CRUD), and Student ID search.

## How to Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py