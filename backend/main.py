from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from scraper import AdLibraryScraper, InstagramScraper
from models import SearchRequest, SearchResponse

app = FastAPI(title="MedAds Search Engine")

@app.post("/api/v1/search", response_model=SearchResponse)
async def start_search(request: SearchRequest, background_tasks: BackgroundTasks):
    """
    Inicia o processo de busca assíncrona.
    1. Verifica cache no Supabase
    2. Se necessário, dispara workers de scraping
    3. Retorna ID da busca para acompanhamento via Realtime
    """
    # Lógica de orquestração aqui
    return {"search_id": "...", "status": "pending"}

@app.get("/api/v1/health")
def health_check():
    return {"status": "online"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
