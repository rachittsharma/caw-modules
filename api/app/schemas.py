import re
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class LinkCreate(BaseModel):
    long_url: str
    custom_code: Optional[str] = None
    expires_at: Optional[datetime] = None
    tags: Optional[List[str]] = None

    @field_validator("long_url", mode="before")
    @classmethod
    def validate_long_url(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("long_url must be a string")
        
        # Trim whitespace & control characters
        cleaned = v.strip()
        cleaned = re.sub(r'[\x00-\x1f\x7f]', '', cleaned)
        
        # Case-insensitive scheme validation (http and https only)
        lower_cleaned = cleaned.lower()
        if not (lower_cleaned.startswith("http://") or lower_cleaned.startswith("https://")):
            raise ValueError("Invalid URL scheme. Only http:// and https:// URLs are allowed.")
        
        return cleaned

    @field_validator("custom_code")
    @classmethod
    def validate_custom_code(cls, v: Optional[str]) -> Optional[str]:
        if v is None or not v.strip():
            return None
        code = v.strip()
        if not re.match(r'^[a-zA-Z0-9_-]{3,32}$', code):
            raise ValueError("Custom short code must be 3-32 alphanumeric characters, hyphens, or underscores.")
        return code

class LinkResponse(BaseModel):
    id: int
    code: str
    short_url: str
    long_url: str
    created_at: datetime
    created_by: Optional[str] = None
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class StatItem(BaseModel):
    name: str
    count: int

class ClickTimelineItem(BaseModel):
    date: str
    clicks: int

class AnalyticsResponse(BaseModel):
    link_id: int
    code: str
    short_url: str
    long_url: str
    total_clicks: int
    timeline: List[ClickTimelineItem]
    top_referrers: List[StatItem]
    top_browsers: List[StatItem]

