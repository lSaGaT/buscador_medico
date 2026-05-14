import asyncio
from playwright.async_api import async_playwright, Page
import random
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class InstagramProfile:
    """Dados coletados de um perfil do Instagram"""
    handle: str
    full_name: str
    bio: str
    followers: int
    following: int
    posts_count: int
    profile_pic_url: str
    is_verified: bool
    recent_posts: List[Dict]


class AdLibraryScraper:
    """
    Motor de busca na Meta Ad Library.
    Utiliza Playwright com evasão de detecção.
    """

    BASE_URL = "https://www.facebook.com/ads/library/"

    # User agents rotativos para evitar detecção
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    ]

    def __init__(self, headless: bool = False):  # Default False para ver o navegador
        self.headless = headless
        self.base_url = self.BASE_URL

    async def _random_delay(self, min_sec: float = 1.5, max_sec: float = 4.0):
        """Delay aleatório para simular comportamento humano"""
        delay = random.uniform(min_sec, max_sec)
        await asyncio.sleep(delay)

    async def _human_like_scroll(self, page: Page):
        """Scroll suave simulando comportamento humano"""
        await page.evaluate("""
            async () => {
                const scrollHeight = document.documentElement.scrollHeight;
                const scrollStep = Math.random() * 200 + 100;
                let currentScroll = 0;

                while (currentScroll < scrollHeight) {
                    currentScroll += scrollStep;
                    window.scrollTo(0, currentScroll);
                    await new Promise(resolve => setTimeout(resolve, Math.random() * 300 + 100));
                }
            }
        """)

    async def get_active_ads(self, search_term: str) -> List[Dict]:
        """
        Busca anúncios ativos na Meta Ad Library.
        """
        async with async_playwright() as p:
            # Inicia browser com configurações básicas
            browser = await p.chromium.launch(
                headless=self.headless,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )

            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={'width': 1920, 'height': 1080},
                locale='pt-BR',
            )

            page = await context.new_page()
            instagram_handles = []

            try:
                print(f"[INFO] Busca por: {search_term}")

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

                # EXTRAÇÃO DE LINKS INSTAGRAM - MELHORADO
                print("[INFO] Extraindo links de Instagram dos anúncios...")

                # Método 1: Buscar links via JavaScript nos cards
                instagram_handles = await page.evaluate('''
                    () => {
                        const handles = new Set();
                        const allElements = document.querySelectorAll('*');

                        // Procura links que contenham instagram.com
                        allElements.forEach(el => {
                            const href = el.href || el.getAttribute('href') || el.getAttribute('onclick') || el.getAttribute('data-href');
                            if (href && href.includes('instagram.com')) {
                                const match = href.match(/instagram\.com\/([a-zA-Z0-9._-]+)/);
                                if (match) {
                                    handles.add(match[1]);
                                }
                            }
                        });

                        // Tenta encontrar elementos com texto @instagram
                        const allText = document.body.innerText;
                        const atPatterns = allText.match(/@([a-zA-Z0-9._-]+)/g) || [];
                        atPatterns.forEach(pattern => {
                            const handle = pattern.substring(1); // Remove o @
                            if (handle.length >= 3 && handle.length <= 30) {
                                handles.add(handle);
                            }
                        });

                        return Array.from(handles);
                    }
                ''')

                print(f"[RESULT] JavaScript encontrou: {len(instagram_handles)} handles")

                # Método 2: Regex no HTML completo (backup)
                if len(instagram_handles) < 3:
                    print("[INFO] Buscando com regex no HTML...")
                    content = await page.content()
                    handles = re.findall(r'instagram\.com\/([a-zA-Z0-9._-]+)', content)
                    handles = [h for h in set(handles) if not h.startswith('p/') and len(h) > 2 and len(h) < 30]
                    instagram_handles.extend(handles)
                    instagram_handles = list(set(instagram_handles))

                # Converte para o formato esperado
                profiles = []
                for handle in instagram_handles[:15]:  # Limita a 15
                    profiles.append({
                        'handle': handle,
                        'source_url': f'https://instagram.com/{handle}',
                        'found_in': 'card_extraction'
                    })

                print(f"\n[FINAL] Total de perfis únicos: {len(profiles)}")

                for i, p in enumerate(profiles[:5], 1):
                    print(f"  {i}. @{p['handle']}")

                # Aguarda um pouco antes de fechar
                await asyncio.sleep(2)

            except Exception as e:
                print(f"[ERROR] {str(e)}")
                import traceback
                traceback.print_exc()

            finally:
                await browser.close()

        return instagram_handles
        """
        Busca anúncios ativos na Meta Ad Library.
        """
        async with async_playwright() as p:
            # Inicia browser com configurações básicas
            browser = await p.chromium.launch(
                headless=self.headless,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )

            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={'width': 1920, 'height': 1080},
                locale='pt-BR',
            )

            page = await context.new_page()
            instagram_handles = []

            try:
                print(f"[INFO] Busca por: {search_term}")
                print(f"[INFO] Navegando para Facebook Ad Library...")

                # URL direta com filtros
                await page.goto("https://www.facebook.com/ads/library/", timeout=30000)
                await asyncio.sleep(3)

                print("[INFO] Pagina carregada, procurando campo de busca...")

                # Tenta encontrar o campo de busca de várias formas
                searchbox = None

                # Tenta 1: placeholder "Pesquisar"
                try:
                    searchbox = await page.wait_for_selector('input[placeholder*="Pesquisar"]', timeout=5000)
                    print("[OK] Campo encontrado via placeholder")
                except:
                    pass

                # Tenta 2: aria-label
                if not searchbox:
                    try:
                        searchbox = await page.wait_for_selector('input[aria-label*="search"]', timeout=5000)
                        print("[OK] Campo encontrado via aria-label")
                    except:
                        pass

                # Tenta 3: type="text"
                if not searchbox:
                    try:
                        inputs = await page.query_selector_all('input[type="text"]')
                        for inp in inputs:
                            placeholder = await inp.get_attribute('placeholder')
                            if placeholder and ('pesquisar' in placeholder.lower() or 'search' in placeholder.lower()):
                                searchbox = inp
                                print(f"[OK] Campo encontrado: {placeholder}")
                                break
                    except:
                        pass

                # Tenta 4: Qualquer input com placeholder
                if not searchbox:
                    try:
                        all_inputs = await page.query_selector_all('input[placeholder]')
                        print(f"[DEBUG] Found {len(all_inputs)} inputs com placeholder")
                        if all_inputs:
                            searchbox = all_inputs[0]
                            placeholder = await searchbox.get_attribute('placeholder')
                            print(f"[OK] Usando primeiro input: {placeholder}")
                    except:
                        pass

                if searchbox:
                    print("[INFO] Preenchendo campo de busca...")
                    await searchbox.click()
                    await asyncio.sleep(1)
                    await searchbox.fill(search_term)
                    await asyncio.sleep(1)

                    print("[INFO] Pressionando Enter...")
                    await searchbox.press('Enter')
                    await asyncio.sleep(5)

                    # Extrai links do Instagram do HTML
                    print("[INFO] Extraindo links do Instagram...")
                    content = await page.content()

                    ig_pattern = r'instagram\.com\/([a-zA-Z0-9._-]+)'
                    handles = re.findall(ig_pattern, content)

                    # Filtra handles válidos
                    seen = set()
                    for handle in handles:
                        if not handle.startswith('p/') and len(handle) > 2 and len(handle) < 30:
                            if handle not in seen:
                                seen.add(handle)
                                instagram_handles.append({
                                    'handle': handle,
                                    'source_url': f'https://instagram.com/{handle}',
                                    'found_in': 'html_extraction'
                                })

                    print(f"[OK] Encontrados {len(instagram_handles)} perfis")

                else:
                    print("[ERROR] Campo de busca nao encontrado")

                # Aguarda um pouco antes de fechar
                await asyncio.sleep(2)

            except Exception as e:
                print(f"[ERROR] Exception: {str(e)}")
                import traceback
                traceback.print_exc()

            finally:
                await browser.close()

        return instagram_handles
        """
        Busca anúncios ativos na Meta Ad Library e extrai links de Instagram.

        Args:
            search_term: Termo de busca (ex: "plástica", "dentista")

        Returns:
            Lista de dicionários com dados dos anúncios encontrados
        """
        async with async_playwright() as p:
            # Inicia browser com configurações anti-bot
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-gpu',
                    '--single-process',
                ]
            )

            context = await browser.new_context(
                user_agent=random.choice(self.USER_AGENTS),
                viewport={'width': 1920, 'height': 1080},
                locale='pt-BR',
                timezone_id='America/Sao_Paulo',
                ignore_https_errors=True,
                extra_http_headers={
                    'Accept-Language': 'pt-BR,pt;q=0.9',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                }
            )

            # Adiciona scripts para evitar detecção
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });

                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });

                Object.defineProperty(navigator, 'languages', {
                    get: () => ['pt-BR', 'pt', 'en-US', 'en']
                });
                
                Object.defineProperty(navigator, 'permissions', {
                    get: () => ({
                        query: () => Promise.resolve({ state: 'granted' })
                    })
                });
            """)

            page = await context.new_page()
            instagram_handles = []

            try:
                print(f"[SEARCH] Navegando para Ad Library com termo: {search_term}")
                try:
                    await page.goto(self.base_url, wait_until='load', timeout=20000)
                except Exception as e:
                    print(f"[WARNING] Timeout na navegação, continuando mesmo assim: {str(e)}")
                    await page.wait_for_timeout(3000)
                
                await self._random_delay(2, 4)

                # Aceita cookies se aparecer
                try:
                    cookie_button = await page.query_selector('button[aria-label*="Accept"]')
                    if cookie_button:
                        await cookie_button.click()
                        await self._random_delay(1, 2)
                except:
                    pass

                # Procura e clica no dropdown de categoria usando JavaScript
                print("[INFO] Abrindo dropdown de categoria...")
                
                try:
                    # Tenta forçar o click com JavaScript já que está disabled
                    await page.evaluate("""
                        () => {
                            // Procura o input com placeholder "Escolha uma categoria"
                            const inputs = document.querySelectorAll('input[placeholder*="Escolha uma categoria"]');
                            if (inputs.length > 0) {
                                inputs[0].disabled = false;
                                inputs[0].click();
                                // Tenta disparar eventos para ativar o dropdown
                                inputs[0].focus();
                                inputs[0].dispatchEvent(new Event('focus', { bubbles: true }));
                                inputs[0].dispatchEvent(new Event('click', { bubbles: true }));
                            }
                        }
                    """)
                    await self._random_delay(1, 2)
                    print("[DEBUG] Dropdown aberto via JavaScript")
                    
                except Exception as e:
                    print(f"[DEBUG] Erro ao abrir dropdown com JS: {str(e)}")

                # Espera um pouco para o dropdown renderizar
                await self._random_delay(1, 2)

                # Procura a opção "Saúde" no dropdown que deve estar visível agora
                print("[INFO] Procurando e selecionando 'Saúde'...")
                try:
                    # Procura por qualquer elemento que contenha exatamente "Saúde"
                    health_found = await page.evaluate("""
                        () => {
                            // Procura elementos visíveis com "Saúde"
                            const elements = document.querySelectorAll('*');
                            for (let el of elements) {
                                // Verifica se o texto é exatamente "Saúde" ou contém
                                if ((el.textContent.trim() === 'Saúde' || el.textContent.includes('Saúde')) && 
                                    el.offsetParent !== null) { // offsetParent null = hidden
                                    
                                    // Se é um label ou input, clica no pai (que é o clicável)
                                    let clickTarget = el;
                                    if (el.tagName === 'LABEL' || el.tagName === 'INPUT' || el.tagName === 'SPAN') {
                                        clickTarget = el.parentElement;
                                    }
                                    
                                    clickTarget.click();
                                    console.log('Clicou em Saúde');
                                    return true;
                                }
                            }
                            return false;
                        }
                    """)
                    
                    if health_found:
                        await self._random_delay(1, 2)
                        print("[DEBUG] ✓ Categoria 'Saúde' selecionada")
                    else:
                        print("[WARNING] Opção 'Saúde' não encontrada, tentando com outro método...")
                        
                        # Tenta clicar em qualquer div/li que contenha "Saúde"
                        elements = await page.query_selector_all('[role="option"], [role="listbox"] > *, div, li')
                        for el in elements:
                            text = await el.text_content()
                            if text and 'Saúde' in text:
                                await el.click()
                                print("[DEBUG] ✓ Categoria 'Saúde' selecionada (method 2)")
                                break
                        
                except Exception as e:
                    print(f"[DEBUG] Erro ao selecionar Saúde: {str(e)}")

                # Agora o campo de busca deve estar visível e clicável
                print("[INFO] Procurando campo de busca da especialidade...")
                
                try:
                    # Procura o input de busca que deve estar visível agora
                    # Depois de selecionar "Saúde", o próximo input deve estar habilitado
                    search_input = page.locator('input[placeholder*="Escolha uma categoria"]').last
                    
                    # Se não encontrar, procura por inputs visíveis
                    count = await search_input.count()
                    if count == 0:
                        search_input = page.locator('input[type="text"]:not([disabled])')
                    
                    input_count = await search_input.count()
                    
                    if input_count > 0:
                        search_input = search_input.last
                        print(f"[DEBUG] ✓ Campo de busca encontrado")
                    else:
                        print("[ERROR] Nenhum input habilitado encontrado")
                        await browser.close()
                        return []
                    
                except Exception as e:
                    print(f"[DEBUG] Erro ao procurar input: {str(e)}")
                    await browser.close()
                    return []

                # Digita termo de busca
                try:
                    await search_input.click()
                    await self._random_delay(0.5, 1)
                    await search_input.type(search_term, delay=100)  # Digita lentamente
                    await self._random_delay(2, 3)
                    print(f"[DEBUG] ✓ Termo '{search_term}' digitado no campo")
                    
                except Exception as e:
                    print(f"[ERROR] Erro ao digitar termo: {str(e)}")

                # Pressiona Enter ou espera sugestões aparecerem
                print("[DEBUG] Pressionando Enter para buscar...")
                try:
                    await search_input.press('Enter')
                except:
                    pass
                
                await self._random_delay(2, 3)

                # Aguarda carregamento dos resultados (com timeout mais curto)
                print("[DEBUG] Aguardando carregamento dos resultados...")
                try:
                    await page.wait_for_load_state('domcontentloaded', timeout=3000)
                except:
                    print("[DEBUG] Timeout na espera, continuando...")
                    pass
                
                await self._random_delay(1, 2)

                # Scroll para carregar mais resultados
                await self._human_like_scroll(page)
                await self._random_delay(2, 3)

                # Extrai links de Instagram dos anúncios
                print("[EXTRACT] Extraindo links de Instagram dos anúncios...")

                # Espera os resultados renderizarem
                await self._random_delay(2, 3)
                
                # Scroll para carregar mais resultados
                print("[DEBUG] Fazendo scroll para carregar mais anúncios...")
                await self._human_like_scroll(page)
                await self._random_delay(2, 3)

                # Tira screenshot dos resultados para debug
                try:
                    await page.screenshot(path="debug_results.png")
                    print("[DEBUG] Screenshot dos resultados salvo em debug_results.png")
                except:
                    pass

                # Procura links de Instagram em diversos seletores
                selectors_to_check = [
                    'a[href*="instagram.com"]',
                    '[data-visualcompletion="media-vc-image"] a',
                    'a[href*="instagram"]',
                    'div[data-testid*="card"] a',
                    'div[role="article"] a[href*="instagram"]',
                ]

                print("[DEBUG] Procurando links nos seletores...")
                for selector in selectors_to_check:
                    try:
                        elements = await page.query_selector_all(selector)
                        
                        if len(elements) > 0:
                            print(f"[DEBUG]  └─ '{selector}': encontrados {len(elements)} elementos")
                        
                        for element in elements:
                            try:
                                href = await element.get_attribute('href')
                                title = await element.get_attribute('title')
                                text = await element.text_content()
                                
                                if href and 'instagram.com' in href:
                                    # Extrai handle do link
                                    handle = self._extract_instagram_handle(href)
                                    if handle and handle not in [h['handle'] for h in instagram_handles]:
                                        instagram_handles.append({
                                            'handle': handle,
                                            'source_url': href,
                                            'found_in': 'ad_library'
                                        })
                                        print(f"    ✓ Encontrado: @{handle} (href: {href[:50]}...)")
                            except:
                                continue
                                
                    except Exception as e:
                        print(f"[DEBUG]  └─ Erro no seletor '{selector}': {str(e)}")
                        continue

                # Procura também usando JavaScript para encontrar todos os links Instagram
                print("[DEBUG] Procurando links Instagram via JavaScript...")
                js_handles = await page.evaluate("""
                    () => {
                        const handles = [];
                        
                        // Procura todos os links que contenham instagram.com
                        const allLinks = document.querySelectorAll('a[href*="instagram.com"]');
                        for (let link of allLinks) {
                            const href = link.getAttribute('href');
                            if (href) {
                                // Extrai o handle da URL
                                const match = href.match(/instagram\\.com\\/([a-zA-Z0-9._-]+)/);
                                if (match && match[1]) {
                                    const handle = match[1];
                                    if (!handle.startsWith('p/') && handle.length > 2) {
                                        handles.push({
                                            handle: handle,
                                            url: href
                                        });
                                    }
                                }
                            }
                        }
                        
                        return [...new Map(handles.map(h => [h.handle, h])).values()];
                    }
                """)
                
                print(f"[DEBUG] JavaScript encontrou {len(js_handles)} handles")
                for h in js_handles:
                    if h['handle'] not in [entry['handle'] for entry in instagram_handles]:
                        instagram_handles.append({
                            'handle': h['handle'],
                            'source_url': h['url'],
                            'found_in': 'js_extraction'
                        })
                        print(f"    ✓ Encontrado (JS): @{h['handle']}")

                # Tenta extrair texto da página e procurar por handles  via regex
                print("[DEBUG] Procurando handles via regex...")
                page_content = await page.content()
                
                # Conta quantas vezes 'instagram.com' aparece na página
                instagram_count = page_content.count('instagram.com')
                print(f"[DEBUG] 'instagram.com' aparece {instagram_count} vezes na página")
                
                import re
                ig_pattern = r'instagram\.com/([a-zA-Z0-9._-]+)'
                found_handles = re.findall(ig_pattern, page_content)
                print(f"[DEBUG] Regex encontrou {len(found_handles)} handles (com possíveis duplicatas)")

                for handle in found_handles:
                    if not handle.startswith('p/') and len(handle) > 2:
                        if handle not in [h['handle'] for h in instagram_handles]:
                            instagram_handles.append({
                                'handle': handle,
                                'source_url': f'https://instagram.com/{handle}',
                                'found_in': 'regex_extraction'
                            })
                            print(f"    ✓ Encontrado (regex): @{handle}")

                await self._random_delay(1, 2)

            except Exception as e:
                print(f"[ERROR] Erro durante scraping: {str(e)}")

            finally:
                await browser.close()

        print(f"[RESULT] Total de perfis únicos encontrados: {len(instagram_handles)}")
        return instagram_handles

    def _extract_instagram_handle(self, url: str) -> Optional[str]:
        """Extrai o handle de um URL do Instagram"""
        try:
            import re
            pattern = r'instagram\.com\/(?:p\/)?(?:@)?([a-zA-Z0-9._-]+)'
            match = re.search(pattern, url)
            if match:
                handle = match.group(1)
                # Filtra URLs de posts
                if not handle.startswith('p/') and len(handle) > 2:
                    return handle
        except:
            pass
        return None


class InstagramScraper:
    """
    Motor de coleta de métricas de perfil público do Instagram.
    """

    def __init__(self, headless: bool = False):  # Default False para ver o navegador
        self.headless = headless
        self.base_url = "https://www.instagram.com"

    async def _random_delay(self, min_sec: float = 1.0, max_sec: float = 3.0):
        """Delay aleatório"""
        delay = random.uniform(min_sec, max_sec)
        await asyncio.sleep(delay)

    async def fetch_profile_data(self, handle: str) -> Optional[InstagramProfile]:
        """
        Coleta dados públicos de um perfil do Instagram.

        Args:
            handle: Nome de usuário do Instagram (sem @)

        Returns:
            InstagramProfile com os dados coletados ou None se falhar
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                ]
            )

            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                locale='pt-BR',
            )

            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)

            page = await context.new_page()
            profile_data = None

            try:
                url = f"{self.base_url}/{handle}/"
                print(f"[PROFILE] Acessando perfil: @{handle}")

                await page.goto(url, wait_until='networkidle', timeout=15000)
                await self._random_delay(2, 4)

                # Tenta extrair dados via metadados da página
                data = await page.evaluate("""
                    () => {
                        // Extrai dados dos metatags
                        const metaOgTitle = document.querySelector('meta[property="og:title"]')?.content;
                        const metaOgDescription = document.querySelector('meta[property="og:description"]')?.content;
                        const metaOgImage = document.querySelector('meta[property="og:image"]')?.content;

                        // Tenta encontrar dados no script do Instagram
                        const scripts = Array.from(document.querySelectorAll('script[type="application/ld+json"]'));
                        let ldData = null;
                        for (const script of scripts) {
                            try {
                                const parsed = JSON.parse(script.textContent);
                                if (parsed) {
                                    ldData = parsed;
                                    break;
                                }
                            } catch {}
                        }

                        return {
                            metaOgTitle,
                            metaOgDescription,
                            metaOgImage,
                            ldData
                        };
                    }
                """)

                # Processa dados dos metatags
                full_name = handle
                bio = ""
                followers = 0
                following = 0
                posts_count = 0
                is_verified = False

                if data['metaOgTitle']:
                    full_name = data['metaOgTitle'].replace('• Instagram', '').strip()
                    if '(' in full_name:
                        parts = full_name.split('(')
                        full_name = parts[0].strip()

                if data['metaOgDescription']:
                    desc = data['metaOgDescription']
                    # Extrai números de seguidores, seguindo, posts
                    import re
                    followers_match = re.search(r'([\d,.KMB]+)\s*Followers?', desc, re.IGNORECASE)
                    following_match = re.search(r'([\d,.KMB]+)\s*Following?', desc, re.IGNORECASE)
                    posts_match = re.search(r'([\d,.KMB]+)\s*Posts?', desc, re.IGNORECASE)

                    if followers_match:
                        followers = self._parse_number(followers_match.group(1))
                    if following_match:
                        following = self._parse_number(following_match.group(1))
                    if posts_match:
                        posts_count = self._parse_number(posts_match.group(1))

                    bio = desc

                profile_pic_url = data.get('metaOgImage', '')

                # Verifica se é verificado
                try:
                    verified_badge = await page.query_selector('[data-testid="verified-icon"]')
                    is_verified = verified_badge is not None
                except:
                    is_verified = False

                # Coleta posts recentes
                recent_posts = await self._fetch_recent_posts(page)

                profile_data = InstagramProfile(
                    handle=handle,
                    full_name=full_name,
                    bio=bio[:500] if bio else "",
                    followers=followers,
                    following=following,
                    posts_count=posts_count,
                    profile_pic_url=profile_pic_url,
                    is_verified=is_verified,
                    recent_posts=recent_posts
                )

                print(f"  [OK] Dados coletados: {followers} seguidores, {posts_count} posts")

                await self._random_delay(1, 2)

            except Exception as e:
                print(f"  [ERROR] Erro ao coletar perfil @{handle}: {str(e)}")

            finally:
                await browser.close()

            return profile_data

    async def _fetch_recent_posts(self, page: Page) -> List[Dict]:
        """Coleta dados dos posts recentes"""
        posts = []

        try:
            # Procura links de posts
            post_links = await page.query_selector_all('a[href*="/p/"]')

            for i, link in enumerate(post_links[:6]):  # Limita a 6 posts
                try:
                    href = await link.get_attribute('href')
                    if href and '/p/' in href:
                        posts.append({
                            'url': f"https://www.instagram.com{href}",
                            'shortcode': href.split('/p/')[1].split('/')[0]
                        })
                except:
                    continue

        except Exception as e:
            print(f"    ⚠️ Erro ao coletar posts: {str(e)}")

        return posts

    def _parse_number(self, num_str: str) -> int:
        """Converte string formatada (1.5K, 2M) para número inteiro"""
        try:
            num_str = num_str.replace(',', '.').replace(' ', '').upper()

            multipliers = {'K': 1000, 'M': 1000000, 'B': 1000000000}

            for suffix, multiplier in multipliers.items():
                if suffix in num_str:
                    return int(float(num_str.replace(suffix, '')) * multiplier)

            return int(float(num_str))
        except:
            return 0
