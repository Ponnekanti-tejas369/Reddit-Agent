import os
from fastapi import FastAPI
from dotenv import load_dotenv
from src.api.routes import router
from src.utils.logging import get_logger

load_dotenv()
logger = get_logger(__name__)

app = FastAPI(title="Reddit User Persona Agent (RUPA)")

@app.on_event("startup")
def startup_event():
    logger.info("RUPA API started.")

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}

app.include_router(router)
