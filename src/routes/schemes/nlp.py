from pydantic import BaseModel
from typing import Optional

class PushRequest(BaseModel):
    do_reset : Optional[int] = 0

#السكيما وظيفتها تتحقق من المدخلات اللي داخلة للراوتر وهل هي مطابقة للمواصفات ولا لا