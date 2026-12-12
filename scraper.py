import re
import csv
import time
import sqlite3
import requests
import urllib3
from datetime import datetime
from bs4 import BeautifulSoup
import pymupdf

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

LIST_URL = "https://rera.assam.gov.in/admincontrol/registered_projects/1"
HEADERS = {"User-Agent": "Mozilla/5.0"}

# 1. Connect to SQLite database
conn = sqlite3.connect("rera_leads.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        reg_no TEXT PRIMARY KEY,
        project_name TEXT,
        promoter TEXT,
        address TEXT,
        district TEXT,
        reg_date TEXT,
        completion_date TEXT,
        site_contact_name TEXT,
        site_designation TEXT,
        site_phone TEXT,
        pdf_url TEXT
    )
""")
conn.commit()

# 2. Load already-scraped registration numbers so we don't repeat work
cursor.execute("SELECT reg_no FROM projects")
existing_reg_nos = {row[0] for row in cursor.fetchall()}
print(f"Already in database: {len(existing_reg_nos)} projects.")


def is_active_project(completion_date_str):
    """Returns True if completion year is 2026 or later."""
    try:
        dt = datetime.strptime(completion_date_str.strip(), "%d-%m-%Y")
        return dt.year >= 2026
    except ValueError:
        return False


def extract_site_contact(pdf_url):
    """Downloads a PDF and extracts site contact details from pages 1-15."""
    try:
        resp = requests.get(pdf_url, headers=HEADERS, verify=False, timeout=20)
        doc = pymupdf.open(stream=resp.content, filetype="pdf")

        pages_text = []
        for i in range(min(15, len(doc))):
            pages_text.append(" ".join(doc[i].get_text().split()))
        full_text = " ".join(pages_text)

        name, designation, phone = "Not Listed", "Not Listed", "Not Listed"

        match_section = re.search(
            r"Contact person at the site office:(.*)", full_text, re.IGNORECASE
        )
        if match_section:
            section = match_section.group(1)[:400]

            name_match = re.search(r"Name\s+(.*?)\s+Designation", section, re.IGNORECASE)
            if name_match and name_match.group(1).strip():
                name = name_match.group(1).strip()

            desig_match = re.search(r"Designation\s+(.*?)\s+Phone", section, re.IGNORECASE)
            if desig_match and desig_match.group(1).strip():
                designation = desig_match.group(1).strip()

            phone_match = re.search(r"\b[6-9]\d{9}\b", section)
            if phone_match:
                phone = phone_match.group(0)

        return name, designation, phone
    except Exception as e:
        print(f"   [Error reading PDF]: {e}")
        return "Error", "Error", "Error"


# 3. Fetch the main Assam RERA table
print("Fetching Assam RERA project list...")
resp = requests.get(LIST_URL, headers=HEADERS, verify=False, timeout=20)
soup = BeautifulSoup(resp.text, "html.parser")

new_saved = 0
MAX_NEW_PROJECTS = 100  # Pull 100 new active projects

for row in soup.select("table tr"):
    cols = [c.get_text(strip=True) for c in row.find_all("td")]
    if len(cols) < 14:
        continue

    reg_no = cols[1]
    completion_date = cols[13]

    # Skip if already in DB, already completed, or older than 2026
    if reg_no in existing_reg_nos:
        continue
    if "Completion Certificate" in cols[8]:
        continue
    if not is_active_project(completion_date):
        continue

    project_name = cols[2]
    promoter = cols[3]
    address = cols[4]
    district = cols[5]
    reg_date = cols[12]

    links = [a["href"] for a in row.find_all("a", href=True)]
    pdf_url = links[0] if links else ""

    print(f"[{new_saved + 1}/{MAX_NEW_PROJECTS}] {project_name} ({district}) | Comp: {completion_date}")
    site_name, site_desig, site_phone = extract_site_contact(pdf_url)

    cursor.execute("""
        INSERT OR REPLACE INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        reg_no, project_name, promoter, address, district,
        reg_date, completion_date, site_name, site_desig, site_phone, pdf_url
    ))
    conn.commit()

    new_saved += 1
    if new_saved >= MAX_NEW_PROJECTS:
        break
    time.sleep(0.3)

# 4. Refresh the CSV backup
cursor.execute("SELECT * FROM projects")
all_rows = cursor.fetchall()
col_names = [desc[0] for desc in cursor.description]

with open("leads_preview.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(col_names)
    writer.writerows(all_rows)

conn.close()
print(f"\nDone! Added {new_saved} new active projects. Total in database: {len(all_rows)}.")