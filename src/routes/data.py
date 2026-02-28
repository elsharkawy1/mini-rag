from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os, aiofiles
from helpers.config import get_settings, settings
from controllers.DataController import DataController
from controllers.ProjectController import ProjectController
from controllers.ProcessController import ProcessController
from models import ResponseSignal
import logging
from .schemes.data import process_request

logger = logging.getLogger('uvicorn.error')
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
    file_path,file_id = DataController().unique_file_path(orig_file_name = file.filename, project_id= project_id )
    #putting the file in the pass
    try:
        async with aiofiles.open(file_path, "wb") as f: ##محتاج أذاكرها أكتر 
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f"error while uploading file : {e}")
        return JSONResponse(
                            content= {
                                "signal": ResponseSignal.FILE_UPLOAD_FAILED.value
                            }

                            )



    return JSONResponse(
                            content= {
                                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
                                "file_id": file_id
                                
                            }

                            )

@data_router.post("/process/{project_id}") #validate the file
async def process_endpoint(project_id: str, process_request: process_request):

    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    project_id = project_id
    process_controller = ProcessController(project_id = project_id)

    file_content = process_controller.get_file_content(file_id = file_id)

    file_chunks = process_controller.process_file_content(
        file_content = file_content,
        file_id = file_id,
        chunk_size = chunk_size,
        chunk_overlap = overlap_size,
    )
    if file_chunks is None or len(file_chunks)==0:
        return JSONResponse(
                            status_code = status.HTTP_400_BAD_REQUEST,
                                content= {
                                    
                                    "signal": ResponseSignal.PROCESSING_FAILD.value
                                    
                                }

                                )
    return file_chunks
