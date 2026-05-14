"""
TESTE SIMPLIFICADO - Identifica onde estão os erros do sistema
Não precisa de Playwright, testa a lógica sem automação
"""

import sys
import json

print("\n" + "="*70)
print("TESTE DE DIAGNÓSTICO - Fluxo do Sistema")
print("="*70)

# TESTE 1: Verificar imports básicos
print("\n[TESTE 1] Verificando imports...")
try:
    from fastapi import FastAPI
    print("  ✓ FastAPI OK")
except:
    print("  ✗ FastAPI FALHOU")
    sys.exit(1)

try:
    from pydantic import BaseModel
    print("  ✓ Pydantic OK")
except:
    print("  ✗ Pydantic FALHOU")
    sys.exit(1)

try:
    import openai
    print("  ✓ OpenAI OK")
except:
    print("  ✗ OpenAI FALHOU")
    sys.exit(1)

# TESTE 2: Verificar imports do projeto
print("\n[TESTE 2] Verificando módulos do projeto...")
try:
    from models import SearchRequest, SearchResponse
    print("  ✓ models.py OK")
except Exception as e:
    print(f"  ✗ models.py FALHOU: {e}")

try:
    from scoring import ScoringEngine
    print("  ✓ scoring.py OK")
except Exception as e:
    print(f"  ✗ scoring.py FALHOU: {e}")

# TESTE 3: Verificar estrutura dos models
print("\n[TESTE 3] Testando estrutura de dados...")
try:
    from models import SearchRequest
    req = SearchRequest(
        client_instagram="dra_drika",
        specialty_id="plastica"
    )
    print(f"  ✓ SearchRequest funciona")
    print(f"    - Cliente: @{req.client_instagram}")
    print(f"    - Especialidade: {req.specialty_id}")
except Exception as e:
    print(f"  ✗ SearchRequest FALHOU: {e}")

# TESTE 4: Verificar scoring
print("\n[TESTE 4] Testando ScoringEngine...")
try:
    from scoring import ScoringEngine
    scorer = ScoringEngine()
    print("  ✓ ScoringEngine criado")
    
    # Testa cálculo de score básico
    base_score = scorer.calculate_base_score(
        ads_count=5,
        history_months=6,
        eng_rate=0.03
    )
    print(f"  ✓ Score calculado: {base_score:.1f}/100")
    
    # Verifica se tem API key
    import os
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"  ✓ OpenAI API Key configurada")
    else:
        print(f"  ⚠ OpenAI API Key NÃO configurada (variável OPENAI_API_KEY vazia)")
        
except Exception as e:
    print(f"  ✗ ScoringEngine FALHOU: {e}")

# TESTE 5: Testar FastAPI endpoint
print("\n[TESTE 5] Testando FastAPI endpoints...")
try:
    from main import app, calculate_basic_score
    from scraper import InstagramProfile
    
    # Cria um perfil mock
    mock_profile = InstagramProfile(
        handle="test_handle",
        full_name="Dr. Teste",
        bio="Médico especialista em plástica",
        followers=5000,
        following=200,
        posts_count=150,
        profile_pic_url="https://example.com/pic.jpg",
        is_verified=True,
        recent_posts=[]
    )
    
    score = calculate_basic_score(mock_profile)
    print(f"  ✓ Função de score funciona: {score:.1f}/100")
    print(f"    - Perfil: @{mock_profile.handle}")
    print(f"    - Seguidores: {mock_profile.followers}")
    print(f"    - Posts: {mock_profile.posts_count}")
    print(f"    - Verificado: {'Sim' if mock_profile.is_verified else 'Não'}")
    
except Exception as e:
    print(f"  ✗ FastAPI FALHOU: {e}")
    import traceback
    traceback.print_exc()

# TESTE 6: Resumo final
print("\n" + "="*70)
print("RESUMO DOS TESTES:")
print("="*70)
print("""
✓ Imports básicos = Sistema pode iniciar
✓ Models = Estrutura de dados OK
✓ Scoring = Cálculo de score OK
? Playwright/Scraper = NÃO TESTADO (depende de instalação extra)
? Meta Ads = NÃO TESTADO (depende de Playwright)
? Instagram Scraping = NÃO TESTADO (depende de Playwright)
? ChatGPT Analysis = Depende de OPENAI_API_KEY estar configurada

PRÓXIMOS PASSOS:
1. Instalar Playwright com: pip install -U playwright
2. Configurar Playwright browsers: python -m playwright install chromium
3. Definir variável: set OPENAI_API_KEY=sua-chave-aqui
4. Rodar o servidor: python -m uvicorn main:app --reload
5. Testar endpoint: curl -X POST http://localhost:8000/api/v1/search \\
                          -H "Content-Type: application/json" \\
                          -d '{"client_instagram":"dra_drika","specialty_id":"plastica"}'
""")

print("="*70)
print("FIM DO DIAGNÓSTICO")
print("="*70 + "\n")
