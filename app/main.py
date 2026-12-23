"""FastAPI LLM gateway. Run: uvicorn app.main:app --reload"""
import uuid
from dataclasses import asdict
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field
from .gateway import Gateway, RateLimitExceeded

app = FastAPI(title="LLM Infrastructure API", version="0.1.0")
gateway = Gateway()

class ChatIn(BaseModel):
    prompt: str = Field(min_length=1)
    model: str = "default"

@app.middleware("http")
async def request_id(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Request-Id"] = request.headers.get("X-Request-Id", str(uuid.uuid4()))
    return response

@app.get("/health")
def health() -> dict:
    return {"status": "ok", "provider": gateway.provider.name}

@app.get("/metrics")
def metrics() -> dict:
    return gateway.metrics.snapshot(gateway.cache)

@app.post("/chat")
def chat(req: ChatIn, x_client_id: str = Header(default="anonymous")) -> dict:
    try:
        result = gateway.complete(req.prompt, req.model, x_client_id)
    except RateLimitExceeded as e:
        raise HTTPException(status_code=429, detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return asdict(result)
