import trafilatura
from bs4 import BeautifulSoup

def extract_text(html, url=None):
    text = trafilatura.extract(html, favor_recall=True)
    soup = BeautifulSoup(html, "lxml")
    title = soup.find("title").text.strip() if soup.find("title") else None
    return text, {"title": title}
