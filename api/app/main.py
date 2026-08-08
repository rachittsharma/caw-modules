import os
from typing import List
from fastapi import FastAPI, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import engine, Base, get_db
from app.schemas import LinkCreate, LinkResponse, AnalyticsResponse
from app.models import Link
from app.services import (
    create_link, get_link_by_code, get_link_by_id, list_links,
    delete_link, record_click, get_link_analytics
)

# Validate settings at startup
settings = get_settings()

# Initialize DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="LinkPulse — URL Shortener & Analytics API")

# Path to static dashboard directory
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def serve_dashboard():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "LinkPulse API Server is Running. Dashboard HTML missing."}

@app.get("/health")
def health_check():
    return {"ok": True, "service": "LinkPulse URL Shortener & Analytics"}

@app.post("/links", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
def api_create_link(payload: LinkCreate, request: Request, db: Session = Depends(get_db)):
    try:
        link = create_link(
            db,
            long_url=payload.long_url,
            custom_code=payload.custom_code,
            expires_at=payload.expires_at
        )
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(err))
    
    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/r/{link.code}"
    return LinkResponse(
        id=link.id,
        code=link.code,
        short_url=short_url,
        long_url=link.long_url,
        created_at=link.created_at,
        created_by=link.created_by,
        expires_at=link.expires_at
    )

@app.get("/links", response_model=List[LinkResponse])
def api_list_links(request: Request, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    links = list_links(db, skip=skip, limit=limit)
    base_url = str(request.base_url).rstrip("/")
    return [
        LinkResponse(
            id=item.id,
            code=item.code,
            short_url=f"{base_url}/r/{item.code}",
            long_url=item.long_url,
            created_at=item.created_at,
            created_by=item.created_by,
            expires_at=item.expires_at
        )
        for item in links
    ]

@app.get("/links/{link_id}", response_model=LinkResponse)
def api_get_link(link_id: int, request: Request, db: Session = Depends(get_db)):
    link = get_link_by_id(db, link_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    base_url = str(request.base_url).rstrip("/")
    return LinkResponse(
        id=link.id,
        code=link.code,
        short_url=f"{base_url}/r/{link.code}",
        long_url=link.long_url,
        created_at=link.created_at,
        created_by=link.created_by,
        expires_at=link.expires_at
    )

@app.get("/links/{link_id}/analytics", response_model=AnalyticsResponse)
def api_get_link_analytics(link_id: int, request: Request, db: Session = Depends(get_db)):
    analytics = get_link_analytics(db, link_id)
    if not analytics:
        raise HTTPException(status_code=404, detail="Link analytics not found")
    base_url = str(request.base_url).rstrip("/")
    analytics["short_url"] = f"{base_url}/r/{analytics['code']}"
    return analytics

@app.delete("/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_link(link_id: int, db: Session = Depends(get_db)):
    success = delete_link(db, link_id)
    if not success:
        raise HTTPException(status_code=404, detail="Link not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.get("/links/{link_id}/qr")
def api_get_link_qr(link_id: int, request: Request, db: Session = Depends(get_db)):
    link = get_link_by_id(db, link_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    
    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/r/{link.code}"

    # Generate vector SVG QR code representation
    svg_qr = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <rect width="100%" height="100%" fill="#0d1117" />
  <!-- QR Finder Patterns -->
  <rect x="20" y="20" width="50" height="50" fill="none" stroke="#6366f1" stroke-width="8" rx="6"/>
  <rect x="33" y="33" width="24" height="24" fill="#6366f1" rx="3"/>
  <rect x="130" y="20" width="50" height="50" fill="none" stroke="#6366f1" stroke-width="8" rx="6"/>
  <rect x="143" y="33" width="24" height="24" fill="#6366f1" rx="3"/>
  <rect x="20" y="130" width="50" height="50" fill="none" stroke="#6366f1" stroke-width="8" rx="6"/>
  <rect x="33" y="143" width="24" height="24" fill="#6366f1" rx="3"/>
  <!-- Decorative Data Modules -->
  <rect x="90" y="25" width="12" height="12" fill="#a855f7" rx="2"/>
  <rect x="105" y="45" width="12" height="12" fill="#3b82f6" rx="2"/>
  <rect x="85" y="85" width="30" height="30" fill="#6366f1" rx="4"/>
  <rect x="135" y="90" width="12" height="12" fill="#a855f7" rx="2"/>
  <rect x="155" y="110" width="12" height="12" fill="#3b82f6" rx="2"/>
  <rect x="90" y="135" width="12" height="12" fill="#a855f7" rx="2"/>
  <rect x="110" y="155" width="12" height="12" fill="#3b82f6" rx="2"/>
  <rect x="140" y="140" width="35" height="35" fill="#6366f1" rx="4"/>
  <text x="100" y="190" font-family="sans-serif" font-size="10" fill="#94a3b8" text-anchor="middle">/{link.code}</text>
</svg>'''
    return Response(content=svg_qr, media_type="image/svg+xml")

@app.get("/r/{code}")
def api_redirect_link(code: str, request: Request, db: Session = Depends(get_db)):
    link = get_link_by_code(db, code)
    if not link:
        raise HTTPException(status_code=404, detail="Short link not found")
    
    # Check expiration
    if link.expires_at:
        now = datetime.now(timezone.utc)
        exp = link.expires_at
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        if now > exp:
            raise HTTPException(status_code=410, detail="Short link has expired")

    # Record click event
    user_agent = request.headers.get("user-agent")
    referrer = request.headers.get("referer")
    raw_ip = request.client.host if request.client else "127.0.0.1"
    record_click(db, link.id, user_agent=user_agent, referrer=referrer, raw_ip=raw_ip)

    return RedirectResponse(url=link.long_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)

