import asyncio
from playwright.async_api import async_playwright
import re
import json
from typing import List, Dict

async def search_and_extract(search_term: str = "plastica") -> List[Dict]:
    """
    Scraper que busca na Ad Library e extrai links de Instagram dos cards de anúncios.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--no-sandbox'])
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()

        try:
            print(f"[INFO] Buscando por: {search_term}")

            # URL com parâmetros (do Codegen)
            url = "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=all"
            await page.goto(url, timeout=30000)
            await asyncio.sleep(3)

            # Segue os passos do Codegen
            # 1. Clicar no dropdown
            try:
                dropdown = page.locator("#js_r > .x1n2onr6 > .x6s0dn4.x78zum5.x13fuv20 > div:nth-child(2) > .x6s0dn4.x3nfvp2 > .x3nfvp2 > .xtwfq29")
                if await dropdown.count() > 0:
                    await dropdown.click()
                    print("[OK] Dropdown clicado")
                    await asyncio.sleep(1)
            except:
                print("[SKIP] Dropdown não encontrado")

            # 2. Selecionar "Todos os anúncios"
            try:
                radio = page.get_by_role("radio", name="Todos os anúncios")
                if await radio.count() > 0:
                    await radio.check()
                    print("[OK] 'Todos os anúncios' selecionado")
                    await asyncio.sleep(1)
            except Exception as e:
                print(f"[SKIP] Radio: {str(e)}")

            # 3. Clicar e preencher searchbox
            try:
                searchbox = page.get_by_role("searchbox", name="Pesquisar por palavra-chave")
                await searchbox.click()
                await asyncio.sleep(0.5)
                await searchbox.fill(search_term)
                await asyncio.sleep(0.5)

                # 4. Clicar em "Pesquise esta frase exata"
                try:
                    btn_pesquisa = page.get_by_text("Pesquise esta frase exata")
                    if await btn_pesquisa.count() > 0:
                        await btn_pesquisa.click()
                    else:
                        await searchbox.press("Enter")
                except:
                    await searchbox.press("Enter")

                print("[OK] Busca enviada")
                await asyncio.sleep(8)  # Aguarda resultados carregarem

            except Exception as e:
                print(f"[ERROR] Searchbox: {str(e)}")
                import traceback
                traceback.print_exc()

            # EXTRAÇÃO DE LINKS INSTAGRAM - MELHORADO
            print("[INFO] Extraindo links de Instagram dos anúncios...")

            # Método 1: Buscar links via JavaScript nos cards
            instagram_handles = await page.evaluate('''
                () => {
                    const handles = new Set();
                    const cards = document.querySelectorAll('[href*="instagram"], [onclick*="instagram"]');

                    cards.forEach(el => {
                        const href = el.href || el.getAttribute('href') || el.getAttribute('onclick');
                        if (href && href.includes('instagram.com')) {
                            // Extrai handle do link
                            const match = href.match(/instagram\.com\/([a-zA-Z0-9._-]+)/);
                            if (match) {
                                handles.add(match[1]);
                            }
                        }
                    });

                    // Também procura texto que contenha @ seguido de nome
                    const allText = document.body.innerText;
                    const atMentions = allText.match(/@([a-zA-Z0-9._-]+)/g);
                    if (atMentions) {
                        atMentions.forEach(m => {
                            if (m.length > 2 && m.length < 30) {
                                handles.add(m.substring(1)); // Remove o @
                            }
                        });
                    }

                    return Array.from(handles);
                }
            ''')

            print(f"[RESULT] JavaScript encontrou: {len(instagram_handles)} handles")

            # Método 2: Regex no HTML completo (backup)
            if not instagram_handles:
                content = await page.content()
                handles = re.findall(r'instagram\.com/([a-zA-Z0-9._-]+)', content)
                handles = [h for h in set(handles) if not h.startswith('p/') and len(h) > 2 and len(h) < 30]
                print(f"[RESULT] Regex encontrou: {len(handles)} handles")
                instagram_handles = handles

            # Converte para o formato esperado
            profiles = []
            for handle in list(set(instagram_handles))[:15]:  # Limita a 15
                profiles.append({
                    'handle': handle,
                    'source_url': f'https://instagram.com/{handle}',
                    'found_in': 'card_extraction'
                })

            print(f"\n[FINAL] Total de perfis únicos: {len(profiles)}")

            for i, p in enumerate(profiles[:5], 1):
                print(f"  {i}. @{p['handle']}")

            # Screenshot final
            await page.screenshot(path="C:/Users/Lucas/Downloads/buscador-médico-ads/backend/final_result.png")
            print(f"[INFO] Screenshot salvo em final_result.png")

            print("\n[INFO] Página ficará aberta por 15 segundos...")
            await asyncio.sleep(15)

            return profiles

        except Exception as e:
            print(f"[ERROR] {str(e)}")
            import traceback
            traceback.print_exc()
            return []

        finally:
            await browser.close()

if __name__ == "__main__":
    result = asyncio.run(search_and_extract("plastica"))
    print(f"\n=== FINAL ===")
    print(f"Total: {len(result)} perfis encontrados")
