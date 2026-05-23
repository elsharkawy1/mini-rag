from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId
from pymongo import InsertOne
class ChunkModel(BaseDataModel):
    
    def __init__(self, db_client: object):
        super().__init__(db_client = db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]
    @classmethod
    async def create_instance(cls,db_client:object):
        instance = cls(db_client) #شغلنا الانيت
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_CHUNK_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]
 
            indexes = DataChunk.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name=index["name"],
                    unique=index["unique"]
                )

    async def create_chunk(self, chunk:DataChunk): ##بتاخد البيانات من المستخدم، تحولها لقاموس وترميها في المخزن.
        result = await self.collection.insert_one(chunk.dict(by_alias=True, exclude_unset=True)) 
        chunk._id = result.inserted_id                          
        return chunk
    
    async def get_chunk(self, chunk_id: str):
        result = await self.collection.find_one({
            "_id": ObjectId(chunk_id)
        })


        if result is None:
            return None
        
        return DataChunk(**result)


    async def insert_many_chunks(self, chunks:list, batch_size: int=100):
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i+batch_size]

            operations = [
                InsertOne(chunk.dict(by_alias=True, exclude_unset=True))
                for chunk in batch #بتعدي على كل باتش تسميه تشانك وتعمله انسيرت
            ]
            await self.collection.bulk_write(operations)
            
        return len(chunks)
    
    async def delete_cunks_by_project_id(self, project_id: ObjectId):
        result = await self.collection.delete_many({
            "chunk_project_id": project_id
        }
        )
        return result.deleted_count 
    
    async def get_project_chunks(self, project_id: ObjectId, page_no: int=1, page_size: int=50):
        records = await self.collection.find({
                    "chunk_project_id": project_id
                }).skip(
                    (page_no-1) * page_size
                ).limit(page_size).to_list(length=None)

        return [
            DataChunk(**record)
            for record in records
        ]

    """
ملخص عمل الـ "تشانك موديل" لإدارة قطع النصوص في "مونجو دي بي":

* إعداد الـ "كوليكشن": يقوم الـ "كلاس" عند البدء بتحديد الـ "كوليكشن" الخاصة بالـ "تشانكس" من الـ "إينومز"، والتأكد من إنشائها مع الـ "إيندكسز" المطلوبة لضمان كفاءة البحث.
* إنشاء الـ "إنستانس": يستخدم الـ "كلاس ميثود" (create_instance) لعمل "إنيشياليز" وتجهيز قاعدة البيانات قبل البدء في أي عمليات.
* إضافة "تشانك" منفردة: دالة (creat_chunk) تأخذ بيانات الـ "تشانك"، تحولها لـ "ديكشنري" وتخزنها في القاعدة، ثم تعيد الكائن مع الـ "إنسيرتد آي دي".
* جلب البيانات: دالة (get_chunk) تبحث عن "تشانك" معينة باستخدام الـ "أوبجيكت آي دي"، وفي حال وجدتها تحول النتيجة من "ديكشنري" إلى "أوبجيكت" من نوع "داتا تشانك".
* الإدخال الجماعي الذكي: دالة (insert_many_chunks) تقوم بإدخال قائمة كبيرة من الـ "تشانكس" عن طريق تقسيمهم إلى مجموعات (Batches)، واستخدام الـ "بلك رايت" (bulk_write) والـ "إنسيرت وان" (InsertOne) لتسريع عملية التخزين وتقليل الضغط على القاعدة.
* مسح البيانات: دالة (delete_chunks_by_project_id) تسمح بحذف جميع الـ "تشانكس" المرتبطة بـ "بروجكت آي دي" معين دفعة واحدة، وترجع عدد السجلات التي تم مسحها (deleted_count).
"""
