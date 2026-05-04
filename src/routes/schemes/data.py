from pydantic import BaseModel
from typing import Optional

class process_request(BaseModel):
    file_id: str = None
    chunk_size: Optional[int] = 100 #if user didnt write the value put it 100 as a defualt
    overlap_size: Optional[int] = 100
    do_reset: Optional[str] = 0

