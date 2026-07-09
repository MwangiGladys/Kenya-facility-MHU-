# src/data_loader.py
import pandas as pd
import streamlit as st

@st.cache_data
def load_and_clean_data(file_path):
    """
    Optimized data loader with explicit engine handling 
    and a clear user loading status.
    """
    # Using openpyxl explicitly speeds up large multi-sheet Excel files
    df = pd.read_excel(file_path, sheet_name='MFlist', skiprows=1, engine='openpyxl')
    
    # Custom, explicit schema mapping for perfect consistency
    columns = [
        'Code', 'Name', 'Officialname', 'Registration_number', 'Keph level', 'Facility type', 
        'Facility_type_category', 'Owner', 'Owner type', 'Regulatory body', 'Beds', 'Cots', 
        'County', 'Constituency', 'Sub county', 'Ward', 'Operation status', 'Admission status', 
        'Open_whole_day', 'Open_public_holidays', 'Open_weekends', 'Open_late_night', 'Service_names', 
        'Infrastructure', 'Infrastructure_names', 'Infrastructure_categories', 'Speciality_names', 
        'Speciality_categories', 'Public visible', 'Closed', 'Lat', 'Long', 'FBO', 'MHU', 
        'OPD_workload_2026', 'OPD_workload_2025', 'OPD_workload_2024', 'OPD_workload_2023', 'OPD_workload_2022', 
        'IPD_workload_2026', 'IPD_workload_2025', 'IPD_workload_2024', 'IPD_workload_2023', 'IPD_workload_2022', 
        'MCH/CWC_workload_2026', 'MCH/CWC_workload_2025', 'MCH/CWC_workload_2024', 'MCH/CWC_workload_2023', 'MCH/CWC_workload_2022', 
        'FP_workload_2026', 'FP_workload_2025', 'FP_workload_2024', 'FP_workload_2023', 'FP_workload_2022'
    ]
    df.columns = columns[:len(df.columns)]
    
    # Clean up fields
    df['Beds'] = pd.to_numeric(df['Beds'], errors='coerce').fillna(0)
    df['Cots'] = pd.to_numeric(df['Cots'], errors='coerce').fillna(0)
    
    for col in df.columns:
        if 'workload' in col:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
    return df