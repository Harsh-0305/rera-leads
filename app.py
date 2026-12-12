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

# 2. Custom CSS (warm-stone + acid-lime minimalist SaaS UI)
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: #F6F6F3;
            color: #141413;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }
        header[data-testid="stHeader"] {background-color: #F6F6F3;}
        footer {visibility: hidden;}

        /* Primary Button -> Acid Lime (#D6F36B) */
        div.stDownloadButton > button[kind="primary"] {
            background-color: #D6F36B;
            color: #141413;
            border: 1px solid #C5E456;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.45rem 1.1rem;
            transition: all 0.15s ease;
        }
        div.stDownloadButton > button[kind="primary"]:hover {
            background-color: #C9E955;
            border-color: #B4D442;
            color: #141413;
        }

        /* Crisp white inputs */
        /* Filter container card */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid #EAEAE5 !important;
            border-radius: 16px !important;
        }

        /* Search bar wrapper & input */
        div[data-baseweb="input"] {
            background-color: #F6F6F3 !important;
            border: 1px solid #E5E5E0 !important;
            border-radius: 10px !important;
        }
        div[data-baseweb="input"]:focus-within {
            border-color: #141413 !important;
            background-color: #FFFFFF !important;
        }
        div[data-baseweb="input"] input {
            background-color: transparent !important;
            color: #141413 !important;
            font-size: 0.88rem !important;
        }
        div[data-baseweb="input"] input::placeholder {
            color: #8A8A84 !important;
        }

        /* Dropdown box & popup menu */
        div[data-baseweb="select"] > div {
            background-color: #F6F6F3 !important;
            border: 1px solid #E5E5E0 !important;
            border-radius: 10px !important;
            color: #141413 !important;
            font-size: 0.88rem !important;
        }
        div[data-baseweb="select"] svg {
            fill: #555550 !important;
        }
        ul[data-baseweb="menu"] {
            background-color: #FFFFFF !important;
            border: 1px solid #EAEAE5 !important;
            border-radius: 10px !important;
        }
        ul[data-baseweb="menu"] li {
            color: #141413 !important;
            font-size: 0.88rem !important;
        }
        ul[data-baseweb="menu"] li:hover {
            background-color: #F6F6F3 !important;
        }

        /* Left Hero Card with soft lime radial glow */
        .hero-card {
            background: radial-gradient(circle at 95% 45%, rgba(214, 243, 107, 0.38) 0%, #FFFFFF 65%);
            border: 1px solid #EAEAE5;
            border-radius: 16px;
            padding: 22px;
            margin-top: 14px;
            margin-bottom: 14px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
        }
        .hero-label {
            font-size: 0.8rem;
            color: #8A8A84;
            font-weight: 500;
            margin-bottom: 4px;
        }
        .hero-title {
            font-size: 1.25rem;
            font-weight: 600;
            color: #141413;
            margin-bottom: 14px;
        }
        .hero-pct {
            font-size: 1.45rem;
            font-weight: 700;
            color: #141413;
            margin-bottom: 8px;
        }
        .progress-track {
            width: 100%;
            height: 6px;
            background-color: #EAEAE5;
            border-radius: 99px;
            overflow: hidden;
            margin-bottom: 12px;
        }
        .progress-fill {
            height: 100%;
            background-color: #7FA832;
            border-radius: 99px;
        }
        .pill-lime {
            display: inline-block;
            background-color: #D6F36B;
            color: #141413;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 5px 12px;
            border-radius: 8px;
            margin-right: 6px;
        }
        .pill-subtle {
            display: inline-block;
            background-color: #F2F2EE;
            color: #141413;
            font-size: 0.78rem;
            font-weight: 500;
            padding: 5px 12px;
            border-radius: 8px;
        }

        /* Left Stacked Mini-Cards */
        .mini-card {
            background-color: #FFFFFF;
            border: 1px solid #EAEAE5;
            border-radius: 14px;
            padding: 14px 18px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .mini-title {
            font-size: 0.9rem;
            font-weight: 600;
            color: #141413;
        }
        .mini-sub {
            font-size: 0.78rem;
            color: #8A8A84;
            margin-top: 2px;
        }
        .mini-badge {
            background-color: #F4F4F0;
            color: #141413;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 8px;
        }

        /* Right Workspace KPI Numbers */
        .kpi-row {
            display: flex;
            justify-content: flex-end;
            gap: 28px;
            padding-top: 4px;
        }
        .kpi-item {
            text-align: right;
        }
        .kpi-label {
            font-size: 0.78rem;
            color: #8A8A84;
            font-weight: 500;
        }
        .kpi-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #141413;
        }
        .kpi-sub {
            font-size: 0.85rem;
            color: #8A8A84;
            font-weight: 400;
        }

        /* Lead Card */
        .lead-card {
            background-color: #FFFFFF;
            border: 1px solid #EAEAE5;
            border-radius: 16px;
            padding: 18px 20px;
            margin-bottom: 14px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.015);
        }
        .lead-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 8px;
            margin-bottom: 10px;
        }
        .lead-name {
            font-size: 0.98rem;
            font-weight: 700;
            color: #141413;
            line-height: 1.3;
        }
        .lead-meta {
            font-size: 0.75rem;
            color: #8A8A84;
            white-space: nowrap;
        }
        .lead-body {
            font-size: 0.84rem;
            color: #555550;
            line-height: 1.5;
            margin-bottom: 14px;
        }
        .contact-highlight {
            background-color: #DDF57A;
            border-radius: 10px;
            padding: 10px 12px;
            margin-bottom: 12px;
            font-size: 0.84rem;
            color: #141413;
            line-height: 1.45;
        }
        .btn-outline {
            display: inline-block;
            background-color: #FFFFFF;
            color: #141413 !important;
            border: 1px solid #DCDCD6;
            text-decoration: none !important;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 6px 14px;
            border-radius: 99px;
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

display_cols = [
    "project_name", "promoter", "address", "district",
    "site_contact_name", "site_designation", "site_phone",
    "reg_date", "completion_date", "pdf_url"
]

# 4. Top Bar (Title left, Acid-Lime Export button right)
top_left, top_right = st.columns([4, 1])
with top_left:
    st.markdown("<h2 style='margin:0; font-weight:700; letter-spacing:-0.02em;'>Assam RERA Leads</h2>", unsafe_allow_html=True)
with top_right:
    export_slot = st.empty()

st.markdown("<hr style='margin: 12px 0 24px 0; border:none; border-top:1px solid #E5E5E0;'>", unsafe_allow_html=True)

# 5. Two-Column Asymmetric Layout (Left Filters & Summary | Right Card Grid)
left_col, right_col = st.columns([1, 2.35], gap="large")

# --- LEFT COLUMN: Search, Filters, Hero Coverage Card, Top Districts ---
with left_col:
    with st.container(border=True):
        st.markdown("<div style='font-size:0.85rem; font-weight:600; margin-bottom:8px;'>Filter Leads</div>", unsafe_allow_html=True)
        search_query = st.text_input(
            "Search",
            placeholder="🔍 Locality, project, or promoter...",
            label_visibility="collapsed",
        )
        districts = ["All Districts"] + sorted(df["district"].dropna().unique().tolist())
        selected_district = st.selectbox("District", districts, label_visibility="collapsed")
        active_only = st.toggle("Active Projects Only (2026+)", value=True)

    # Apply Filters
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

    total_matching = len(filtered_df)
    verified_contacts = int(
        ((filtered_df["site_phone"] != "Not Listed") & (filtered_df["site_phone"] != "Error")).sum()
    )
    coverage_pct = round((verified_contacts / total_matching) * 100, 1) if total_matching > 0 else 0.0

    # Populate Top-Right Lime Export Button
    csv_data = filtered_df[display_cols].to_csv(index=False).encode("utf-8")
    export_slot.download_button(
        label="+ Export CSV",
        data=csv_data,
        file_name="assam_rera_leads.csv",
        mime="text/csv",
        type="primary",
        use_container_width=True,
    )

    # Hero Coverage Card
    st.markdown(f"""
        <div class="hero-card">
            <div class="hero-label">Data Health</div>
            <div class="hero-title">Site Contact Coverage</div>
            <div class="hero-pct">{coverage_pct}%</div>
            <div class="progress-track">
                <div class="progress-fill" style="width: {coverage_pct}%;"></div>
            </div>
            <div class="hero-label" style="margin-bottom:14px;">
                Direct mobile numbers extracted from RERA Form-A PDFs
            </div>
            <div>
                <span class="pill-lime">All Active Leads</span>
                <span class="pill-subtle">{filtered_df['district'].nunique()} Districts</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Stacked District Mini-Cards
    top_districts = filtered_df["district"].value_counts().head(5)
    for dist_name, count in top_districts.items():
        st.markdown(f"""
            <div class="mini-card">
                <div>
                    <div class="mini-title">{dist_name}</div>
                    <div class="mini-sub">{count} active projects</div>
                </div>
                <div class="mini-badge">RERA</div>
            </div>
        """, unsafe_allow_html=True)

# --- RIGHT COLUMN: Header, KPIs, and 2-Column Card Grid ---
with right_col:
    hdr_left, hdr_right = st.columns([1.4, 1])
    with hdr_left:
        st.markdown("<h3 style='margin:0; font-weight:700;'>Active Projects</h3>", unsafe_allow_html=True)
        st.markdown("<div style='font-size:0.85rem; color:#8A8A84; margin-bottom:18px;'>Verified site-office contacts extracted from Assam RERA filings</div>", unsafe_allow_html=True)
    with hdr_right:
        st.markdown(f"""
            <div class="kpi-row">
                <div class="kpi-item">
                    <div class="kpi-label">Projects</div>
                    <div class="kpi-value">{total_matching:,}</div>
                </div>
                <div class="kpi-item">
                    <div class="kpi-label">Site Contacts</div>
                    <div class="kpi-value">{verified_contacts:,} <span class="kpi-sub">of {total_matching:,}</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    if filtered_df.empty:
        st.info("No projects match your filters. Try clearing the search box.")
    else:
        cards_df = filtered_df.head(40)
        if len(filtered_df) > 40:
            st.caption(f"Showing top 40 of {len(filtered_df)} projects. Use Search or '+ Export CSV' for the full list.")

        c_cols = st.columns(2, gap="medium")
        for idx, (_, row) in enumerate(cards_df.iterrows()):
            pdf_btn = (
                f'<a class="btn-outline" href="{row["pdf_url"]}" target="_blank">RERA PDF ↗</a>'
                if row["pdf_url"] else ""
            )
            with c_cols[idx % 2]:
                st.markdown(f"""
                    <div class="lead-card">
                        <div class="lead-header">
                            <div class="lead-name">{row['project_name']}</div>
                            <div class="lead-meta">Comp: {row['completion_date']}</div>
                        </div>
                        <div class="lead-body">
                            <strong>{row['promoter']}</strong><br>
                            {row['address']}
                        </div>
                        <div class="contact-highlight">
                            <strong>{row['site_contact_name']}</strong> · {row['site_designation']}<br>
                            📞 <strong>{row['site_phone']}</strong>
                        </div>
                        <div>
                            {pdf_btn}
                        </div>
                    </div>
                """, unsafe_allow_html=True)