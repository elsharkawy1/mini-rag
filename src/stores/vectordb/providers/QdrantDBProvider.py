from ..VectorDBEnums import DistanceMethodEnums
from ..VectorDBInterface import VectorDBInterface
from qdrant_client import models,QdrantClient
import logging
from typing import List
import uuid
from models.db_schemes import RetrievedDocument

class QdrantDBProvider(VectorDBInterface):

    def __init__(self,distance_method:str, db_path: str):

        self.client = None
        self.db_path = db_path
        self.logger =  logging.getLogger(__name__)
        self.distance_method = DistanceMethodEnums.COSINE

        

        if distance_method == DistanceMethodEnums.COSINE:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT:
            self.distance_method = models.Distance.DOT
        

    def connect(self):
        self.client = QdrantClient(path=self.db_path)


    def disconnect(self):
        self.client = None


    def is_collection_existed(self, collection_name: str) -> bool: #الدالة دي المفروض ترجّع بيانات نوعها بوليان
        return self.client.collection_exists(collection_name=collection_name)


    def list_all_collections(self) -> List:
        return self.client.get_collections()

    
    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collections(collection_name= collection_name)


    def delete_collection(self, collection_name: str):
        if self.client.collection_exists(collection_name=collection_name):
            return self.client.delete_collection(collection_name=collection_name)



    def create_collection(self, collection_name: str, 
                                embedding_size: int,
                                do_reset: bool = False):
        if do_reset:
            _= self.delete_collection(collection_name = collection_name)
        
        if not self.is_collection_existed(collection_name = collection_name):
            _ = self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=embedding_size,
                                                    distance=self.distance_method
                                                    )
                )
            return True
        
        return False



    def insert_one(self, collection_name: str, text: str, vector: list,
                         metadata: dict = None, 
                         record_id: str = None):

        if not self.is_collection_existed(collection_name = collection_name):
            self.logger.error(f"Can not insert new record to non-existed collection: {collection_name}")
            return False 
        
        try:
            _ = self.client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                id=[record_id] , #if record_id else str(uuid.uuid4())
                payload={"text": text,
                        "metadata": metadata},
                vector=vector)])
            
        except Exception as e:
            self.logger.error(f"Error while inserting batch: {e}")
            return False
        
        return True


            

    def insert_many(self, collection_name: str, texts: list, 
                          vectors: list, metadata: list = None, 
                          record_ids: list = None, batch_size: int = 50):
        
        if metadata is None :
            metadata = [None] * len(texts) #علشان تعرف تعمل لوب عليها بدون ايرورز

        if record_ids is None :
            record_ids = list(range(0,len(texts))) #علشان تعرف تعمل لوب عليها بدون ايرورز

        for i in range(0,len(texts), batch_size): # الاي هتبدأ من الصفر بطول التكستس وهتنط بعدد الباتش سايز
            batch_end = i + batch_size

            batch_texts = texts[i : batch_end] #وعاء مؤقت لنقل البيانات واحدة واحدة حتى لا يحدث انهيار للنظام او تجاوز الليميت
            batch_vectors = vectors[i : batch_end]
            batch_metadata = metadata[i : batch_end]
            batch_record_ids = record_ids[i:batch_end]


            batch_records = [ #تأخذ النص رقم (1) مع الفيكتور رقم (1) مع الميتاداتا رقم (1) وتضعهم في قالب واحد اسمه PointStruct
                models.PointStruct(
                id = batch_record_ids[x],
                payload={"text": batch_texts[x],"metadata": batch_metadata[x]},
                vector=batch_vectors[x])

                for x in range(len(batch_texts))
            ]

            try:
                _ = self.client.upsert(
                collection_name=collection_name,
                points= batch_records
                )
            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False
        
            return True
        
    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):
        results = self.client.query_points(
                        collection_name= collection_name,
                        query=vector, # المتجه الذي تبحث به
                        limit=limit,                # عدد النتائج (Top K)
                        with_payload=True       # لاسترجاع النصوص والميتاداتا
                    )
        
        #لو الريزلتس مش موجودة او اللينث بتاعه بصفر ريتيرن نون 
        if not results.points or len(results.points) == 0 :
            return None 
        #عدي على كل ريزلت و ريتيرن السكيما بتاعت الرتريفد 
        return [ 
            RetrievedDocument(**{ #السكيما مهمة لأننا ممكن مستقبلا نتعامل  مع فيكتور داتا بيز مختلفة لذا ريزلت دوت سكور ممكن مثلا يبقا اسمها حاجة تاني
                "score": result.score,
                "text": result.payload["text"],
                }
            )
            for result in results.points
        ]