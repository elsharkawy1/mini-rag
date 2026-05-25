from .BaseDataModel import BaseDataModel
from .db_schemes import Asset
from .enums.DataBaseEnum import DataBaseEnum
from bson import ObjectId

class AssetModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_ASSET_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME.value]
            indexes = Asset.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name=index["name"],
                    unique=index["unique"]
                )

    async def create_asset(self, asset: Asset):

        result = await self.collection.insert_one(asset.dict(by_alias=True, exclude_unset=True))
        asset.id = result.inserted_id

        return asset

    async def get_all_project_assets(self, asset_project_id: str, asset_type: str):

        records = await self.collection.find({
            "asset_project_id": ObjectId(asset_project_id) if isinstance(asset_project_id, str) else asset_project_id,
            "asset_type": asset_type,
        }).to_list(length=None)

        return [
            Asset(**record)
            for record in records
        ]

    async def get_asset_record(self, asset_project_id: str, asset_name: str):

        record = await self.collection.find_one({
            "asset_project_id": ObjectId(asset_project_id) if isinstance(asset_project_id, str) else asset_project_id,
            "asset_name": asset_name,
        })

        if record:
            return Asset(**record)
        
        return None

"""
ملخص عمل الـ "أسيت موديل" لإدارة بيانات الملفات في "مونجو دي بي":

* هيكلة البيانات: يعتمد الـ "كلاس" على الـ "بيز داتا موديل" كقاعدة أساسية، ويستخدم الـ "إينومز" لتحديد اسم الـ "كوليكشن" بشكل ثابت ومنظم.
* إنشاء الـ "إنستانس": يتم استخدام "كلاس ميثود" لإنشاء نسخة من الـ "موديل" والتأكد من عمل "إنيشياليز" للـ "كوليكشن" فور تشغيله.
* تجهيز الـ "كوليكشن": وظيفة "إنيت كوليكشن" تتأكد من وجود الـ "كوليكشن" في قاعدة البيانات؛ وفي حال كانت جديدة، تقوم بإنشاء الـ "إيندكسز" اللازمة لضمان سرعة البحث وفرادة البيانات الـ "يونيك".
* إضافة البيانات: توفر دالة "كرييت أسيت" إمكانية إدخال بيانات ملف جديد وتحويلها إلى "ديكشنري" متوافق مع "مونجو"، مع تحديث الكائن بالـ "إنسيرتد آي دي" الناتج عن عملية الإدخال.
* البحث وجلب البيانات: يحتوي الـ "موديل" على دوال لجلب جميع الملفات المرتبطة بـ "بروجكت آي دي" معين، أو البحث عن سجل ملف محدد باسمه، مع مراعاة تحويل الـ "آي دي" إلى "أوبجيكت آي دي" لضمان توافقه مع نظام "مونجو".
* التحويل التلقائي: يتم تحويل النتائج القادمة من قاعدة البيانات تلقائياً إلى "أوبجيكت" من كلاس "أسيت" لسهولة التعامل معها برمجياً في الأجزاء الأخرى من النظام.
"""

    