import streamlit as st
import pandas as pd

from database import (
    get_connection,
    get_applications,
    update_application,
    delete_application
)

# PAGE CONFIGURATION

st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="💼",
    layout="wide"
)

# CUSTOM CSS STYLING

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

h1, h2, h3 {
    color: #FFFFFF !important;
    font-weight: 700;
}

.stButton > button {
    background-color: #2563EB;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

.stTextInput input,
.stSelectbox,
.stDateInput input {
    border-radius: 8px;
}

[data-testid="stMetric"] {
    background-color: #17263F;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #263B5B;
}

[data-testid="stDataFrame"] {
    border: 1px solid #263B5B;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# HELPER FUNCTION FOR DATES

def safe_date(value):

    if pd.isna(value):
        return None

    return pd.to_datetime(value).date()


# MAIN TITLE

st.title("💼 Job Application Tracker")
st.write("Manage and track your job applications.")

st.sidebar.title("Menu")

menu = st.sidebar.radio(
    "Select Option",
    [
        "Dashboard",
        "Add Application",
        "View Applications",
        "Reports"
    ]
)


# DASHBOARD

if menu == "Dashboard":

    st.header("📊 Dashboard")

    st.write("Welcome! Manage your job applications here.")

    try:

        df = get_applications()

        total = len(df)

        if total > 0:

            applied = len(df[df["status"] == "Applied"])
            interview = len(df[df["status"] == "Interview"])
            selected = len(df[df["status"] == "Selected"])
            rejected = len(df[df["status"] == "Rejected"])

        else:

            applied = 0
            interview = 0
            selected = 0
            rejected = 0

        col1, col2= st.columns(2)

# FIRST ROW

        col1.metric("Total Applications", total)
        col2.metric("Applied", applied)

#SECOND ROW
        st.markdown("")
        col3,col4,col5=st.columns(3)
        col3.metric("Interview", interview)
        col4.metric("Selected", selected)
        col5.metric("Rejected", rejected)

    except Exception as e:

        st.error(f"Error: {e}")


# ADD APPLICATION

elif menu == "Add Application":

    st.header("➕ Add New Job Application")

    with st.form("application_form"):

        company = st.text_input("Company Name")

        role = st.text_input("Job Role")

        location = st.text_input("Location")

        application_date = st.date_input("Application Date")

        status = st.selectbox(
            "Application Status",
            ["Applied", "Interview", "Selected", "Rejected"]
        )

        has_interview = st.checkbox("Add Interview Date")

        interview_date = None

        if has_interview:
            interview_date = st.date_input("Interview Date")

        has_followup = st.checkbox("Add Follow-up Date")

        follow_up_date = None

        if has_followup:
            follow_up_date = st.date_input("Follow-up Date")

        submit = st.form_submit_button("Save Application")

        if submit:

            if company.strip() and role.strip():

                conn = None
                cursor = None

                try:

                    conn = get_connection()
                    cursor = conn.cursor()

                    query = """
                    INSERT INTO applications
                    (
                        company_name,
                        job_role,
                        location,
                        application_date,
                        status,
                        interview_date,
                        follow_up_date
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """

                    values = (
                        company.strip(),
                        role.strip(),
                        location.strip(),
                        application_date,
                        status,
                        interview_date,
                        follow_up_date
                    )

                    cursor.execute(query, values)

                    conn.commit()

                    st.success("Application saved successfully!")

                except Exception as e:

                    if conn is not None:
                        conn.rollback()

                    st.error(f"Error: {e}")

                finally:

                    if cursor is not None:
                        cursor.close()

                    if conn is not None:
                        conn.close()

            else:

                st.warning(
                    "Please enter Company Name and Job Role."
                )


# VIEW APPLICATIONS

elif menu == "View Applications":

    st.header("📋 My Job Applications")

    try:

        df = get_applications()

        if not df.empty:

            st.success(f"Total Applications: {len(df)}")

            st.dataframe(
                df,
                width="stretch",
                hide_index=True
            )

            # EDIT APPLICATION

            st.subheader("✏️ Edit Application")

            application_id = st.selectbox(
                "Select Application ID",
                df["id"].tolist()
            )

            selected_application = df[
                df["id"] == application_id
            ].iloc[0]

            with st.form("edit_application_form"):

                company_name = st.text_input(
                    "Company Name",
                    value=selected_application["company_name"]
                )

                job_role = st.text_input(
                    "Job Role",
                    value=selected_application["job_role"]
                )

                location = st.text_input(
                    "Location",
                    value=(
                        selected_application["location"]
                        if pd.notna(selected_application["location"])
                        else ""
                    )
                )

                application_date = st.date_input(
                    "Application Date",
                    value=safe_date(
                        selected_application["application_date"]
                    )
                )

                status_options = [
                    "Applied",
                    "Interview",
                    "Selected",
                    "Rejected"
                ]

                current_status = selected_application["status"]

                status_index = (
                    status_options.index(current_status)
                    if current_status in status_options
                    else 0
                )

                status = st.selectbox(
                    "Status",
                    status_options,
                    index=status_index
                )

                # INTERVIEW DATE

                old_interview_date = safe_date(
                    selected_application["interview_date"]
                )

                has_interview = st.checkbox(
                    "Add Interview Date",
                    value=old_interview_date is not None
                )

                interview_date = None

                if has_interview:
                    interview_date = st.date_input(
                        "Interview Date",
                        value=old_interview_date
                    )

                # FOLLOW-UP DATE

                old_followup_date = safe_date(
                    selected_application["follow_up_date"]
                )

                has_followup = st.checkbox(
                    "Add Follow-up Date",
                    value=old_followup_date is not None
                )

                follow_up_date = None

                if has_followup:
                    follow_up_date = st.date_input(
                        "Follow-up Date",
                        value=old_followup_date
                    )

                update_button = st.form_submit_button(
                    "Update Application"
                )

                if update_button:

                    if company_name.strip() and job_role.strip():

                        success = update_application(
                            application_id,
                            company_name.strip(),
                            job_role.strip(),
                            location.strip(),
                            application_date,
                            status,
                            interview_date,
                            follow_up_date
                        )

                        if success:
                            st.success(
                                "Application updated successfully!"
                            )
                            st.rerun()

                        else:
                            st.warning("No changes were made.")

                    else:
                        st.warning(
                            "Company Name and Job Role are required."
                        )

            # DELETE APPLICATION

            st.markdown("---")
            st.subheader("🗑️ Delete Application")

            delete_id = st.selectbox(
                "Select Application ID to Delete",
                df["id"].tolist(),
                key="delete_id"
            )

            if st.button("Delete Application", type="primary"):

                result = delete_application(delete_id)

                if result:
                    st.success(
                        "Application deleted successfully!"
                    )
                    st.rerun()

                else:
                    st.error("Application not found!")

        else:
            st.info("No applications found.")

    except Exception as e:
        st.error(f"Error: {e}")

# REPORTS

elif menu == "Reports":

    st.header("📈 Job Application Reports")

    try:

        df = get_applications()

        if not df.empty:

            # APPLICATION STATUS REPORT

            st.subheader("📊 Application Status Report")

            status_count = (
                df["status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Applications")
            )

            st.bar_chart(
                status_count,
                x="Status",
                y="Applications"
            )

            st.divider()

            # PIE CHART

            import plotly.express as px

            st.subheader("🍩 Application Status Distribution")

            fig = px.pie(
                status_count,
                names="Status",
                values="Applications",
                hole=0.55,
                title="Application Status Distribution"
            )

            fig.update_traces(
                textinfo="label+percent"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.divider()

            # COMPANY-WISE REPORT

            st.subheader("🏢 Company-wise Applications")

            company_count = (
                df["company_name"]
                .value_counts()
                .rename_axis("Company")
                .reset_index(name="Applications")
            )

            st.bar_chart(
                company_count,
                x="Company",
                y="Applications"
            )

        else:

            st.info("No data available to generate reports.")

    except Exception as e:

        st.error(f"Error: {e}")