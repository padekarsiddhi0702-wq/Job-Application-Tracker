import mysql.connector
import pandas as pd
import streamlit as st

def get_connection():
    connection = mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["Siddhi@0702"],
        database=st.secrets["mysql"]["database"],
        port=st.secrets["mysql"]["port"]
    )
    return connection

 # Get All Applications
def get_applications():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM applications")

        records = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        return pd.DataFrame(records, columns=columns)

    finally:
        cursor.close()
        conn.close()


# Update Application
def update_application(
    application_id,
    company_name,
    job_role,
    location,
    application_date,
    status,
    interview_date,
    follow_up_date
):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        UPDATE applications
        SET company_name=%s,
            job_role=%s,
            location=%s,
            application_date=%s,
            status=%s,
            interview_date=%s,
            follow_up_date=%s
        WHERE id=%s
        """

        values = (
            company_name,
            job_role,
            location,
            application_date,
            status,
            interview_date,
            follow_up_date,
            application_id
        )

        cursor.execute(query, values)
        conn.commit()

        return cursor.rowcount > 0

    finally:
        cursor.close()
        conn.close()

        # Delete Application
def delete_application(application_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = "DELETE FROM applications WHERE id = %s"

        cursor.execute(query, (application_id,))
        conn.commit()

        return cursor.rowcount > 0

    finally:
        cursor.close()
        conn.close()