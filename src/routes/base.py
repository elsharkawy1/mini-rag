from fastapi import FastAPI, APIRouter
import os
base_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1"],
)

@base_router.get("/hi") #defoult router
def welcome():
    appname = os.getenv('APP_NAME')
    appversion = os.getenv('APP_VERSION')

    return {
        "APP_NAME" : appname,
        "APP_VERSION" : appversion
    }