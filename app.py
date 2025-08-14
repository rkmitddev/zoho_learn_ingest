from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from crawler import crawl_portal

app = FastAPI()

class IngestRequest(BaseModel):
    portal_url: str

@app.get("/")
def home():
    return {"status": "Zoho Learn Ingest API running"}

@app.post("/ingest/")
async def ingest_portal(req: IngestRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(crawl_portal, req.portal_url)
    return {"status": "started", "portal_url": req.portal_url}