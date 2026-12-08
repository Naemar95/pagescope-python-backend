
import os
import re
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, field_validator
from facebook_scraper import get_posts

app = FastAPI(title="PageScope Scraper API", version="1.0.0")

API_KEY = os.environ.get("PAGESCOPE_API_KEY")

if not API_KEY:
    raise RuntimeError("PAGESCOPE_API_KEY must be set")


class ScrapeRequest(BaseModel):
    page: str = Field(min_length=1, max_length=200)
    limit: int = Field(default=10, ge=1, le=50)

    @field_validator("page")
    @classmethod
    def validate_page(cls, value: str) -> str:
        value = value.strip()
        value = re.sub(
            r"^https?://(www\.)?facebook\.com/",
            "",
            value,
            flags=re.I,
        )
        value = value.split("?")[0].strip("/")

        if not value or "groups/" in value.lower():
            raise ValueError("Enter a public Facebook page.")

        if not re.fullmatch(r"[A-Za-z0-9._-]{1,200}", value):
            raise ValueError("Invalid public page name.")

        return value


def require_key(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing authorization.")

    supplied = authorization.removeprefix("Bearer ").strip()

    if supplied != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid authorization.")


@app.get("/health")
def health():
    return {"status": "ok", "service": "pagescope-scraper"}


@app.post("/scrape")
def scrape(
    payload: ScrapeRequest,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:

    require_key(authorization)
    posts = []

    try:
        for post in get_posts(payload.page, pages=payload.limit):
            post_time = post.get("time")

            posts.append({
                "id": str(post.get("post_id") or ""),
                "text": post.get("text") or "",
                "timestamp": (
                    post_time.isoformat() if post_time else None
                ),
                "url": post.get("post_url"),
                "image": post.get("image"),
                "likes": post.get("likes"),
                "comments": post.get("comments"),
                "shares": post.get("shares"),
            })

            if len(posts) >= payload.limit:
                break

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Facebook collection failed: {type(exc).__name__}",
        ) from None

    return {
        "page": payload.page,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "count": len(posts),
        "posts": posts,
    }
