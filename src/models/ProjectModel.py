from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums.DataBaseEnum import DataBaseEnum

class ProjectModel(BaseDataModel):
    
    def __init__(self, db_client: object):
        super().__init__(db_client = db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

    @classmethod
    async def create_instance(cls,db_client:object):
        instance = cls(db_client) #شغلنا الانيت
        await instance.init_collection()
        return instance

    async def init_collection(self):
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


    async def creat_project(self, project: Project): ## الفانكشن دي وظيفتها بتحط في الداتا بيز كوليكشن اسمه بروجيكت مع الاي دي بتاعه اللي بيكون جزء منه في الداتا بيز
        result = await self.collection.insert_one(project.dict(by_alias=True, exclude_unset=True) ) ## model_dump == dict  ##كل ما بستخدم موتور باستخدم معاه اسيكنك و اويت
        project._id = result.inserted_id #الانسيرتد اي دي عبارة عن خاصية جوا الاوبجيكت ريزلت لانه بقا اوبجيكت بعد ما قلنا انه يساوي الانسيرت وان في المونجو
        return project
        
        ##فانكشن وظيفتها ترجع اي دي ولو مش موجود تكريته وترجعه (جيت اور كرييت )
    async def get_project_or_create_one(self, project_id: str):

        record = await self.collection.find_one({
            "project_id": project_id
        })

        if record is None:
            #creat updated project with the id
            project = Project(project_id=project_id)
            project = await self.creat_project(project = project)
            return project
        
        return Project(**record) ##بيرجع الديكشناري على هيئة اوبجيكت مش دكشناري 

    async def get_all_projects(self, page: int=1, page_size: int=10):

        total_documents = await self.collection.count_documents({}) #هيعد كل اللي في الكوليكشن الدوكيومنتس

        #calculate tutal nummbers of pages

        total_pages = total_documents/page_size
        if total_pages % page_size > 0:
            total_pages +=1 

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