import secrets
import string
import hashlib
from typing import Optional, List
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import DBAPIError, IntegrityError
from app.models import Link, ClickEvent

def generate_short_code(length: int = 6) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))

def create_link(db: Session, long_url: str, custom_code: Optional[str] = None, created_by: Optional[str] = "api_user", expires_at: Optional[datetime] = None) -> Link:
    if custom_code:
        existing = db.query(Link).filter(Link.code == custom_code).first()
        if existing:
            raise ValueError(f"Custom short code '{custom_code}' is already taken.")
        code = custom_code
    else:
        for _ in range(10):
            code = generate_short_code()
            existing = db.query(Link).filter(Link.code == code).first()
            if not existing:
                break
        else:
            raise RuntimeError("Failed to generate unique short code")

    link = Link(
        code=code,
        long_url=long_url,
        created_by=created_by,
        expires_at=expires_at
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return link

def get_link_by_code(db: Session, code: str) -> Optional[Link]:
    return db.query(Link).filter(Link.code == code).first()

def get_link_by_id(db: Session, link_id: int) -> Optional[Link]:
    return db.query(Link).filter(Link.id == link_id).first()

def list_links(db: Session, skip: int = 0, limit: int = 20) -> List[Link]:
    return db.query(Link).order_by(Link.created_at.desc()).offset(skip).limit(limit).all()

def delete_link(db: Session, link_id: int) -> bool:
    link = get_link_by_id(db, link_id)
    if not link:
        return False
    db.delete(link)
    db.commit()
    return True

def record_click(db: Session, link_id: int, user_agent: Optional[str], referrer: Optional[str], raw_ip: Optional[str]):
    ip_salt = "upsk-secret-salt"
    ip_hash = hashlib.sha256(((raw_ip or "127.0.0.1") + ip_salt).encode("utf-8")).hexdigest()
    click = ClickEvent(
        link_id=link_id,
        user_agent=user_agent,
        referrer=referrer,
        ip_hash=ip_hash
    )
    try:
        db.add(click)
        db.commit()
    except (IntegrityError, DBAPIError):
        db.rollback()

def parse_browser_name(user_agent: Optional[str]) -> str:
    if not user_agent:
        return "Direct / Unknown"
    ua = user_agent.lower()
    if "edg" in ua:
        return "Microsoft Edge"
    elif "chrome" in ua and "chromium" not in ua:
        return "Google Chrome"
    elif "firefox" in ua:
        return "Mozilla Firefox"
    elif "safari" in ua and "chrome" not in ua:
        return "Apple Safari"
    elif "curl" in ua or "python" in ua or "httpx" in ua:
        return "API / Script"
    return "Other Browser"

def get_link_analytics(db: Session, link_id: int) -> dict:
    link = get_link_by_id(db, link_id)
    if not link:
        return None

    clicks = db.query(ClickEvent).filter(ClickEvent.link_id == link_id).all()
    total_clicks = len(clicks)

    # Timeline (group by YYYY-MM-DD)
    timeline_map = {}
    referrer_map = {}
    browser_map = {}

    for click in clicks:
        date_str = click.clicked_at.strftime("%Y-%m-%d") if click.clicked_at else "Unknown"
        timeline_map[date_str] = timeline_map.get(date_str, 0) + 1

        ref = click.referrer or "Direct / None"
        referrer_map[ref] = referrer_map.get(ref, 0) + 1

        browser = parse_browser_name(click.user_agent)
        browser_map[browser] = browser_map.get(browser, 0) + 1

    timeline = [{"date": k, "clicks": v} for k, v in sorted(timeline_map.items())]
    top_referrers = [{"name": k, "count": v} for k, v in sorted(referrer_map.items(), key=lambda x: x[1], reverse=True)[:5]]
    top_browsers = [{"name": k, "count": v} for k, v in sorted(browser_map.items(), key=lambda x: x[1], reverse=True)[:5]]

    return {
        "link_id": link.id,
        "code": link.code,
        "short_url": "",
        "long_url": link.long_url,
        "total_clicks": total_clicks,
        "timeline": timeline,
        "top_referrers": top_referrers,
        "top_browsers": top_browsers
    }

