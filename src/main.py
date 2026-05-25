from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings
from routes import base, data,nlp
from stores.llm.LLMProviderFactory import LLMProviderFactory
from stores.vectordb.VectorDBProviderFactory import VectorDBProviderFactory
from stores.llm import LLMEnums
from stores.llm.templates.template_parser import TemplateParser

app = FastAPI()


async def startup_span():
    settings = get_settings()
    app.mongo_conn = AsyncIOMotorClient(settings.MONGODB_URL )
    app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    llmproviderfactory = LLMProviderFactory(settings)
    vectordb_provider_factory = VectorDBProviderFactory(settings)



    #generation_model
    app.generation_client = llmproviderfactory.create(provider = settings.GENERATION_BACKEND) #هيرجع اوبناي كلاينت فيه كل معلوماته
    app.generation_client.set_generation_model(model_id = settings.GENERATION_MODEL_ID) #خلينا الدالة بعد ما كانت ب نون بقا فيها الموديل اي دي علشان نعرف نستعمله بعدين في الجينيريت تكست


    #embedding_model
    app.embedding_client = llmproviderfactory.create(provider = settings.EMBEDDING_BACKEND ) 
    app.embedding_client.set_embedding_model(model_id = settings.EMBEDDING_MODEL_ID, embedding_size = settings.EMBEDDING_MODEL_SIZE ) 

    #vector_db_client
    app.vector_db_client = vectordb_provider_factory.create(
        provider=settings.VECTOR_DB_BACKEND
     )
    app.vector_db_client.connect()

    app.template_parser = TemplateParser(
        language = settings.PRIMARY_LANG,
        default_language= settings.DEFAULT_LANG,
    )

async def shutdown_span():
    app.mongo_conn.close()
    app.vector_db_client.disconnect()

app.on_event("startup")(startup_span)
app.on_event("shutdown")(shutdown_span)


app.include_router(base.base_router)
app.include_router(data.data_router)
app.include_router(nlp.nlp_router)


"""
ملخص عمل ملف التطبيق الرئيسي (Main App):

* إنشاء الـ "أب": تبدأ الصفحة بتعريف كائن الـ (FastAPI) الذي يمثل نواة المشروع والمحرك الأساسي له.
* الربط مع "مونجو دي بي": يتم استخدام مكتبة (Motor) لإنشاء اتصال "غير متزامن" مع قاعدة البيانات، حيث يتم جلب رابط الاتصال واسم القاعدة من الـ "سيتينجز".
* إدارة الـ "إيفينتس": يحتوي الكود على دوال لتشغيل وإغلاق اتصال القاعدة؛ دالة (startup) تفتح الاتصال عند بداية تشغيل السيرفر، ودالة (shutdown) تضمن إغلاق الاتصال بشكل آمن عند التوقف.
* ملاحظة التحديث: الكود يستخدم حالياً نظام الـ (events) القديم، ومن الأفضل مستقبلاً الانتقال لنظام (lifespan) كما ذكرت في تعليقك لضمان التوافق مع التحديثات الجديدة لـ FastAPI.
* دمج الـ "روترز": يقوم التطبيق بضم المسارات المختلفة من ملفات الـ (base) والـ (data) باستخدام (include_router)، مما يجعل المشروع منظماً وقابلاً للتوسع.
"""

"""
                                             #llm factory story
ملخص الرحلة في الـ ماين:
سيتنجز: جهز البيانات.

تعريف بروفايدر فاكتوري: جهز "المفاتيح" اللي بيبني الأدوات.

كرييت: صنع "العميل" (أوبن إيه آي).

سيت موديل: ضبط العميل على "قناة" أو "موديل" معين.


"""

#بعرف كل الكونيكشنز علشان اعرف استخدمها على طول