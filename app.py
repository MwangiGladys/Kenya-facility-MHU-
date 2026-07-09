# app.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import glob

# 1. Page Config Setup (Must be the first Streamlit command)
st.set_page_config(page_title="Kenya Healthcare Master Analytics", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<h2 style='text-align: center;
           color: #1E3D59;
           margin-bottom: 30px;
           font-weight: 800;'>
KENYA HEALTHCARE FACILITY & WORKLOAD DASHBOARD
</h2>
""", unsafe_allow_html=True)

# ==========================================
# DATA LOADING
# ==========================================
@st.cache_data
def load_and_clean_dataset():
    """
    Scans the current directory and a data/ subfolder for the facility CSV,
    matching flexibly on filename (any .csv containing 'MFlist') so small
    filename differences don't silently break loading.
    """
    candidates = glob.glob("*.csv") + glob.glob("data/*.csv")
    csv_path = next((p for p in candidates if "MFlist" in p), None)

    if csv_path is None:
        return None

    df = pd.read_csv(csv_path, skiprows=1)

    columns_schema = [
        'Code', 'Name', 'Officialname', 'Registration_number', 'Keph level', 'Facility type',
        'Facility_type_category', 'Owner', 'Owner type', 'Regulatory body', 'Beds', 'Cots',
        'County', 'Constituency', 'Sub county', 'Ward', 'Operation status', 'Admission status',
        'Open_whole_day', 'Open_public_holidays', 'Open_weekends', 'Open_late_night', 'Service_names',
        'Infrastructure', 'Infrastructure_names', 'Infrastructure_categories', 'Speciality_names',
        'Speciality_categories', 'Public visible', 'Closed', 'Lat', 'Long', 'FBO', 'MHU',
        'OPD_2026', 'OPD_2025', 'OPD_2024', 'OPD_2023', 'OPD_2022',
        'IPD_2026', 'IPD_2025', 'IPD_2024', 'IPD_2023', 'IPD_2022',
        'MCH_CWC_2026', 'MCH_CWC_2025', 'MCH_CWC_2024', 'MCH_CWC_2023', 'MCH_CWC_2022',
        'FP_2026', 'FP_2025', 'FP_2024', 'FP_2023', 'FP_2022'
    ]
    df.columns = columns_schema[:len(df.columns)]

    # Clean core fields
    df['Beds'] = pd.to_numeric(df['Beds'], errors='coerce').fillna(0)
    df['Cots'] = pd.to_numeric(df['Cots'], errors='coerce').fillna(0)
    df['County'] = df['County'].fillna('Unknown').astype(str).str.strip().str.title()
    df['Keph level'] = df['Keph level'].fillna('Unclassified').astype(str)
    df['Owner type'] = df['Owner type'].fillna('Other').astype(str)
    df['Facility type'] = df['Facility type'].fillna('Unspecified').astype(str)
    df['Operation status'] = df['Operation status'].fillna('Unknown').astype(str)

    # Coordinates for map view
    df['Lat'] = pd.to_numeric(df['Lat'], errors='coerce')
    df['Long'] = pd.to_numeric(df['Long'], errors='coerce')

    # Workload metrics -> numeric
    workload_cols = [col for col in df.columns if any(yr in col for yr in ['2022', '2023', '2024', '2025', '2026'])]
    for col in workload_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    return df

with st.spinner("Processing your dataset sheets..."):
    df = load_and_clean_dataset()

if df is None:
    st.error("❌ Data File Not Found! Please make sure a CSV containing 'MFlist' in its name is in the project folder or a data/ subfolder.")
    st.stop()

# ==========================================
# HORIZONTAL FILTER CONTROLS (STYLED IN CARDS)
# ==========================================
FILTER_KEYS = ["f_county", "f_ftype", "f_owner", "f_keph", "f_opstatus", "f_fbo", "f_mhu"]

# Wrap the entire filter section in a beautifully bordered container
with st.container(border=True):
    st.markdown("<h4 style='color: #1E3D59; margin-top: 0;'>🔍 Master Filter Panel</h4>", unsafe_allow_html=True)
    
    col_f1, col_f2, col_f3, col_f4, col_f5 = st.columns(5)

    counties_list = sorted([c for c in df['County'].unique() if c not in ['Unknown', 'County', 'None']])
    with col_f1:
        selected_counties = st.multiselect("County", counties_list, default=[], key="f_county")

    facility_types = sorted(df['Facility type'].dropna().unique().tolist())
    with col_f2:
        selected_facility_types = st.multiselect("Facility Type", facility_types, default=[], key="f_ftype")

    owner_types = sorted(df['Owner type'].dropna().unique().tolist())
    with col_f3:
        selected_owner_types = st.multiselect("Owner Type", owner_types, default=[], key="f_owner")

    keph_levels = sorted(df['Keph level'].dropna().unique().tolist())
    with col_f4:
        selected_keph = st.multiselect("KEPH Level", keph_levels, default=[], key="f_keph")

    op_status_list = sorted(df['Operation status'].dropna().unique().tolist())
    with col_f5:
        selected_op_status = st.multiselect("Operation Status", op_status_list, default=[], key="f_opstatus")
    
    st.divider()

    # Secondary toggles and reset button
    col_c1, col_c2, col_c3, col_c4 = st.columns([1.5, 1.5, 1.5, 2])
    with col_c1:
        fbo_only = st.checkbox("FBO facilities only", key="f_fbo")
    with col_c2:
        mhu_only = st.checkbox("MHU facilities only", key="f_mhu")
    with col_c4:
        if st.button("🔄 Reset All Filters", use_container_width=True, type="primary"):
            for k in FILTER_KEYS:
                st.session_state.pop(k, None)
            st.rerun()

# Apply all filters
display_df = df.copy()
if selected_counties:
    display_df = display_df[display_df['County'].isin(selected_counties)]
if selected_facility_types:
    display_df = display_df[display_df['Facility type'].isin(selected_facility_types)]
if selected_owner_types:
    display_df = display_df[display_df['Owner type'].isin(selected_owner_types)]
if selected_keph:
    display_df = display_df[display_df['Keph level'].isin(selected_keph)]
if selected_op_status:
    display_df = display_df[display_df['Operation status'].isin(selected_op_status)]
if fbo_only:
    display_df = display_df[display_df['FBO'].astype(str).str.lower().isin(['yes', 'true', '1'])]
if mhu_only:
    display_df = display_df[display_df['MHU'].astype(str).str.lower().isin(['yes', 'true', '1'])]

if display_df.empty:
    st.warning(
        "⚠️ **No facilities match this combination of filters.** "
        "Each filter you select narrows the results further. "
        "Try removing one or more filters or click **🔄 Reset All Filters**."
    )
    st.stop()

st.markdown(f"<p style='color: #666; font-size: 14px;'><strong>📊 Active Selection: Showing {len(display_df):,} of {len(df):,} total facilities</strong></p>", unsafe_allow_html=True)
st.write("##")

# ==========================================
# EXECUTIVE SUMMARY STATS PANELS (COOL CARDS)
# ==========================================
tot_facilities = len(display_df)
tot_beds = int(display_df['Beds'].sum())
tot_cots = int(display_df['Cots'].sum())

def create_card(icon, title, value, border_color):
    return f"""
    <div style='
        padding: 25px 20px; 
        border-radius: 12px; 
        background-color: #ffffff; 
        box-shadow: 0 4px 10px rgba(0,0,0,0.08); 
        border-top: 6px solid {border_color};
        text-align: center;
    '>
        <p style='color: #666; font-size: 16px; margin: 0; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;'>
            {icon} {title}
        </p>
        <h2 style='color: #333; margin: 10px 0 0 0; font-size: 2.2rem;'>
            {value:,}
        </h2>
    </div>
    """

metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.markdown(create_card("🏥", "Facilities Count", tot_facilities, "#1E3D59"), unsafe_allow_html=True)
with metric_col2:
    st.markdown(create_card("🛏️", "Total Bed Capacity", tot_beds, "#17B890"), unsafe_allow_html=True)
with metric_col3:
    st.markdown(create_card("👶", "Total Cribs/Cots", tot_cots, "#FF6E40"), unsafe_allow_html=True)

st.write("---")

# ==========================================
# CUSTOM CSS FOR INJECTING TAB BOXES & MULTISELECT CLEANUP
# ==========================================
st.markdown("""
    <style>
        /* ------------------------------------ */
        /* MULTISELECT CHIPS CLEANUP            */
        /* ------------------------------------ */
        /* Remove red background from selected filter pills */
        span[data-baseweb="tag"] {
            background-color: transparent !important;
            border: none !important;
            padding: 0px 4px !important;
            box-shadow: none !important;
        }
        
        /* Reset text color to clean dark */
        span[data-baseweb="tag"] > span:first-child {
            color: #1E3D59 !important;
            font-weight: 500 !important;
        }
        
        /* Properly hide the × (close/delete) icon */
        span[data-baseweb="tag"] span[aria-hidden="true"],
        span[data-baseweb="tag"] span[role="presentation"] {
            display: none !important;
        }

        /* ------------------------------------ */
        /* TAB NAVIGATION BOXES                 */
        /* ------------------------------------ */
        div[data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 12px;
            background-color: transparent;
        }
        
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            background-color: #F4F6F9;
            border-radius: 10px !important;
            padding: 14px 24px !important;
            border: 1px solid #E0E0E0 !important;
            box-shadow: 0 2px 5px rgba(0,0,0,0.03);
            font-weight: 600 !important;
            color: #4A5568 !important;
            transition: all 0.2s ease-in-out;
            height: auto !important;
        }
        
        div[data-testid="stTabs"] button[data-baseweb="tab"]:hover {
            background-color: #EAECEF;
            border-color: #CBD5E1 !important;
            transform: translateY(-1px);
        }
        
        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
            background-color: #1E3D59 !important;
            color: #FFFFFF !important;
            border-color: #1E3D59 !important;
            box-shadow: 0 4px 8px rgba(30, 61, 89, 0.25);
        }
        
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background-color: transparent !important;
        }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# TABBED LAYOUT
# ==========================================
tab_overview, tab_directory, tab_map, tab_services, tab_trends = st.tabs(
    ["📊 Overview", "🏥 Facility Directory", "🗺️ Map View", "🛠️ Services & Specialties", "📈 Workload Trends"]
)

# ---------- OVERVIEW ----------
with tab_overview:
    layout_row1_col1, layout_row1_col2 = st.columns(2)

    with layout_row1_col1:
        st.markdown("#### Distribution Tiers (KEPH Structural Levels)")
        keph_metrics = display_df['Keph level'].value_counts().reset_index()
        keph_metrics.columns = ['KEPH Tier', 'Total Facilities']
        fig_keph_chart = px.bar(
            keph_metrics, x='Total Facilities', y='KEPH Tier', orientation='h',
            color_discrete_sequence=['#1E3D59'], text_auto=True
        )
        fig_keph_chart.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_keph_chart, use_container_width=True)

    with layout_row1_col2:
        st.markdown("#### Strategic Facility Ownership Categorization")
        ownership_metrics = display_df['Owner type'].value_counts().head(6).reset_index()
        ownership_metrics.columns = ['Ownership Category', 'Volume']
        fig_ownership_chart = px.pie(
            ownership_metrics, values='Volume', names='Ownership Category',
            color_discrete_sequence=['#1E3D59', '#17B890', '#FF6E40', '#FFC13B', '#D3D3D3'],
            hole=0.4
        )
        st.plotly_chart(fig_ownership_chart, use_container_width=True)

    layout_row2_col1, layout_row2_col2 = st.columns(2)
    with layout_row2_col1:
        st.markdown("#### Facility Type Breakdown")
        ftype_metrics = display_df['Facility type'].value_counts().head(10).reset_index()
        ftype_metrics.columns = ['Facility Type', 'Count']
        fig_ftype = px.bar(ftype_metrics, x='Count', y='Facility Type', orientation='h',
                            color_discrete_sequence=['#17B890'], text_auto=True)
        fig_ftype.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_ftype, use_container_width=True)

    with layout_row2_col2:
        st.markdown("#### Operation Status")
        op_metrics = display_df['Operation status'].value_counts().reset_index()
        op_metrics.columns = ['Status', 'Count']
        fig_op = px.pie(op_metrics, values='Count', names='Status',
                         color_discrete_sequence=['#1E3D59', '#FF6E40', '#D3D3D3'], hole=0.4)
        st.plotly_chart(fig_op, use_container_width=True)

# ---------- FACILITY DIRECTORY ----------
with tab_directory:
    st.markdown("#### Facility Directory — search and browse every field")
    search_term = st.text_input("Search by facility name, code, or sub-county")

    table_df = display_df.copy()
    if search_term:
        mask = (
            table_df['Name'].astype(str).str.contains(search_term, case=False, na=False)
            | table_df['Code'].astype(str).str.contains(search_term, case=False, na=False)
            | table_df['Sub county'].astype(str).str.contains(search_term, case=False, na=False)
        )
        table_df = table_df[mask]

    all_columns = table_df.columns.tolist()
    default_cols = ['Code', 'Name', 'County', 'Sub county', 'Facility type', 'Owner type',
                     'Keph level', 'Operation status', 'Beds', 'Cots']
    chosen_cols = st.multiselect("Columns to display", all_columns, default=default_cols)

    st.dataframe(table_df[chosen_cols] if chosen_cols else table_df, use_container_width=True, height=500)
    st.caption(f"{len(table_df):,} facilities match your filters/search.")

# ---------- MAP VIEW ----------
with tab_map:
    st.markdown("#### Geographic Distribution of Facilities")
    map_df = display_df.dropna(subset=['Lat', 'Long'])
    map_df = map_df[(map_df['Lat'].between(-5, 6)) & (map_df['Long'].between(33, 42))]

    if map_df.empty:
        st.info("No valid coordinates available for the current filter selection.")
    else:
        fig_map = px.scatter_mapbox(
            map_df, lat='Lat', lon='Long', hover_name='Name',
            hover_data=['County', 'Facility type', 'Owner type'],
            color='Keph level', zoom=5.2, height=600
        )
        fig_map.update_layout(mapbox_style="open-street-map", margin={"r": 0, "t": 0, "l": 0, "b": 0})
        st.plotly_chart(fig_map, use_container_width=True)
        st.caption(f"Plotting {len(map_df):,} facilities with valid coordinates.")

# ---------- SERVICES & SPECIALTIES ----------
with tab_services:
    st.markdown("#### Most Common Services, Infrastructure & Specialties")

    def top_values_from_multivalue_column(series, top_n=15):
        exploded = (
            series.dropna().astype(str)
            .str.split(r'[;,]')
            .explode()
            .str.strip()
        )
        exploded = exploded[exploded.ne('') & exploded.ne('nan')]
        counts = exploded.value_counts().head(top_n).reset_index()
        counts.columns = ['Value', 'Count']
        return counts

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Top Services Offered**")
        svc_counts = top_values_from_multivalue_column(display_df['Service_names'])
        if not svc_counts.empty:
            fig_svc = px.bar(svc_counts, x='Count', y='Value', orientation='h', color_discrete_sequence=['#1E3D59'])
            fig_svc.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_svc, use_container_width=True)
        else:
            st.info("No service data available for this selection.")

    with col_b:
        st.markdown("**Top Infrastructure Types**")
        infra_counts = top_values_from_multivalue_column(display_df['Infrastructure_names'])
        if not infra_counts.empty:
            fig_infra = px.bar(infra_counts, x='Count', y='Value', orientation='h', color_discrete_sequence=['#17B890'])
            fig_infra.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_infra, use_container_width=True)
        else:
            st.info("No infrastructure data available for this selection.")

    st.markdown("**Top Specialities**")
    spec_counts = top_values_from_multivalue_column(display_df['Speciality_names'])
    if not spec_counts.empty:
        fig_spec = px.bar(spec_counts, x='Value', y='Count', color_discrete_sequence=['#FF6E40'])
        st.plotly_chart(fig_spec, use_container_width=True)
    else:
        st.info("No speciality data available for this selection.")

# ---------- WORKLOAD TRENDS ----------
with tab_trends:
    st.markdown("#### 📈 Longitudinal Services Care Volume Trends (2022 - 2026)")

    evaluation_years = [2022, 2023, 2024, 2025, 2026]
    national_opd = [display_df[f'OPD_{yr}'].sum() for yr in evaluation_years]
    national_ipd = [display_df[f'IPD_{yr}'].sum() for yr in evaluation_years]
    national_mch = [display_df[f'MCH_CWC_{yr}'].sum() for yr in evaluation_years]
    national_fp = [display_df[f'FP_{yr}'].sum() for yr in evaluation_years]

    fig_timeline = go.Figure()
    fig_timeline.add_trace(go.Scatter(x=evaluation_years, y=national_opd, name="Outpatient Care (OPD)", line=dict(color='#1E3D59', width=3.5)))
    fig_timeline.add_trace(go.Scatter(x=evaluation_years, y=national_ipd, name="Inpatient Admissions (IPD)", line=dict(color='#17B890', width=3.5)))
    fig_timeline.add_trace(go.Scatter(x=evaluation_years, y=national_mch, name="Maternal Care (MCH)", line=dict(color='#FF6E40', width=3.5)))
    fig_timeline.add_trace(go.Scatter(x=evaluation_years, y=national_fp, name="Family Planning (FP)", line=dict(color='#FFC13B', width=3.5)))

    fig_timeline.update_layout(
        xaxis=dict(tickmode='array', tickvals=evaluation_years),
        plot_bgcolor='white', hovermode='x unified'
    )
    fig_timeline.update_yaxes(showgrid=True, gridcolor='#E8E8E8')
    st.plotly_chart(fig_timeline, use_container_width=True)

    st.markdown("##### Breakdown by County (current filter selection)")
    metric_choice = st.selectbox("Metric", ["OPD", "IPD", "MCH_CWC", "FP"])
    year_choice = st.selectbox("Year", evaluation_years, index=len(evaluation_years) - 1)
    col_name = f"{metric_choice}_{year_choice}"
    county_breakdown = display_df.groupby('County')[col_name].sum().sort_values(ascending=False).head(15).reset_index()
    fig_county = px.bar(county_breakdown, x=col_name, y='County', orientation='h', color_discrete_sequence=['#1E3D59'])
    fig_county.update_layout(yaxis={'categoryorder': 'total ascending'}, plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_county, use_container_width=True)