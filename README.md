# Zoho Learn Ingestion + Embedding Builder

## Run locally
```bash
pip install -r requirements.txt
python -m playwright install chromium
uvicorn app:app --reload

## Trigger ingestion
curl -X POST "http://localhost:8000/ingest/" -H "Content-Type: application/json" -d '{"portal_url": "https://englishbooks.rkmm.org/sitemap.xml"}'