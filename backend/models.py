from pydantic import BaseModel

class SearchRequest(BaseModel):
    client_instagram: str
    specialty_id: str

class SearchResponse(BaseModel):
    search_id: str
    status: str
