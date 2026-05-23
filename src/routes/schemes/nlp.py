from pydantic import BaseModel
from typing import Optional

class PushRequest(BaseModel):
    do_reset : Optional[int] = 0
    
class SearchRequest(BaseModel):
    text: str
    limit: Optional[int] = 5
#السكيما وظيفتها تتحقق من المدخلات اللي داخلة للراوتر وهل هي مطابقة للمواصفات ولا لا