import sys
import os
import hashlib
from datetime import datetime

# Add API root to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import engine, Base, SessionLocal
from app.models import Link, ClickEvent

def main():
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Seed test link
        test_code = "sdf-launchpad"
        target_url = "https://www.upsk.to/skills/system-design-fundamentals"
        
        # Clean existing test link if present
        db.query(Link).filter(Link.code == test_code).delete()
        db.commit()

        link = Link(
            code=test_code,
            long_url=target_url,
            created_by="instructor@upsk.to"
        )
        db.add(link)
        db.commit()
        db.refresh(link)
        print(f"Inserted short code: '{link.code}' -> '{link.long_url}'")

        # Record a sample click event with hashed IP
        ip_salt = "upsk-secret-salt"
        ip_hash = hashlib.sha256(("192.168.1.1" + ip_salt).encode("utf-8")).hexdigest()
        click = ClickEvent(
            link_id=link.id,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            referrer="https://google.com",
            ip_hash=ip_hash
        )
        db.add(click)
        db.commit()

        # Query by code (Simulates redirect lookup)
        found = db.query(Link).filter(Link.code == test_code).first()
        print(f"Selected short code: '{found.code}'")
        print(f"Matched long_url: '{found.long_url}'")
        print(f"Recorded click events: {len(found.clicks)}")
        print("SEED_QUERY_SUCCESS")
    finally:
        db.close()

if __name__ == "__main__":
    main()
