import asyncio
from playwright.async_api import async_playwright
import re

async def search_ads_codegen_style(search_term: str = "plastica"):
    """
    Scraper seguindo exatamente os passos do Playwright Codegen.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--no-sandbox'])
        context = await browser.new_context()
        page = await context.new_page()

        try:
            print(f"[INFO] Buscando por: {search_term}")

            # URL com parâmetros corretos (do Codegen)
            url = "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=all"
            print(f"[INFO] Navegando para: {url}")
            await page.goto(url, timeout=30000)
            await asyncio.sleep(3)

            # Passo 1: Tentar clicar no dropdown (selector complexo do Codegen)
            print("[INFO] Tentando abrir dropdown de categoria...")
            try:
                # O Codegen encontrou esse seletor complexo
                dropdown_selector = "#js_r > .x1n2onr6 > .x6s0dn4.x78zum5.x13fuv20 > div:nth-child(2) > .x6s0dn4.x3nfvp2 > .x3nfvp2 > .xtwfq29"
                element = await page.query_selector(dropdown_selector)
                if element:
                    await element.click()
                    print("[OK] Dropdown clicado")
                    await asyncio.sleep(2)
                else:
                    print("[SKIP] Dropdown não encontrado (pode já estar aberto)")
            except Exception as e:
                print(f"[SKIP] Erro ao clicar dropdown: {str(e)}")

            # Passo 2: Selecionar "Todos os anúncios" via get_by_role (do Codegen)
            print("[INFO] Tentando selecionar 'Todos os anúncios'...")
            try:
                # Playwright async usa get_by_role
                todos_radio = page.get_by_role("radio", name="Todos os anúncios")
                if await todos_radio.count() > 0:
                    await todos_radio.check()
                    print("[OK] 'Todos os anúncios' selecionado")
                    await asyncio.sleep(1)
                else:
                    print("[SKIP] Radio não encontrado")
            except Exception as e:
                print(f"[SKIP] Radio: {str(e)}")

            # Passo 3: Clicar na searchbox (do Codegen)
            print("[INFO] Clicando na searchbox...")
            try:
                searchbox = page.get_by_role("searchbox", name="Pesquisar por palavra-chave")
                await searchbox.click()
                print("[OK] Searchbox clicada")
                await asyncio.sleep(1)

                # Passo 4: Preencher com o termo (do Codegen)
                print(f"[INFO] Preenchendo com: {search_term}")
                await searchbox.fill(search_term)
                await asyncio.sleep(1)

                # Passo 5: Clicar em "Pesquise esta frase exata" (do Codegen)
                try:
                    botao_pesquisa = page.get_by_text("Pesquise esta frase exata")
                    await botao_pesquisa.click()
                    print("[OK] Botão 'Pesquise esta frase exata' clicado")
                except:
                    # Se não encontrar o botão, pressiona Enter
                    print("[INFO] Botão não encontrado, pressionando Enter...")
                    await searchbox.press("Enter")

                print("[OK] Busca enviada!")
                await asyncio.sleep(5)

            except Exception as e:
                print(f"[ERROR] Searchbox: {str(e)}")

            # Extrai links do Instagram do HTML
            print("[INFO] Extraindo links do Instagram...")
            content = await page.content()

            # Regex para encontrar Instagram
            ig_pattern = r'instagram\.com\/([a-zA-Z0-9._-]+)'
            handles = set(re.findall(ig_pattern, content))

            # Filtra handles válidos
            valid_handles = []
            for handle in handles:
                if not handle.startswith('p/') and len(handle) > 2 and len(handle) < 30:
                    if handle not in valid_handles:
                        valid_handles.append(handle)

            print(f"[RESULT] Encontrados: {len(valid_handles)} perfis")
            for h in valid_handles[:5]:
                print(f"  - @{h}")

            # Screenshot para debug
            await page.screenshot(path="C:/Users/Lucas/Downloads/buscador-médico-ads/backend/result_screenshot.png")
            print(f"[OK] Screenshot salvo em result_screenshot.png")

            print("\n[INFO] Mantendo página aberta por 10 segundos para inspeção...")
            await asyncio.sleep(10)

            return valid_handles

        except Exception as e:
            print(f"[ERROR] {str(e)}")
            import traceback
            traceback.print_exc()
            return []

        finally:
            await browser.close()

if __name__ == "__main__":
    result = asyncio.run(search_ads_codegen_style("plastica"))
    print(f"\nTotal encontrado: {len(result)}")
