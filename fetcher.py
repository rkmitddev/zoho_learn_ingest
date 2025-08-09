import requests
from playwright.sync_api import sync_playwright
import re

HEADERS = {"User-Agent": "zoho-sitemap-crawler/1.0 (+contact@example.com)"}

def is_dynamic_content(html):
    return len(html) < 2000 or re.search(r'loading|spinner|data-reactroot', html, re.I)

def fetch_article_html(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        html = r.text
        if not is_dynamic_content(html):
            return html
    except:
        pass

    # Playwright fallback
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=30000)
            page.wait_for_selector("article", timeout=5000)
            html = page.content()
            browser.close()
            return html
    except:
        return None
