from helpers.config import get_settings, settings
import os
import random
import string
class BaseController():
    
    def __init__(self):
        self.app_settings = get_settings()
        self.base_dir = os.path.dirname(os.path.dirname(__file__))
        self.files_dir = os.path.join(
            self.base_dir, 
            "assets/files"
        )
        self.database_dir = os.path.join(
            self.base_dir, 
            "assets/database"
        )
        

    def generate_random_string(self, length: int=12 ):
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


    def get_database_path(self, db_name: str):
        database_path = os.path.join(
            self.database_dir,db_name)
        
        if not os.path.exists(database_path):
                os.makedirs(database_path)

        return database_path
"""
ملخص عمل الـ "بيز كنترولر":

* تهيئة الكلاس: عند إنشاء "إنستانس" من هذا الـ "كنترولر"، يتم تلقائياً جلب الـ "سيتينجز" الخاصة بالتطبيق وتخزينها في "فاريبل" لاستخدامها لاحقاً.
* تحديد المسارات: يقوم الكود بتحديد الـ "بيز دايركتوري" (المجلد الرئيسي للمشروع)، ومن ثم بناء مسار مخصص لتخزين الملفات تحت اسم "أسيتس/فايلز" باستخدام مكتبة "أو إس".
* توليد الـ "راندوم سترينج": توفر الفئة دالة مساعدة لإنشاء "نص عشوائي" بطول افتراضي (12 حرفاً)، يجمع بين الحروف الصغيرة والأرقام؛ وذلك لاستخدامه كـ "يونيك آي دي" أو تسمية الملفات بشكل فريد.
* الهدف التنظيمي: يعمل هذا الـ "كنترولر" كقاعدة أساسية (Base Class) تورث خصائصها لبقية الـ "كنترولرز" في النظام، لضمان عدم تكرار كود إعداد المسارات أو الدوال المساعدة.
"""