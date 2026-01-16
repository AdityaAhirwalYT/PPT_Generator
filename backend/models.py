from pydantic import BaseModel
from typing import List, Dict, Any

class PresentationRequest(BaseModel):
    topic: str
    num_slides: int
    template_number: int

class PresentationResponse(BaseModel):
    message: str
    filename: str
    download_path: str
    slides_count: int
    topic: str
    template_used: int
    json_content: List[Dict[str, Any]]
