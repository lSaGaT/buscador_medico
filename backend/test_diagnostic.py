"""
SCRIPT DE DIAGNÓSTICO - Testa cada etapa do fluxo
1. Busca Meta Ad Library 
2. Instagram Scraping
3. Análise ChatGPT
"""

import asyncio
import sys

async def test_meta_ad_library():
    """Teste 1: Busca na Meta Ad Library"""
    print("\n" + "="*70)
    print("TESTE 1: Meta Ad Library - Busca por 'plastica'")
    print("="*70)
    
    try:
        from scraper import AdLibraryScraper
        
        scraper = AdLibraryScraper(headless=False)  # Não headless para ver o que está acontecendo
        print("[LOG] Iniciando scraper da Ad Library...")
        
        profiles = await scraper.get_active_ads("plastica")
        
        print(f"\n[RESULTADO] Perfis encontrados: {len(profiles)}")
        if profiles:
            print("\nPrimeiros 5 perfis:")
            for i, p in enumerate(profiles[:5], 1):
                print(f"  {i}. @{p['handle']} (fonte: {p['found_in']})")
            return profiles
        else:
            print("[AVISO] Nenhum perfil encontrado na Ad Library")
            return []
            
    except Exception as e:
        print(f"[ERROR] Falha na busca Ad Library: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


async def test_instagram_scraping(handles):
    """Teste 2: Instagram Scraping"""
    print("\n" + "="*70)
    print("TESTE 2: Instagram Scraping - Coletando dados")
    print("="*70)
    
    if not handles:
        print("[AVISO] Sem handles para testar. Execute Teste 1 primeiro.")
        return []
    
    try:
        from scraper import InstagramScraper
        
        scraper = InstagramScraper(headless=False)
        results = []
        
        print(f"[LOG] Testando scraping com os primeiros 3 perfis...")
        
        for profile_ref in handles[:3]:
            handle = profile_ref['handle']
            print(f"\n  Scraping @{handle}...")
            
            try:
                profile_data = await scraper.fetch_profile_data(handle)
                if profile_data:
                    print(f"    ✓ Sucesso! {profile_data.followers} seguidores, {profile_data.posts_count} posts")
                    results.append(profile_data)
                else:
                    print(f"    ✗ Falha ao coletar dados")
                    
            except Exception as e:
                print(f"    ✗ Erro: {str(e)}")
            
            await asyncio.sleep(2)
        
        print(f"\n[RESULTADO] Perfis coletados com sucesso: {len(results)}/3")
        return results
        
    except Exception as e:
        print(f"[ERROR] Falha no Instagram scraping: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


async def test_chatgpt_analysis(profiles):
    """Teste 3: Análise com ChatGPT"""
    print("\n" + "="*70)
    print("TESTE 3: Análise ChatGPT - Validando especialidade")
    print("="*70)
    
    if not profiles:
        print("[AVISO] Sem perfis para analisar.")
        return
    
    try:
        import os
        from scoring import ScoringEngine
        
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_KEY")
        
        if not api_key:
            print("[ERRO] Variável de ambiente OPENAI_API_KEY não configurada!")
            print("Defina: export OPENAI_API_KEY='sua-chave-aqui'")
            return
        
        scoring = ScoringEngine()
        
        print(f"[LOG] Testando análise com ChatGPT para {len(profiles)} perfis...")
        print(f"[API KEY] Usando chave: {api_key[:10]}...")
        
        for profile in profiles[:2]:  # Testa com 2 perfis
            print(f"\n  Analisando @{profile.handle}...")
            print(f"    Bio: {profile.bio[:100]}...")
            
            try:
                result = await scoring.validate_specialty(
                    bio=profile.bio,
                    name=profile.full_name,
                    expected_specialty="plástica"
                )
                
                print(f"    ✓ Resultado: {result}")
                
            except Exception as e:
                print(f"    ✗ Erro na análise: {str(e)}")
        
    except Exception as e:
        print(f"[ERROR] Falha na análise ChatGPT: {str(e)}")
        import traceback
        traceback.print_exc()


async def main():
    """Executa todos os testes"""
    print("\n" + "█"*70)
    print("DIAGNÓSTICO DO SISTEMA - Buscador Médico Ads")
    print("█"*70)
    print("\nEste script testará cada etapa do fluxo:")
    print("  1. Busca Meta Ad Library")
    print("  2. Instagram Scraping")  
    print("  3. Análise ChatGPT")
    print("\nOs testes usarão a especialidade: PLÁSTICA")
    print("=" * 70)
    
    # Teste 1
    profiles_from_ads = await test_meta_ad_library()
    
    # Teste 2
    if profiles_from_ads:
        profiles_data = await test_instagram_scraping(profiles_from_ads)
    else:
        print("\n[SKIP] Saltando Teste 2 (sem dados do Teste 1)")
        profiles_data = []
    
    # Teste 3
    if profiles_data:
        await test_chatgpt_analysis(profiles_data)
    else:
        print("\n[SKIP] Saltando Teste 3 (sem dados do Teste 2)")
    
    print("\n" + "█"*70)
    print("DIAGNÓSTICO CONCLUÍDO")
    print("█"*70)


if __name__ == "__main__":
    asyncio.run(main())
