from pydantic import BaseModel
from typing import List, Optional

class ModelInfo(BaseModel):
    name: str
    modified_at: str
    size: int
    digest: str

class ModelsResponse(BaseModel):
    models: List[ModelInfo]

class ChatRequest(BaseModel):
    model: str
    prompt: str
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.9
    max_length: Optional[int] = 2048

class ChatResponse(BaseModel):
    response: str
    model: str
    done: bool

class HealthCheck(BaseModel):
    status: str
    ollama_available: bool
    available_models: List[str]

class ModeList(BaseModel):
    modelList: List[str]