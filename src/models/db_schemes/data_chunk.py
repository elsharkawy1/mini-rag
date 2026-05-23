from pydantic import BaseModel, Field, validator
from typing import Optional
from bson import ObjectId

class DataChunk(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    chunk_text: str  = Field(..., min_length=1)
    chunk_metadata: dict
    chunk_order: int =  Field(..., gt=0)
    chunk_project_id: ObjectId

    

    class Config: ##بنقوله لو حاجة غريبة عنك متاخدش فبالك علشان بايدانتك بيظهر ايرور مع الاوبجيكت اي دي
        arbitrary_types_allowed = True
    
    @classmethod
    def get_indexes(cls):

        return [
            {
                "key": [ ("chunk_project_id", 1)], #1= تصاعدي
                    "name": "chunk_project_id_indexes_1",
                    "unique": False

                
            }
        ]
    
class RetrievedDocument(BaseModel):
        text: str
        score: float