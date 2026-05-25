from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums.DataBaseEnum import DataBaseEnum

class ProjectModel(BaseDataModel):
    
    def __init__(self, db_client: object): #بتاخد الداتا بيز كلاينت بس مبتعرفش تتأكد هو موجود ولا لا علشان محتاجين اويت
        super().__init__(db_client = db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value] #الاقواس دي في المونجو معناها انك بتجيب الكوليكشن اللي جوا قاعدة البيانات

    @classmethod
    async def create_instance(cls,db_client:object): # بتنادي الانيت كوليكشن وبتديها الكلاينت يعني الخلاصة بتتأكد ان الجدول موجود في قاعدة البيانات ودي محتاجة الاويت ومحتاجة الكلاينت في نفس الوقت وفصل المهمة لوحدها
        instance = cls(db_client) # السطر ده بياخد الكلاس بروجيكت مودل، يعمله اوبجيكت ويديله اتصال قاعدة البيانات db_client
        await instance.init_collection() #شغلنا الانيت بالاويت لان مينفعش نعملها في دالة الانيت و بمجرد ما تنادي على الكلاس الانيت بتشتغل فبالتالي شغلنا الاويت 
        return instance

    async def init_collection(self): #ب بتتأكد من وجود الكوليكشن ولو مش موجود تريته في قواعد البيانات
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_PROJECT_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

            indexes = Project.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name=index["name"],
                    unique=index["unique"]
                )


    async def create_project(self, project: Project): ## الفانكشن دي وظيفتها بتحط في الداتا بيز كوليكشن اسمه بروجيكت مع الاي دي بتاعه اللي بيكون جزء منه في الداتا بيز
        result = await self.collection.insert_one(project.dict(by_alias=True, exclude_unset=True) ) ## model_dump == dict  ##كل ما بستخدم موتور باستخدم معاه اسيكنك و اويت
        project.id = result.inserted_id #الانسيرتد اي دي عبارة عن خاصية جوا الاوبجيكت ريزلت لانه بقا اوبجيكت بعد ما قلنا انه يساوي الانسيرت وان في المونجو
        return project
        
        ##بتشوف لو البروجيكت اللي احنا عايزينه جوا الكوليكشن ولا لو لو موجود بتبعته ولو مش موجود بتكريته وتبعته
    async def get_project_or_create_one(self, project_id: str):

        record = await self.collection.find_one({
            "project_id": project_id
        })

        if record is None:
            #creat updated project with the id
            project = Project(project_id=project_id)
            project = await self.create_project(project = project)
            return project
        
        return Project(**record) ##بيرجع الديكشناري على هيئة اوبجيكت مش دكشناري 

    async def get_all_projects(self, page: int=1, page_size: int=10):

        total_documents = await self.collection.count_documents({}) #هيعد كل اللي في الكوليكشن الدوكيومنتس

        #calculate tutal nummbers of pages

        total_pages = total_documents // page_size
        if total_pages % page_size > 0:
            total_pages +=1  #ال ai علق على الموضوع دة وقال غلط فمش عارف 

        cursor = self.collection.find().skip((page-1)* page_size).limit(page_size) #السكيب يعني عدد الصفحات اللي هيتخطاها اول صفحة السكيب بصفر فمش هيتخطى حاجة والباقي هيتخطى عشرة 
        projects = []
        async for document in cursor:
            ##الفور لوب دي بتلف على نتائج البحث (كرسور)،
            ##  وبتمسك كل نتيجة (ديكشناري) تحولها لأوبجيكت (بروجيكت)،
            ##  وتحطهم كلهم في لستة واحدة عشان ترجعهم في الآخر مع عدد الصفحات
            projects.append(
                Project(**document)
            )
        return projects, total_pages





        ##الفور لوب دي بتلف على نتائج البحث (كرسور)،
        ##  وبتمسك كل نتيجة (ديكشناري) تحولها لأوبجيكت (بروجيكت)،
        ##  وتحطهم كلهم في لستة واحدة عشان ترجعهم في الآخر مع عدد الصفحات



        """
ملخص عمل الـ "بروجكت موديل" لإدارة المشاريع في "مونجو دي بي":

* إعداد الـ "كوليكشن": يبدأ الـ "كلاس" بتحديد "كوليكشن" المشاريع من الـ "إينومز"، ويتأكد من عمل "إنيت" للـ "إيندكسز" لضمان فرادة البيانات وسرعة الوصول إليها.
* إنشاء الـ "إنستانس": يستخدم الـ "كلاس ميثود" لضمان تشغيل الـ "إنيت كوليكشن" بمجرد بناء الكائن (Object).
* إضافة مشروع جديد: دالة (create_project) تأخذ بيانات المشروع وتحولها لـ "ديكشنري" باستخدام (dict) ثم تعمل لها "إنسيرت" في القاعدة، وتحدث الكائن بالـ "إنسيرتد آي دي".
* ميزة "جيت أور كرييت": توفر دالة (get_project_or_create_one) ذكاءً في التعامل؛ فهي تبحث عن المشروع بالـ "بروجكت آي دي"، فإذا لم تجده تقوم بإنشائه فوراً وإعادته كـ "أوبجيكت".
* نظام الـ "باجينيشن" (Pagination): دالة (get_all_projects) تسمح بجلب المشاريع على شكل صفحات؛ حيث تحسب إجمالي المستندات وعدد الصفحات الكلي، وتستخدم الـ "سكيب" (skip) والـ "ليمت" (limit) لتحديد النتائج المطلوبة لكل صفحة.
* التحويل لـ "أوبجيكت": يتم استخدام "آسينك فور لوب" للمرور على الـ "كيرسور" (cursor) وتحويل كل "ديكشنري" قادم من القاعدة إلى "أوبجيكت" من نوع "بروجكت" لسهولة التعامل معه في باقي الكود.
"""