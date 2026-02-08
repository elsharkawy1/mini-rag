from fastapi import FastAPI
from helpers.config import get_settings
from routes import base
app = FastAPI()

app.include_router(base.base_router)

