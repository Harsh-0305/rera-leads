import sqlite3
import pandas as pd
import streamlit as st

# 1. Configure the webpage title and wide layout
st.set_page_config(page_title="Assam RERA Lead Intel", layout="wide")
st.title("🏗️ Assam RERA Lead Intelligence")
st.caption("Active real estate projects with direct site-office contact details.")

# 2. Load data from your SQLite database
@st.cache_data
def load_data():
    conn = sqlite3.connect("rera_leads.db")
    df = pd.read_sql_query("SELECT * FROM projects", conn)
    conn.close()
    # Extract the 4-digit completion year for easy filtering
    df["completion_year"] = pd.to_datetime(
        df["completion_date"], format="%d-%m-%Y", errors="coerce"
    ).dt.year
    return df

df = load_data()

# 3. Build the left sidebar filters
st.sidebar.header("Filter Leads")

active_only = st.sidebar.checkbox("Active Projects Only (Completing 2026+)", value=True)

districts = ["All"] + sorted(df["district"].dropna().unique().tolist())
selected_district = st.sidebar.selectbox("District", districts)

search_query = st.sidebar.text_input("Search Locality, Project, or Promoter", "")

# 4. Apply the filters to the data
filtered_df = df.copy()

if active_only:
    filtered_df = filtered_df[filtered_df["completion_year"] >= 2026]

if selected_district != "All":
    filtered_df = filtered_df[filtered_df["district"] == selected_district]

if search_query:
    mask = (
        filtered_df["project_name"].str.contains(search_query, case=False, na=False)
        | filtered_df["address"].str.contains(search_query, case=False, na=False)
        | filtered_df["promoter"].str.contains(search_query, case=False, na=False)
    )
    filtered_df = filtered_df[mask]

# 5. Show top KPI metrics
col1, col2, col3 = st.columns(3)
col1.metric("Matching Projects", len(filtered_df))
col2.metric(
    "Verified Site Contacts",
    (filtered_df["site_phone"] != "Not Listed").sum(),
)
col3.metric("Districts Covered", filtered_df["district"].nunique())

# 6. Display the interactive table
display_cols = [
    "project_name", "promoter", "address", "district",
    "site_contact_name", "site_designation", "site_phone",
    "reg_date", "completion_date", "pdf_url"
]

st.dataframe(
    filtered_df[display_cols],
    use_container_width=True,
    hide_index=True,
    column_config={
        "pdf_url": st.column_config.LinkColumn("RERA PDF", display_text="Open PDF"),
        "project_name": "Project",
        "promoter": "Promoter",
        "address": "Site Address",
        "district": "District",
        "site_contact_name": "Site Contact",
        "site_designation": "Role",
        "site_phone": "Site Mobile",
        "reg_date": "Reg. Date",
        "completion_date": "Completion Date",
    },
)

# 7. Add 1-Click CSV Export button
csv_data = filtered_df[display_cols].to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Export Filtered Leads to CSV",
    data=csv_data,
    file_name="assam_rera_leads.csv",
    mime="text/csv",
)