from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from models import ProcessingEnum

from models import ProcessingEnum

class ProcessController(BaseController):

    def __init__(self, project_id:str):
        super().__init__()


        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id = project_id)


    def get_file_extension(self, file_id:str):
        return os.path.splitext(file_id)[-1]
    
    def get_file_loader(self, file_id:str):
        file_ext = self.get_file_extension(file_id= file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
    
        )

        if not os.path.exists(file_path):
             return None
        
        if file_ext == ProcessingEnum.TXT.value:
            return TextLoader(file_path, encoding="latin-1")
        
        if file_ext == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)




    def get_file_content(self, file_id:str):
        loader = self.get_file_loader(file_id= file_id)
        if loader: #لو لودر فيها داتا
            return loader.load()
        
        return None
    
    def process_file_content(self, file_content:list, file_id:str, chunk_size: int=100, overlap_size: int = 20):
         

                text_splitter = RecursiveCharacterTextSplitter(
                        # Set a really small chunk size, just to show.
                        chunk_size=chunk_size,
                        chunk_overlap=overlap_size,
                        length_function=len,
                        is_separator_regex=False,
                    )
         
                file_content_text = [
                    rec.page_content
                    for rec in file_content

                ]
            
                file_content_metadata = [
                    rec.metadata
                    for rec in file_content

                ]
                
                chunks = text_splitter.create_documents(
                    file_content_text,
                    metadatas = file_content_metadata
                )
                return chunks
    


    """
ملخص عمل الـ "بروسيس كنترولر":

* تهيئة الكلاس: عند إنشاء "إنستانس" يتم ربطه بـ "بروجكت آي دي" معين وتحديد المسار الخاص بهذا المشروع لجلب الملفات منه.
* تحديد نوع الملف: تحتوي الفئة على دالة لاستخراج الـ "إكستنشن" (امتداد الملف) لمعرفة ما إذا كان الملف نصياً أو "بي دي إف".
* اختيار الـ "لودر": بناءً على نوع الملف، يتم اختيار الـ "لودر" المناسب من مكتبة "لانج تشين"، حيث يتم استخدام "تيكست لودر" للملفات النصية و "بي ميو بي دي إف لودر" لملفات الـ "بي دي إف".
* جلب المحتوى: تقوم دالة الـ "لود" بقراءة محتوى الملف وتحويله إلى بيانات يمكن للنظام التعامل معها.
* تقطيع النصوص: يتم استخدام "ركيرسيف كاركتر تيكست سبليتر" لتقسيم محتوى الملف إلى أجزاء صغيرة تسمى "تشانكس"، مع تحديد حجم الـ "تشانك" ونسبة الـ "أوفر لاب" (التداخل) بينها.
* إدارة الـ "ميتاداتا": يقوم الكود بفصل النصوص عن الـ "ميتاداتا" (البيانات الوصفية) ثم إعادة دمجهم أثناء عملية التقطيع لضمان عدم فقدان معلومات المصدر لكل "تشانك".
"""