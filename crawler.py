import requests
import xml.etree.ElementTree as ET
from urllib.parse import urlparse
import time
import hashlib
from fetcher import fetch_article_html
from extractor import extract_text
from chunker import chunk_text
from embedder import embed_and_store

HEADERS = {"User-Agent": "zoho-sitemap-crawler/1.0 (+contact@example.com)"}
RATE_LIMIT = 1.0

def get_sitemap_urls(sitemap_url):
    r = requests.get(sitemap_url.strip(), headers=HEADERS, timeout=20)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    if root.tag.endswith('sitemapindex'):
        return {"type": "index", "items": [s.find('s:loc', ns).text.strip() for s in root.findall('s:sitemap', ns)]}

    elif root.tag.endswith('urlset'):
        return {
            "type": "urlset",
            "items": [{"loc": u.find('s:loc', ns).text.strip(), "lastmod": (u.find('s:lastmod', ns).text.strip() if u.find('s:lastmod', ns) is not None else None)} for u in root.findall('s:url', ns)]
        }

    return {"type": "unknown", "items": []}

def extract_manual_name(url):
    # URL pattern: /s/<portal_short>/m/<manual-slug>/a/<article-slug>
    parts = urlparse(url).path.strip("/").split("/")
    try:
        m_index = parts.index("m")
        return parts[m_index+1]
    except ValueError:
        return None

def crawl_portal(portal_sitemap_url):
    print(f"Starting crawl: {portal_sitemap_url}")
    pending = [portal_sitemap_url]
    seen = set()

    while pending:
        sm = pending.pop(0)
        if sm in seen: continue
        seen.add(sm)

        try:
            res = get_sitemap_urls(sm)
        except Exception as e:
            print(f"Failed to fetch sitemap {sm}: {e}")
            continue

        if res["type"] == "index":
            pending.extend([s for s in res["items"] if s not in seen])

        elif res["type"] == "urlset":
            manual_name = extract_manual_name(sm)
            for item in res["items"]:
                url = item["loc"]
                time.sleep(RATE_LIMIT)

                html = fetch_article_html(url)
                if not html:
                    print(f"No HTML for {url}")
                    continue

                text, meta = extract_text(html, url)
                if not text or len(text) < 50:
                    print(f"Empty article: {url}")
                    continue

                chunks = chunk_text(text, max_chars=1200, overlap=200)
                content_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()

                metadatas = [{
                    "source_url": url,
                    "manual_name": manual_name,
                    "title": meta.get("title"),
                    "chunk_index": i
                } for i, _ in enumerate(chunks)]

                ids = [f"{content_hash}-{i}" for i in range(len(chunks))]
                embed_and_store(ids, chunks, metadatas)
