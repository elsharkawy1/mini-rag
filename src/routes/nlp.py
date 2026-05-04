from fastapi import FastAPI, APIRouter, status, Request
from fastapi.responses import JSONResponse
import logging
from models.ProjectModel import ProjectModel

logger = logging.getLogger('uvicorn.error')
data_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1", "nlp"],
    )

@data_router.post("/index/push/{project_id}")
async def index_project(request : Request, project_id:str):

    project_model = await ProjectModel.create_instance( #بتتأكد من وجود كوليكشن ولو مش موجود تكريته
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one( #بتتأكد من وجود بروجيكت جوا الكوليكشن ولو مش موجود تكريته بعدين ترجعه
        project_id= project_id
    )
    
    
    