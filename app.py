import streamlit as st
import pandas as pd
import datetime
from database import init_db, add_patient, get_all_patients, update_patient, delete_patient
from prediction_service import get_prediction
from utils import is_valid_email, is_valid_dob

init_db()

st.set_page_config(page_title="Health Prediction App", layout="wide", page_icon="🏥")

st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #dee2e6;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    .metric-value {
        font-size: 2.5em;
        font-weight: bold;
        color: #0d6efd;
    }
    .metric-title {
        font-size: 1.1em;
        color: #6c757d;
        font-weight: 600;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

def render_dashboard():
    st.title("🏥 Health Prediction Dashboard")
    df = get_all_patients()
    
    if df.empty:
        st.info("No patient records found. Please navigate to 'Add Patient' to create some.")
        return
        
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">Total Patients</div>
                <div class="metric-value">{len(df)}</div>
            </div>
        ''', unsafe_allow_html=True)
        
    with col2:
        high_glucose = len(df[df['glucose'] > 125])
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">High Glucose Count (>125)</div>
                <div class="metric-value" style="color: #dc3545;">{high_glucose}</div>
            </div>
        ''', unsafe_allow_html=True)
        
    with col3:
        high_chol = len(df[df['cholesterol'] > 240])
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-title">High Cholesterol Count (>240)</div>
                <div class="metric-value" style="color: #dc3545;">{high_chol}</div>
            </div>
        ''', unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("Recent Records")
    recent_df = df.sort_values(by='id', ascending=False).head(5)
    st.dataframe(recent_df, use_container_width=True)

def render_add_patient():
    st.title("➕ Add New Patient")
    
    with st.form("add_patient_form", clear_on_submit=True):
        st.subheader("Patient Information")
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Full Name *")
            email = st.text_input("Email Address *")
            dob = st.date_input("Date of Birth *", min_value=datetime.date(1900, 1, 1), max_value=datetime.date.today())
            
        with col2:
            glucose = st.number_input("Glucose (mg/dL) *", min_value=0.0, step=0.1, format="%.2f")
            haemoglobin = st.number_input("Haemoglobin (g/dL) *", min_value=0.0, step=0.1, format="%.2f")
            cholesterol = st.number_input("Cholesterol (mg/dL) *", min_value=0.0, step=0.1, format="%.2f")
            
        st.markdown("*Required fields")
        submitted = st.form_submit_button("Save Patient", type="primary")
        
        if submitted:
            errors = []
            if not full_name.strip(): errors.append("Full Name is required.")
            if not is_valid_email(email): errors.append("Valid Email Address is required.")
            if not is_valid_dob(dob): errors.append("Date of Birth cannot be in the future.")
            if glucose <= 0: errors.append("Glucose must be greater than 0.")
            if haemoglobin <= 0: errors.append("Haemoglobin must be greater than 0.")
            if cholesterol <= 0: errors.append("Cholesterol must be greater than 0.")
            
            if errors:
                for err in errors:
                    st.error(err)
            else:
                with st.spinner("Analyzing blood test results with AI..."):
                    remarks = get_prediction(glucose, haemoglobin, cholesterol)
                    add_patient(full_name, str(dob), email, glucose, haemoglobin, cholesterol, remarks)
                
                st.success("Patient added successfully!")
                st.info(f"**AI Analysis:** {remarks}")

def render_view_patients():
    st.title("📋 View & Manage Patients")
    df = get_all_patients()
    
    if df.empty:
        st.warning("No patients found in the database.")
        return
        
    search_query = st.text_input("🔍 Search by Patient Name", "")
    if search_query:
        df = df[df['full_name'].str.contains(search_query, case=False, na=False)]
        
    st.dataframe(df, use_container_width=True)
    
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Data to CSV",
        data=csv,
        file_name='patients_export.csv',
        mime='text/csv',
    )
    
    st.markdown("---")
    st.subheader("Manage Record")
    
    patient_id = st.selectbox("Select Patient ID to Manage", [None] + df['id'].tolist())
    
    if patient_id:
        patient_data = df[df['id'] == patient_id].iloc[0]
        
        tab1, tab2, tab3 = st.tabs(["👁️ View Full Details", "✏️ Edit Record", "🗑️ Delete Record"])
        
        with tab1:
            st.write("### Patient Full Details")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**ID:** {patient_data['id']}")
                st.write(f"**Name:** {patient_data['full_name']}")
                st.write(f"**Date of Birth:** {patient_data['date_of_birth']}")
                st.write(f"**Email:** {patient_data['email']}")
            with col2:
                st.write(f"**Glucose:** {patient_data['glucose']} mg/dL")
                st.write(f"**Haemoglobin:** {patient_data['haemoglobin']} g/dL")
                st.write(f"**Cholesterol:** {patient_data['cholesterol']} mg/dL")
                st.write(f"**Created At:** {patient_data['created_at']}")
            
            st.markdown("**AI Remarks:**")
            st.info(patient_data['remarks'])
            
        with tab2:
            st.write("### Edit Patient Record")
            with st.form("edit_patient_form"):
                e_name = st.text_input("Full Name", value=patient_data['full_name'])
                e_email = st.text_input("Email", value=patient_data['email'])
                
                try:
                    e_dob_val = datetime.datetime.strptime(patient_data['date_of_birth'], "%Y-%m-%d").date()
                except ValueError:
                    e_dob_val = datetime.date.today()
                    
                e_dob = st.date_input("Date of Birth", value=e_dob_val, max_value=datetime.date.today())
                e_glucose = st.number_input("Glucose", value=float(patient_data['glucose']), min_value=0.0)
                e_haemo = st.number_input("Haemoglobin", value=float(patient_data['haemoglobin']), min_value=0.0)
                e_chol = st.number_input("Cholesterol", value=float(patient_data['cholesterol']), min_value=0.0)
                
                if st.form_submit_button("Update Patient", type="primary"):
                    errors = []
                    if not e_name.strip(): errors.append("Full Name is required.")
                    if not is_valid_email(e_email): errors.append("Valid Email Address is required.")
                    if e_glucose <= 0 or e_haemo <= 0 or e_chol <= 0:
                        errors.append("Medical values must be greater than 0.")
                        
                    if errors:
                        for err in errors: st.error(err)
                    else:
                        with st.spinner("Regenerating AI Analysis for updated data..."):
                            new_remarks = get_prediction(e_glucose, e_haemo, e_chol)
                            update_patient(patient_id, e_name, str(e_dob), e_email, e_glucose, e_haemo, e_chol, new_remarks)
                        st.success("Record updated successfully! Please refresh or reload the page.")
                        
        with tab3:
            st.write("### Delete Patient Record")
            st.warning("⚠️ Are you sure you want to delete this record? This action cannot be undone.")
            if st.button("Confirm Delete", type="primary"):
                delete_patient(patient_id)
                st.success("Record deleted successfully! Please refresh or reload the page.")

def main():
    st.sidebar.title("Navigation")
    menu = ["Dashboard", "Add Patient", "View Patients"]
    choice = st.sidebar.radio("Go to", menu)
    
    if choice == "Dashboard":
        render_dashboard()
    elif choice == "Add Patient":
        render_add_patient()
    elif choice == "View Patients":
        render_view_patients()

if __name__ == '__main__':
    main()
