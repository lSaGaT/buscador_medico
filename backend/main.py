from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import asyncio
from scraper import AdLibraryScraper, InstagramScraper, InstagramProfile
from models import SearchRequest, SearchResponse
import uuid

app = FastAPI(title="MedAds Search Engine")

# Configura CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchResult(BaseModel):
    handle: str
    full_name: str
    bio: str
    followers: int
    following: int
    posts_count: int
    profile_pic_url: str
    is_verified: bool
    score: float


class FullSearchResponse(BaseModel):
    search_id: str
    status: str
    profiles_found: int
    results: List[SearchResult]


@app.post("/api/v1/search", response_model=FullSearchResponse)
async def start_search(request: SearchRequest, background_tasks: BackgroundTasks):
    """
    Inicia o processo de busca e scraping.

    1. Busca anúncios ativos na Meta Ad Library
    2. Coleta dados dos perfis do Instagram encontrados
    3. Calcula score de cada perfil
    4. Retorna resultados processados
    """
    search_id = str(uuid.uuid4())

    try:
        print(f"\n{'='*60}")
        print(f"[SEARCH] Iniciando busca ID: {search_id}")
        print(f"   Cliente: @{request.client_instagram}")
        print(f"   Especialidade: {request.specialty_id}")
        print(f"{'='*60}\n")

        # Inicia o scraper da Ad Library (headless=False para ver o navegador)
        ad_scraper = AdLibraryScraper(headless=False)

        # Busca perfis na Ad Library
        print("[PHASE 1] Buscando na Meta Ad Library...")
        found_profiles = await ad_scraper.get_active_ads(request.specialty_id)

        if not found_profiles:
            print("[WARNING] Nenhum perfil encontrado na Ad Library")
            return FullSearchResponse(
                search_id=search_id,
                status="completed",
                profiles_found=0,
                results=[]
            )

        print(f"\n[PHASE 2] Coletando dados de {len(found_profiles)} perfis...")

        # Coleta dados de cada perfil
        ig_scraper = InstagramScraper(headless=True)
        results = []
        processed_handles = set()

        for i, profile_ref in enumerate(found_profiles[:10], 1):  # Limita a 10 para demo
            handle = profile_ref['handle']

            if handle in processed_handles:
                continue

            print(f"\n  [{i}/{min(len(found_profiles), 10)}] Processando @{handle}...")

            try:
                profile_data = await ig_scraper.fetch_profile_data(handle)

                if profile_data:
                    # Calcula score básico
                    score = calculate_basic_score(profile_data)

                    result = SearchResult(
                        handle=profile_data.handle,
                        full_name=profile_data.full_name,
                        bio=profile_data.bio,
                        followers=profile_data.followers,
                        following=profile_data.following,
                        posts_count=profile_data.posts_count,
                        profile_pic_url=profile_data.profile_pic_url,
                        is_verified=profile_data.is_verified,
                        score=score
                    )

                    results.append(result)
                    processed_handles.add(handle)

                    # Delay entre requisições para evitar bloqueio
                    await asyncio.sleep(2)

            except Exception as e:
                print(f"    [ERROR] Erro ao processar @{handle}: {str(e)}")
                continue

        # Ordena por score
        results.sort(key=lambda x: x.score, reverse=True)

        print(f"\n[SUCCESS] Busca concluída!")
        print(f"   Perfis processados: {len(results)}")
        print(f"   Melhor score: {results[0].score if results else 0:.1f}")
        print(f"{'='*60}\n")

        return FullSearchResponse(
            search_id=search_id,
            status="completed",
            profiles_found=len(results),
            results=results
        )

    except Exception as e:
        print(f"\n[ERROR] Erro na busca: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/health")
def health_check():
    return {"status": "online", "service": "MedAds Search Engine"}


def calculate_basic_score(profile: InstagramProfile) -> float:
    """
    Calcula score base do perfil (0-100).

    Fatores:
    - Seguidores (até 50 pontos)
    - Engajamento (posts/followers ratio, até 30 pontos)
    - Verificação (até 20 pontos)
    """
    score = 0

    # Score de seguidores (log scale)
    if profile.followers > 0:
        import math
        follower_score = min(math.log10(profile.followers + 1) * 10, 50)
        score += follower_score

    # Score de posts (indica atividade)
    if profile.posts_count > 10:
        post_score = min(profile.posts_count / 10, 30)
        score += post_score

    # Bônus por verificação
    if profile.is_verified:
        score += 20

    return min(score, 100)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
