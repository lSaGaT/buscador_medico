"""
TESTE MÍNIMO - Só testar o scraping básico
"""
import asyncio
from scraper import AdLibraryScraper

async def test_scraping():
    print("\n" + "="*60)
    print("TESTE: Busca Meta Ad Library por 'plastica'")
    print("="*60)
    
    try:
        scraper = AdLibraryScraper(headless=False)
        print("[LOG] Iniciando busca com headless=False para ver o que acontece...")
        print("[LOG] Veja a janela do navegador para acompanhar o processo")
        
        profiles = await scraper.get_active_ads("plastica")
        
        print(f"\n[RESULTADO] Encontrados {len(profiles)} perfis")
        if profiles:
            for i, profile in enumerate(profiles[:10], 1):
                print(f"  {i}. @{profile['handle']} ({profile['found_in']})")
        else:
            print("  ⚠️  Nenhum perfil encontrado - verifique se:")
            print("      1. A página carregou corretamente")
            print("      2. A busca retornou resultados")
            print("      3. Os seletores de link estão corretos")
        
        return profiles
    
    except Exception as e:
        print(f"[ERRO] {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_scraping())
