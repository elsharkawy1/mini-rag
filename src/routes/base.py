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

"""
ملخص عمل هذا الجزء من البرمجية:

* تنظيم الروابط: يقوم هذا الجزء بإنشاء موجه فرعي لترتيب الروابط داخل التطبيق، حيث يجمعها تحت عنوان موحد يبدأ بالإصدار الأول.
* نظام الاعتمادات: يستخدم الكود خاصية الحقن التلقائي، وهي ميزة تجعل النظام يتأكد من جاهزية الإعدادات وجلبها قبل البدء.
* جلب البيانات: تهدف الدالة المكتوبة إلى استخراج معلومات أساسية عن التطبيق مثل اسمه ورقم إصدار البرنامج.
* الاستجابة: يقوم النظام في النهاية بإرسال هذه المعلومات بشكل منظم لتظهر للمستخدم.
* ملاحظة برمجية: المتغير الخاص بالإعدادات يتم ملؤه بالبيانات آلياً، لذا لا توجد حاجة لطلب البيانات يدوياً مرة أخرى.
"""