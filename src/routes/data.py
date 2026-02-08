from fastapi import FastAPI, APIRouter, Depends, UploadFile
import os
from helpers.config import get_settings, settings

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}") #upload router
async def upload_data(project_id : str, file: UploadFile
            app_settings: settings = Depends(get_settings)):

    