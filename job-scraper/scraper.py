import time
import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# ====== DRIVER SETUP ======
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

# ====== CREATE OUTPUT FOLDER ======
os.makedirs("output", exist_ok=True)

# ====== TARGET WEBSITE ======
base_url = "https://internshala.com/jobs/page-{}"

all_jobs = []

# ====== LOOP THROUGH PAGES ======
for page in range(1, 4):
    print(f"Scraping Page {page}...")
    driver.get(base_url.format(page))
    time.sleep(3)

    # Scroll for dynamic loading
    for _ in range(2):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    # Parse HTML
    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Get job cards
    job_cards = soup.find_all("div", class_="individual_internship")
    print(f"Jobs found: {len(job_cards)}")

    for job in job_cards:
        try:
            title_tag = job.find("a", class_="job-title-href")
            title = title_tag.text.strip() if title_tag else "N/A"
        except:
            title = "N/A"

        try:
            company_tag = job.find("a", class_="link_display_like_text")
            company = company_tag.text.strip() if company_tag else "N/A"
        except:
            company = "N/A"

        try:
            location_tag = job.find("a", class_="location_link")
            location = location_tag.text.strip() if location_tag else "N/A"
        except:
            location = "N/A"

        skills = "N/A"

        # ====== SMART FILTERING ======
        search_text = (title + " " + company).lower()
        keywords = ["python", "data", "analyst", "backend"]

        if any(keyword in search_text for keyword in keywords):
            all_jobs.append({
                "Title": title,
                "Company": company,
                "Location": location,
                "Skills": skills
            })

# ====== CLOSE DRIVER ======
driver.quit()

# ====== CREATE DATAFRAME ======
df = pd.DataFrame(all_jobs)

# Remove invalid rows
df = df[(df["Title"] != "N/A") | (df["Company"] != "N/A")]

# Remove duplicates
df.drop_duplicates(inplace=True)

# ====== SAVE FILE ======
if df.empty:
    print("⚠️ No filtered data found — try adding more keywords")
else:
    df.to_csv("output/jobs.csv", index=False)
    print("✅ Filtered data saved in output/jobs.csv")