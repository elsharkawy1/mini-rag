from .BaseController import BaseController
from .ProjectController import ProjectController
from fastapi import  UploadFile
from models import ResponseSignal
import random, string, re, os

class DataController(BaseController):


    def __init__(self):
        super().__init__()
        self.size_scale = 1048576

        
    def validate_uploaded_file(self,file:UploadFile):

        if file.content_type not in self.app_settings.FILE_ALLOWDED_TYPES:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value
        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, ResponseSignal.FILE_SIZE_EXCEED.value
        return True, ResponseSignal.FILE_UPLOAD_SUCCESS.value
    
    def unique_file_path(self, orig_file_name: str, project_id: str ):
        generate_random_key = self.generate_random_string()
        project_path = ProjectController().get_project_path(project_id = project_id)
        cleaned_file_name = self.clean_file_name(orig_file_name= orig_file_name)
        new_file_path = os.path.join(
             project_path,
             generate_random_key+ "_" + cleaned_file_name
        )
        #Check if the file exists
        while os.path.exists(new_file_path):
            generate_random_key = self.generate_random_string()
            cleaned_file_name = self.clean_file_name(orig_file_name= orig_file_name)
            new_file_path = os.path.join(
                project_path,
                generate_random_key+ "_" + cleaned_file_name
            )            

        return new_file_path, generate_random_key+ "_" + cleaned_file_name
    
    def clean_file_name(self, orig_file_name):
    
            cleaned_file_name = re.sub(r'[^\w.]', '', orig_file_name.strip())
            cleaned_file_name = cleaned_file_name.replace(" ", "_")
    
            return cleaned_file_name
    
    """
ملخص عمل هذا الجزء من البرمجية:

* التحكم في البيانات: يمثل هذا الكود فئة متخصصة في إدارة ومعالجة الملفات المرفوعة للنظام، مع تحديد مقاييس ثابتة لتحويل أحجام الملفات.
* التحقق من الصلاحية: وظيفة برمجية تفحص الملف المرفوع للتأكد من توافق نوعه مع الأنواع المسموح بها، وضمان عدم تجاوز الحجم الأقصى المحدد في الإعدادات، مع إرسال إشارات استجابة توضح حالة القبول أو الرفض.
* بناء مسارات فريدة: آلية لإنشاء مسار تخزين فريد لكل ملف عن طريق دمج رمز عشوائي مع اسم الملف المنظف، مع التأكد من عدم تكرار الاسم داخل مجلد المشروع لتجنب فقدان البيانات.
* تنظيف الأسماء: وظيفة تعمل على معالجة اسم الملف الأصلي من خلال إزالة الرموز الخاصة والمسافات غير المرغوب فيها، مما يضمن توافق الاسم مع أنظمة التشغيل المختلفة ومنع الأخطاء البرمجية.
* التنظيم الهيكلي: يعتمد الكود على مبدأ الوراثة من متحكم أساسي، مما يتيح له استخدام الإعدادات المركزية والأدوات المساعدة بشكل منظم واحترافي.
"""