import asyncio
from playwright.async_api import async_playwright
import re
from typing import Dict, List

async def search_ads_library(search_term: str = "plastica") -> List[Dict]:
    """
    Scraper simplificado usando injeção de JavaScript direta.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--no-sandbox'])
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()

        try:
            print(f"[INFO] Navegando para Facebook Ad Library...")
            await page.goto("https://www.facebook.com/ads/library/", timeout=30000)
            await asyncio.sleep(3)

            # Usa JavaScript direto para preencher o campo de busca
            print(f"[INFO] Tentando preencher campo de busca com JavaScript...")

            result = await page.evaluate(f'''
                async () => {{
                    // Procura todos os inputs
                    const inputs = document.querySelectorAll('input[type="text"], input[placeholder]');

                    for (let input of inputs) {{
                        // Tenta focar no campo
                        input.focus();
                        await new Promise(r => setTimeout(r, 100));

                        // Verifica se é o campo correto (tem placeholder com 'pesquisar' ou similar)
                        const placeholder = input.placeholder?.toLowerCase() || '';
                        if (placeholder.includes('pesquisar') || placeholder.includes('search') || placeholder === '') {{
                            // Limpa e preenche
                            input.value = '{search_term}';

                            // Dispara eventos
                            input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                            input.dispatchEvent(new Event('change', {{ bubbles: true }}));

                            console.log('Campo preenchido:', {{ value: input.value, placeholder: input.placeholder }});

                            // Pressiona Enter
                            const enterEvent = new KeyboardEvent('keydown', {{ key: 'Enter', keyCode: 13, bubbles: true }});
                            input.dispatchEvent(enterEvent);

                            return {{ success: true, placeholder: input.placeholder }};
                        }}
                    }}

                    return {{ success: false, message: 'Campo nao encontrado' }};
                }}
            ''')

            print(f"[RESULT] JavaScript retornou: {result}")

            if result.get('success'):
                print("[OK] Campo preenchido, aguardando resultados...")
                await asyncio.sleep(5)
            else:
                print(f"[WARN] {result.get('message')}")

            # Extrai links de Instagram do HTML
            print("[INFO] Extraindo links do Instagram...")
            content = await page.content()

            # Regex para encontrar Instagram
            ig_handles = set()

            # Padrão 1: URLs completas
            for match in re.finditer(r'instagram\.com/([a-zA-Z0-9._-]+)', content):
                handle = match.group(1)
                if not handle.startswith('p/') and len(handle) > 2 and len(handle) < 30:
                    ig_handles.add(handle)

            # Padrão 2: @mentions
            for match in re.finditer(r'@([a-zA-Z0-9._-]+)', content):
                handle = match.group(1)
                if len(handle) > 2 and len(handle) < 30:
                    ig_handles.add(handle)

            profiles = []
            for handle in list(ig_handles)[:10]:
                profiles.append({
                    'handle': handle,
                    'source_url': f'https://instagram.com/{handle}',
                    'found_in': 'js_injection'
                })

            print(f"[RESULT] Encontrados: {len(profiles)} perfis")

            # Mantém a página aberta por 10 segundos para você ver
            print("[INFO] Aguardando 10 segundos para você ver a página...")
            await asyncio.sleep(10)

            return profiles

        except Exception as e:
            print(f"[ERROR] {str(e)}")
            import traceback
            traceback.print_exc()
            return []

        finally:
            await browser.close()

# Teste direto
if __name__ == "__main__":
    profiles = asyncio.run(search_ads_library("plastica"))
    print(f"\nPerfis encontrados: {len(profiles)}")
    for p in profiles:
        print(f"  - @{p['handle']}")
