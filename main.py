import logging
from fastapi import FastAPI

from config.logging_config import setup_logging
from backend.database.database import create_table
from backend.routers.business import router as business_router

setup_logging()
create_table()

logger = logging.getLogger(__name__)

app = FastAPI()
app.include_router(business_router)

@app.get("/")
def home():
    logger.info("Home endpoint accessed")
    return {"message": "Welcome to Business Intelligence Platform"}