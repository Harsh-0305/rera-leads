import sqlite3
import pandas as pd
import streamlit as st

# 1. Page Configuration
st.set_page_config(
    page_title="Assam RERA Lead Intel",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 2. Subtle Custom CSS for a cleaner SaaS look
st.markdown("""
    <style>
        /* Reduce default empty whitespace at the top */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        /* Hide default Streamlit footer */
        footer {visibility: hidden;}
        /* Style the lead cards */
        .lead-badge {
            display: inline-block;
            padding: 2px 8px;
            font-size: 0.78rem;
            font-weight: 600;
            border-radius: 12px;
            background-color: #e8f0fe;
            color: #1967d2;
            margin-right: 6px;
        }
        .date-badge {
            display: inline-block;
            padding: 2px 8px;
            font-size: 0.78rem;
            font-weight: 500;
            border-radius: 12px;
            background-color: #f1f3f4;
            color: #3c4043;
        }
    </style>
""", unsafe_allow_html=True)

# 3. Load Data
@st.cache_data
def load_data():
    conn = sqlite3.connect("rera_leads.db")
    df = pd.read_sql_query("SELECT * FROM projects", conn)
    conn.close()
    df["completion_year"] = pd.to_datetime(
        df["completion_date"], format="%d-%m-%Y", errors="coerce"
    ).dt.year
    return df

df = load_data()

# 4. Header Section
st.title("🏗️ Assam RERA Lead Intelligence")
st.markdown(
    "Discover active construction projects across Assam with **direct site-office contact details**—no manual PDF digging required."
)

# 5. Inline Filter Bar (Visible immediately on both Desktop & Mobile)
with st.container(border=True):
    f_col1, f_col2, f_col3 = st.columns([2.5, 1.5, 1.2])
    with f_col1:
        search_query = st.text_input(
            "🔍 Search Locality, Project, or Promoter",
            placeholder="e.g., Sixmile, Beltola, Jalukbari, Palm Green...",
        )
    with f_col2:
        districts = ["All Districts"] + sorted(df["district"].dropna().unique().tolist())
        selected_district = st.selectbox("📍 District", districts)
    with f_col3:
        st.write("")  # Vertical alignment spacer
        active_only = st.toggle("Active Only (2026+)", value=True)

# 6. Apply Filters
filtered_df = df.copy()

if active_only:
    filtered_df = filtered_df[filtered_df["completion_year"] >= 2026]

if selected_district != "All Districts":
    filtered_df = filtered_df[filtered_df["district"] == selected_district]

if search_query:
    mask = (
        filtered_df["project_name"].str.contains(search_query, case=False, na=False)
        | filtered_df["address"].str.contains(search_query, case=False, na=False)
        | filtered_df["promoter"].str.contains(search_query, case=False, na=False)
    )
    filtered_df = filtered_df[mask]

# 7. KPI Summary Cards
k_col1, k_col2, k_col3 = st.columns(3)
with k_col1:
    with st.container(border=True):
        st.metric("Matching Projects", len(filtered_df))
with k_col2:
    with st.container(border=True):
        verified_count = (
            (filtered_df["site_phone"] != "Not Listed")
            & (filtered_df["site_phone"] != "Error")
        ).sum()
        st.metric("Verified Site Contacts", verified_count)
with k_col3:
    with st.container(border=True):
        st.metric("Districts Covered", filtered_df["district"].nunique())

st.write("")

# 8. View Switcher + Top Export Button
display_cols = [
    "project_name", "promoter", "address", "district",
    "site_contact_name", "site_designation", "site_phone",
    "reg_date", "completion_date", "pdf_url"
]

bar_col1, bar_col2 = st.columns([3, 1])
with bar_col1:
    view_mode = st.radio(
        "Display Mode",
        ["📋 Table View", "📱 Card View (Mobile Friendly)"],
        horizontal=True,
        label_visibility="collapsed",
    )
with bar_col2:
    csv_data = filtered_df[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export CSV",
        data=csv_data,
        file_name="assam_rera_leads.csv",
        mime="text/csv",
        use_container_width=True,
        type="primary",
    )

# 9. Render Results
if filtered_df.empty:
    st.info("No projects match your current filters. Try clearing the search box or switching districts.")

elif view_mode == "📋 Table View":
    st.dataframe(
        filtered_df[display_cols],
        use_container_width=True,
        hide_index=True,
        height=550,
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
            "completion_date": "Completion",
        },
    )

else:
    # Card View: 2 cards per row on desktop, auto-stacks to 1 per row on mobile
    cards_to_show = filtered_df.head(50)
    if len(filtered_df) > 50:
        st.caption(f"Showing top 50 of {len(filtered_df)} projects in Card View. Use search or Export CSV for the full list.")

    cols = st.columns(2)
    for idx, (_, row) in enumerate(cards_to_show.iterrows()):
        with cols[idx % 2]:
            with st.container(border=True):
                st.markdown(f"### {row['project_name']}")
                st.markdown(
                    f"<span class='lead-badge'>{row['district']}</span>"
                    f"<span class='date-badge'>Completes: {row['completion_date']}</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Promoter:** {row['promoter']}")
                st.markdown(f"**Site:** {row['address']}")
                st.divider()
                st.markdown(
                    f"👤 **{row['site_contact_name']}** ({row['site_designation']})  \n"
                    f"📞 **{row['site_phone']}**"
                )

                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if row["site_phone"] not in ("Not Listed", "Error", ""):
                        st.link_button(
                            "📞 Call Site",
                            f"tel:+91{row['site_phone']}",
                            use_container_width=True,
                        )
                with btn_col2:
                    if row["pdf_url"]:
                        st.link_button(
                            "📄 RERA PDF",
                            row["pdf_url"],
                            use_container_width=True,
                        )