# scraper_module.py

import time
import schedule
from threading import Thread
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


class ScraperModule:
    def __init__(self):
        # Setup Selenium driver (Headless Chrome)
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        service = Service()
        self.driver = webdriver.Chrome(service=service, options=chrome_options)

    def close(self):
        self.driver.quit()

    # ------------------- Use Case: Job Listings -------------------
    def scrape_jobs(self, job_title, location):
        url = f"https://www.indeed.com/jobs?q={job_title}&l={location}"
        self.driver.get(url)
        time.sleep(3)
        jobs = []
        cards = self.driver.find_elements(By.CLASS_NAME, "job_seen_beacon")
        for card in cards[:5]:  # limit to 5 results for demo
            title = card.text.split("\n")[0]
            jobs.append({"title": title})
        return jobs

    # ------------------- Use Case: E-commerce -------------------
    def scrape_ecommerce(self, product_name):
        url = f"https://www.amazon.com/s?k={product_name}"
        self.driver.get(url)
        time.sleep(3)
        products = []
        items = self.driver.find_elements(By.CLASS_NAME, "s-title-instructions-style")
        for item in items[:5]:
            products.append({"name": item.text})
        return products

    # ------------------- Use Case: News -------------------
    def scrape_news(self, keyword):
        url = f"https://news.google.com/search?q={keyword}"
        self.driver.get(url)
        time.sleep(3)
        news = []
        articles = self.driver.find_elements(By.TAG_NAME, "article")
        for article in articles[:5]:
            news.append({"headline": article.text})
        return news

    # ------------------- Use Case: Leads -------------------
    def scrape_leads(self, industry, location):
        url = f"https://www.justdial.com/{location}/{industry}"
        self.driver.get(url)
        time.sleep(3)
        leads = []
        businesses = self.driver.find_elements(By.CLASS_NAME, "lng_cont_name")
        for biz in businesses[:5]:
            leads.append({"business": biz.text})
        return leads

    # ------------------- Use Case: Product Aggregator -------------------
    def scrape_products(self, keyword):
        url = f"https://www.flipkart.com/search?q={keyword}"
        self.driver.get(url)
        time.sleep(3)
        products = []
        items = self.driver.find_elements(By.CLASS_NAME, "_4rR01T")
        for item in items[:5]:
            products.append({"name": item.text})
        return products

    # ------------------- Dispatcher -------------------
    def run_use_case(self, use_case, params):
        if use_case == "jobs":
            return self.scrape_jobs(params["job_title"], params["location"])
        elif use_case == "ecommerce":
            return self.scrape_ecommerce(params["product_name"])
        elif use_case == "news":
            return self.scrape_news(params["keyword"])
        elif use_case == "leads":
            return self.scrape_leads(params["industry"], params["location"])
        elif use_case == "products":
            return self.scrape_products(params["keyword"])
        else:
            raise ValueError("Invalid use case")


# ------------------- Scheduler -------------------

def run_scheduler():
    while True:
        schedule.run_pending()
        time.sleep(1)


def schedule_job(use_case, params, frequency="daily", time_str="09:00"):
    """
    frequency: daily, weekly
    time_str: "HH:MM" (24hr format)
    """
    def job():
        sm = ScraperModule()
        results = sm.run_use_case(use_case, params)
        sm.close()
        print(f"[{use_case.upper()}] Results:", results)

    if frequency == "daily":
        schedule.every().day.at(time_str).do(job)
    elif frequency == "weekly":
        schedule.every().monday.at(time_str).do(job)

    # Background thread for scheduler
    scheduler_thread = Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    print(f"✅ Scheduled {use_case} scraper ({frequency}) at {time_str}")
