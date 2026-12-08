# PageScope Python scraper service

This is the Python service that runs the original `facebook-scraper` library for the PageScope mobile app.

## What it does

- Accepts a public Facebook page name or URL.
- Collects up to 50 recent public posts.
- Returns post text, timestamp, post URL, image URL and available engagement counts.
- Protects the scrape endpoint with a bearer API key.

It does not request Facebook passwords, accept login cookies, access private groups, or bypass privacy controls. Facebook may change its pages or block automated requests; collection is best-effort and must comply with Facebook's terms and applicable law.

## Deploy on Render

1. Put this folder in a GitHub repository.
2. In Render, choose **New → Blueprint** and connect that repository.
3. Render reads `render.yaml`, installs the dependencies and creates `PAGESCOPE_API_KEY`.
4. Copy the service URL and set the matching generated key in the PageScope app's secure service connection. Do not paste the key into chat or commit it to Git.
5. Check `https://YOUR-SERVICE.onrender.com/health`.

The free/starter availability and pricing depend on Render's current plans. Choose a plan appropriate for your expected usage.

## API

`GET /health` returns service status.

`POST /scrape` requires `Authorization: Bearer YOUR_API_KEY` and JSON:

```json
{"page":"nintendo","limit":10}
```

The `limit` must be between 1 and 50.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export PAGESCOPE_API_KEY='your-long-random-secret'  # Windows PowerShell: $env:PAGESCOPE_API_KEY='...'
uvicorn app.main:app --reload
```
