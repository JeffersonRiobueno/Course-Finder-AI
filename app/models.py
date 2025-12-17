from pydantic import BaseModel
from typing import Optional

class Course(BaseModel):
    title: str
    url: str
    description: str
    level: Optional[str] = "N/A"
    price: Optional[str] = "N/A"
    score: Optional[float] = None
