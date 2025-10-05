from pydantic import BaseModel

class PredictionResponse(BaseModel):
    result: str
    error: str | None = None