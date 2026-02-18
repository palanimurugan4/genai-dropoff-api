from pydantic import BaseModel
from typing import Optional


class AnalyticsRequest(BaseModel):
    query: str
    page: Optional[str] = None
    device: Optional[str] = None
    time_range: Optional[str] = None
