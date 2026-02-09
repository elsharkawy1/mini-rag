from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os, aiofiles
from helpers.config import get_settings, settings
from controllers.DataController import DataController
from controllers.ProjectController import ProjectController
from models import ResponseSignal

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}") #upload router
async def upload_data(project_id : str, file: UploadFile, 
    app_settings: settings = Depends(get_settings)):


    result_signal, is_valid = DataController().validate_uploaded_file(file=file)
    
    ##validate_files
    if not is_valid:
        return JSONResponse(status_code=400, 
                            content= {
                                "signal": result_signal
                            })
  

    ##creat the file path

    project_dir_path = ProjectController().get_project_path(project_id = project_id)
    file_path = os.path.join(
        project_dir_path,
        file.filename
    )
    #putting the file in the pass
    async with aiofiles.open(file_path, "wb") as f: ##محتاج أذاكرها أكتر 
        while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
            await f.write(chunk)

    return JSONResponse(
                            content= {
                                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value
                            }

                            )