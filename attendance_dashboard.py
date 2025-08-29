import streamlit as st
import pdfplumber
import pandas as pd
from io import BytesIO

# -------------------------------
# Page setup
# -------------------------------
st.set_page_config(page_title="Teachers Attendance Dashboard", layout="wide")
st.title("📊 School Teachers Attendance Dashboard")

# -------------------------------
# File uploader
# -------------------------------
uploaded_file = st.file_uploader("📂 Upload Attendance PDF", type="pdf")

if uploaded_file:
    rows = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            table = page.extract_table()
            if table:
                headers = table[0]
                for row in table[1:]:
                    rows.append(row)

    # -------------------------------
    # Build DataFrame
    # -------------------------------
    df = pd.DataFrame(
        rows,
        columns=[
            "Sl_No", "Block_Name", "School_Complex",
            "School_Name", "UDISE_Id", "Staff_Name",
            "Attendance", "In_Time"
        ]
    )

    # Clean Attendance
    df["Attendance"] = df["Attendance"].str.strip().str.capitalize()
    df["Attendance"] = df["Attendance"].replace({
        "P": "Present", "A": "Absent", "L": "Leave"
    })

    # -------------------------------
    # Show raw data
    # -------------------------------
    st.subheader("📌 Raw Attendance Data")
    st.dataframe(df, use_container_width=True)

    # -------------------------------
    # Block-wise summary
    # -------------------------------
    st.subheader("📌 Block-wise Summary")
    block_summary = df.groupby(["Block_Name", "Attendance"]).size().unstack(fill_value=0)
    block_summary["Total"] = block_summary.sum(axis=1)
    st.dataframe(block_summary, use_container_width=True)

    # -------------------------------
    # Absentees
    # -------------------------------
    st.subheader("📌 Absentees List (Grouped by Block & School)")
    absentees = df[df["Attendance"] == "Absent"].sort_values(
        by=["Block_Name", "School_Name", "Staff_Name"]
    )
    st.dataframe(absentees, use_container_width=True)

    # -------------------------------
    # Charts
    # -------------------------------
    st.subheader("📊 Attendance Overview by Block")
    chart_data = block_summary[["Present", "Absent", "Leave"]]
    st.bar_chart(chart_data)

    # -------------------------------
    # Excel export
    # -------------------------------
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        block_summary.to_excel(writer, sheet_name="Block Summary")
        absentees.to_excel(writer, sheet_name="Absentees", index=False)
    output.seek(0)

    st.download_button(
        "📥 Download Excel Report",
        data=output,
        file_name="attendance_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.info("👆 Please upload an Attendance PDF file to begin.")
