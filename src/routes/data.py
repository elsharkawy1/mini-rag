from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
from models import ResponseSignal
import os, aiofiles
from helpers.config import get_settings, settings
from controllers.DataController import DataController
from controllers.ProjectController import ProjectController
from controllers.ProcessController import ProcessController
from models import ResponseSignal
import logging
from .schemes.data import process_request
from models.ProjectModel import ProjectModel
from models.db_schemes import DataChunk, Asset
from models.ChunkModel import ChunkModel
from models.AssetModel import AssetModel
from models.enums.AssetTypeEnum import AssetTypeEnum



logger = logging.getLogger('uvicorn.error')
data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}") #upload router هدفها تأخذ الملف من المستخدم وترميه على السيرفر
async def upload_data(project_id : str, file: UploadFile, request: Request,
                       app_settings: settings = Depends(get_settings)):


    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_id= project_id
    )

    is_valid, result_signal = DataController().validate_uploaded_file(file=file)
    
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

    # store the assets into the database
    asset_model = await AssetModel.create_instance(
        db_client=request.app.db_client
    )

    asset_resource = Asset(
        asset_project_id=project.id,
        asset_type=AssetTypeEnum.FILE.value,
        asset_name=file_id,
        asset_size=os.path.getsize(file_path)
    )

    asset_record = await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
            content={
                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
                "file_id": str(asset_record.id),
            }
        )

 
"""
ملخص عمل هذا الـ "روتر" الخاص برفع البيانات:

* تعريف المسار: تم إنشاء "داتا روتر" بـ "بريفيكس" محدد هو (/api/v1/data) لاستقبال طلبات الـ "بوست" لرفع الملفات وربطها بـ "بروجكت آي دي" معين.
* إدارة المشاريع: تبدأ الدالة بإنشاء "إنستانس" من "البروجكت موديل" للتحقق من وجود المشروع في "الداتابيز" أو إنشاء واحد جديد إذا لم يكن موجوداً.
* عملية الـ "فاليديشن": يتم عمل "فاليدايت" للملف المرفوع للتأكد من نوعه وحجمه؛ وفي حال فشل الـ "فاليديشن" يتم إرجاع "ريس بونس" بحالة خطأ (400) مع "سيجنال" توضح السبب.
* حفظ الملف: يقوم الكود بإنشاء "فايل باث" فريد، ثم يستخدم مكتبة "أيه أيو فايلز" لفتح وكتابة الملف على السيرفر بنظام الـ "تشانكس" (أجزاء صغيرة) لضمان عدم استهلاك الذاكرة، مع وجود "لوجر" لتسجيل أي "إيرور" يحدث أثناء الكتابة.
* تسجيل البيانات: بعد نجاح عملية الـ "أبلود" فعلياً، يتم إنشاء "أسيت موديل" لتخزين بيانات الملف (مثل الاسم، الحجم، والنوع) داخل "الداتابيز" وربطها بالمشروع.
* استجابة النهاية: ينتهي الكود بإرسال "جيسون ريس بونس" يحتوي على "سيجنال" النجاح والـ "آي دي" الخاص بالملف المسجل في القاعدة.
"""


@data_router.post("/process/{project_id}") #validate the file
async def process_endpoint(project_id: str, process_request: process_request, request: Request):

    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    project_id = project_id
    do_reset = process_request.do_reset
  

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_id= project_id
    )

    asset_model = await AssetModel.create_instance(
            db_client=request.app.db_client
        )

    project_files_ids = {} #عايز احط الفايل ايديز في دالة علشان اقدر اعمل عليها فور لوب

    if process_request.file_id:
        asset_record = await asset_model.get_asset_record(
            asset_project_id=project.id,
            asset_name=process_request.file_id
        )

        if asset_record is None:
            return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.FILE_ID_ERROR.value,
            }
        )

        project_files_ids = {asset_record.id : asset_record.asset_name
                             }

    else:


        project_files = await asset_model.get_all_project_assets(
            asset_project_id=project.id,
            asset_type=AssetTypeEnum.FILE.value,
        )

        project_files_ids = {
            record.id: record.asset_name 
            for record in project_files
        }

    if len(project_files_ids) == 0:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.NO_FILES_ERROR.value,
            }
        )

    process_controller = ProcessController(project_id = project_id)

    no_records = 0
    no_files = 0

    chunk_model = await ChunkModel.create_instance(
         db_client=request.app.db_client
    ) 

    if do_reset == 1:
        _ = await chunk_model.delete_chunks_by_project_id(
                    project_id= project.id
             )


    for asset_id, file_id in project_files_ids.items():

        file_content = process_controller.get_file_content(file_id = file_id)

        if file_content is None:
            logger.error(f"Error while processing file: {file_id}")
            continue #هيبعتلي رسالة ان في مشكلة في معالجة الفايل دة ويكمل باقي الفايلز بدون ما يوقف البروجيكت

        file_chunks = process_controller.process_file_content(
            file_content = file_content,
            file_id = file_id,
            chunk_size = chunk_size,
            overlap_size = overlap_size,
        )
        if file_chunks is None or len(file_chunks)==0:
            return JSONResponse(
                                status_code = status.HTTP_400_BAD_REQUEST,
                                    content= {
                                        
                                        "signal": ResponseSignal.PROCESSING_FAILED.value
                                        
                                    }

                                    )
        file_chunks_records = [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order= i+1,
                chunk_project_id = project.id, #عملناله الياس بس بنأكسسه باسمه الحقيقي لكن اندر سكور اي دي بتبقا في المعاملات بس 
                chunk_asset_id = asset_id
            )
            for i, chunk in enumerate(file_chunks)
        ]
        
        chunk_model = await ChunkModel.create_instance(
            db_client=request.app.db_client
        ) 


        no_records += await chunk_model.insert_many_chunks(chunks=file_chunks_records)
        no_files +=1

    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records,
            "processed_files": no_files
        }
    )


"""
ملخص عمل الـ "إيند بوينت" الخاصة بمعالجة البيانات (Process):

* استقبال الـ "ريكويست": تبدأ الدالة باستلام بيانات المعالجة مثل الـ "تشانك سايز" والـ "أوفر لاب" وخيار الـ "ريسيت" (إعادة الضبط) لتنظيف البيانات القديمة.
* جلب بيانات المشروع: يتم إنشاء "إنستانس" من "بروجكت موديل" للتأكد من وجود المشروع المستهدف في "الداتابيز".
* تحديد الملفات: يقوم الكود بفحص الـ "ريكويست"؛ فإذا تم إرسال "فايل آي دي" محدد يتم جلب بياناته فقط، أما إذا لم يرسل فيقوم الكود بجلب جميع الملفات المرتبطة بالمشروع من الـ "أسيت موديل" وتخزين الـ "آي ديز" الخاصة بها في "ديكشنري" لعمل "فور لوب" عليها.
* إدارة الـ "ريسيت": في حال كان خيار الـ "دو ريسيت" مفعلاً (يساوي 1)، يتم حذف جميع الـ "تشانكس" القديمة المرتبطة بهذا المشروع من الـ "تشانك موديل" قبل البدء.
* حلقة المعالجة (For Loop): يتم الدخول في "لوب" على كل ملف؛ حيث يتم جلب محتواه ثم تقطيعه إلى "تشانكس" باستخدام الـ "بروسيس كنترولر". وفي حال فشل معالجة ملف معين، يتم تسجيل "إيرور" في الـ "لوجر" والانتقال للملف التالي باستخدام (continue) لضمان عدم توقف النظام.
* تخزين النتائج: يتم تحويل الـ "تشانكس" الناتجة إلى "أوبجيكتس" من نوع "داتا تشانك" وحفظها دفعة واحدة في "الداتابيز" باستخدام (insert_many_chunks).
* الـ "ريس بونس" النهائي: ترجع الدالة "جيسون ريس بونس" يحتوي على "سيجنال" النجاح، مع عدد الـ "تشانكس" التي تم إدخالها وعدد الملفات التي تمت معالجتها.
"""