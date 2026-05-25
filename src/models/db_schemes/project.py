from pydantic import BaseModel, Field, validator
from typing import Optional
from bson import ObjectId

class Project(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    project_id: str  = Field(..., min_length=1)

    @validator('project_id')
    def validate_project_id(cls, value):
        if not value.isalnum():
            raise ValueError('project_id must be alphanumeric ')

        return value 

    class Config: ##بنقوله لو حاجة غريبة عنك متاخدش فبالك علشان بايدانتك بيظهر ايرور مع الاوبجيكت اي دي
        arbitrary_types_allowed = True
    
    @classmethod
    def get_indexes(cls):

        return [
            {
                "key": [ ("project_id", 1)], #1= تصاعدي
                    "name": "project_id_indexes_1",
                    "unique":True

                
            }
        ]