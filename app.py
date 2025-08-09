from fastapi import FastAPI, BackgroundTasks
from crawler import crawl_portal

app = FastAPI()

@app.get("/")
def home():
    return {"status": "Zoho Learn Ingest API running"}

@app.post("/ingest/")
async def ingest_portal(portal_url: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(crawl_portal, portal_url)
    return {"status": "started", "portal_url": portal_url}