import trafilatura
from bs4 import BeautifulSoup
import re

def extract_text(html, url=None):
    """Enhanced text extraction with better content processing"""
    print(f"Extracting text from: {url}")
    
    # Try trafilatura first (best for article content)
    text = trafilatura.extract(html, favor_recall=True, include_comments=False, include_tables=True)
    
    # Fallback to BeautifulSoup if trafilatura fails
    if not text or len(text.strip()) < 100:
        print(f"Trafilatura extraction failed, trying BeautifulSoup: {url}")
        soup = BeautifulSoup(html, "lxml")
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Try to find main content areas
        content_selectors = [
            "article", "main", ".content", ".article-content", 
            ".post-content", ".entry-content", ".text-content",
            "[role='main']", ".main-content", ".body-content"
        ]
        
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content and len(content.get_text().strip()) > 100:
                text = content.get_text()
                break
        
        # If still no content, use body text
        if not text or len(text.strip()) < 100:
            text = soup.get_text()
    
    # Clean up the extracted text
    if text:
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove common web artifacts
        text = re.sub(r'Cookie Policy|Privacy Policy|Terms of Service|Loading\.\.\.', '', text, flags=re.I)
        text = re.sub(r'^\s*[^\w]*\s*$', '', text, flags=re.M)  # Remove empty lines
        text = re.sub(r'\n\s*\n', '\n', text)  # Remove multiple newlines
        
        print(f"Extracted {len(text)} characters from: {url}")
    else:
        print(f"No text extracted from: {url}")
    
    # Extract metadata
    soup = BeautifulSoup(html, "lxml")
    title = None
    
    # Try multiple title sources
    title_selectors = ["title", "h1", ".title", ".article-title", ".post-title"]
    for selector in title_selectors:
        title_elem = soup.select_one(selector)
        if title_elem and title_elem.get_text().strip():
            title = title_elem.get_text().strip()
            break
    
    # Clean title
    if title:
        title = re.sub(r'\s+', ' ', title.strip())
        # Remove common suffixes
        title = re.sub(r'\s*[-|]\s*[^|]*$', '', title)
    
    return text, {"title": title, "content_length": len(text) if text else 0}
