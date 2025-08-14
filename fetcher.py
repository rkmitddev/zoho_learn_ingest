from playwright.sync_api import sync_playwright
import time

HEADERS = {"User-Agent": "zoho-sitemap-crawler/1.0 (+contact@example.com)"}

def wait_for_content_load(page, url):
    """Wait for content to be fully loaded with multiple strategies"""
    try:
        # Wait for network to be idle (no requests for 500ms)
        page.wait_for_load_state("networkidle", timeout=10000)
        
        # Wait for common content selectors
        content_selectors = [
            "article", "main", ".content", ".article-content", 
            ".post-content", ".entry-content", ".text-content",
            "[role='main']", ".main-content"
        ]
        
        for selector in content_selectors:
            try:
                page.wait_for_selector(selector, timeout=3000)
                # Check if the content has actual text
                element = page.query_selector(selector)
                if element and len(element.inner_text().strip()) > 100:
                    return True
            except:
                continue
        
        # If no specific selector found, wait for body to have substantial content
        body_text = page.query_selector("body")
        if body_text and len(body_text.inner_text().strip()) > 500:
            return True
            
        # Additional wait for any dynamic content
        time.sleep(2)
        return True
        
    except Exception as e:
        print(f"Warning: Content wait strategy failed for {url}: {e}")
        return False

def fetch_article_html(url):
    """Enhanced fetcher with better dynamic content handling"""
    print(f"Fetching: {url}")
    
    # Always use Playwright for robustness
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-gpu',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            
            page = browser.new_page()
            
            # Set viewport and user agent
            page.set_viewport_size({"width": 1920, "height": 1080})
            page.set_extra_http_headers(HEADERS)
            
            # Navigate to the page
            print(f"Loading page with Playwright: {url}")
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            
            # Wait for content to load
            if wait_for_content_load(page, url):
                # Get the final HTML content
                html = page.content()
                browser.close()
                
                # Verify we got substantial content
                if len(html) > 1000: # Reduced threshold
                    print(f"Dynamic content fetched successfully: {url}")
                    return html
                else:
                    print(f"Warning: Content still seems short after Playwright: {url}")
                    return html
            else:
                print(f"Failed to wait for content: {url}")
                browser.close()
                return None
                
    except Exception as e:
        print(f"Playwright failed for {url}: {e}")
        return None
    
    return None
