from pydantic import BaseModel
from typing import List, Dict, Any

class Step(BaseModel):
    type: str
    image: str = None
    text: str = None
    keys: List[str] = None
    wait: int = None
    seconds: int = None
    name: str = None

class ConfigSchema(BaseModel):
    app: str
    name: str
    steps: List[Step]