import asyncio
from playwright.async_api import async_playwright
import time

async def test():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto('https://www.facebook.com/ads/library/', timeout=60000)
        print('Página carregada!')
        inputs = await page.query_selector_all('input')
        print(f'Inputs encontrados: {len(inputs)}')
        for i, inp in enumerate(inputs[:5]):
            try:
                placeholder = await inp.get_attribute('placeholder')
                print(f'Input {i+1}: placeholder={placeholder}')
            except:
                pass
        time.sleep(10)
        await browser.close()

asyncio.run(test())
