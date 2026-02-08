from fastapi import FastAPI, APIRouter, Depends
from helpers.config import get_settings, settings
import os
base_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1"],
)

@base_router.get("/") #defoult router
def welcome(app_settings: settings = Depends(get_settings)): ## APP_Setting = ان Depends تشتغل و تتأكد ان Get_settings مظبوطة وتجيب الفاليو بتاعتها وهو من نوع كلاس settings
    app_settings = get_settings()

    appname = app_settings.APP_NAME 
    appversion = app_settings.APP_VERSION 

    return {
        "APP_NAME" : appname,
        "APP_VERSION" : appversion
    }