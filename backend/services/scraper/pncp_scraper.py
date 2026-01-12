"""
PNCP portal-specific scraper
"""
import sys
import asyncio
from concurrent.futures import ThreadPoolExecutor
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright
from typing import List, Dict
from datetime import datetime
from .portal_base import PortalScraper

class PNCPScraper(PortalScraper):
    """Scraper for PNCP portal (Portal Nacional de Contratações Públicas)"""
    
    def __init__(self):
        super().__init__("PNCP")
        self.executor = ThreadPoolExecutor(max_workers=1)
    
    def _search_sync(self, keyword: str) -> List[Dict]:
        """Synchronous search using sync_playwright (for Windows compatibility)"""
        data = []
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Access the tenders page
                page.goto("https://pncp.gov.br/app/editais", wait_until="networkidle", timeout=30000)
                
                # Wait for search field
                page.wait_for_selector("#keyword", timeout=10000)
                
                # Fill and search
                page.fill("#keyword", keyword)
                page.keyboard.press("Enter")
                page.wait_for_timeout(5000)
                
                # Extract results
                cards = page.query_selector_all("pncp-items-list > div > div")
                
                for card in cards:
                    try:
                        tender_data = self._extract_card_data_sync(card, page)
                        if tender_data:
                            normalized = self.normalize_data(tender_data)
                            data.append(normalized)
                    except Exception as e:
                        print(f"Error processing PNCP card: {e}")
                        continue
                
                browser.close()
        except Exception as err:
            print(f"Error in PNCP scraper: {err}")
        
        return data
    
    async def search(self, keyword: str) -> List[Dict]:
        """Search for tenders on PNCP portal"""
        # Use sync_playwright in thread for Windows compatibility
        if sys.platform == "win32":
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(self.executor, self._search_sync, keyword)
            return data
        
        # Linux/Mac - use async_playwright
        data = []
        browser = None
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Access the tenders page
                await page.goto("https://pncp.gov.br/app/editais", wait_until="networkidle", timeout=30000)
                
                # Wait for search field
                await page.wait_for_selector("#keyword", timeout=10000)
                
                # Fill and search
                await page.fill("#keyword", keyword)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(5000)
                
                # Extract results
                cards = await page.query_selector_all("pncp-items-list > div > div")
                
                for card in cards:
                    try:
                        tender_data = await self._extract_card_data(card)
                        if tender_data:
                            normalized = self.normalize_data(tender_data)
                            data.append(normalized)
                    except Exception as e:
                        print(f"Error processing PNCP card: {e}")
                        continue
        
        except Exception as err:
            print(f"Error in PNCP scraper: {err}")
        finally:
            if browser:
                try:
                    await browser.close()
                except:
                    pass
        
        return data
    
    def _extract_card_data_sync(self, card, page) -> Dict:
        """Extract data from a card (synchronous version)"""
        link = card.query_selector("a")
        if not link:
            return None
        
        # Title
        titulo_el = link.query_selector("div.col-md > div:nth-child(1) strong")
        titulo = titulo_el.inner_text() if titulo_el else ""
        
        # ID PNCP
        id_el = link.query_selector("div.col-md > div:nth-child(2) span")
        id_pncp = ""
        if id_el:
            raw_id = id_el.inner_text()
            id_pncp = raw_id.replace("Id contratação PNCP:", "").strip()
        
        # Modality and update
        mod_el = link.query_selector("div.col-md > div:nth-child(3)")
        modalidade = ""
        ultima_atualizacao = ""
        if mod_el:
            texto_mod = mod_el.inner_text()
            if "Modalidade da Contratação:" in texto_mod:
                partes = texto_mod.split("Última Atualização:")
                modalidade = partes[0].replace("Modalidade da Contratação:", "").strip()
                if len(partes) > 1:
                    ultima_atualizacao = partes[1].strip()
        
        # Organization and Location
        org_local_el = link.query_selector("div.col-md > div:nth-child(4)")
        orgao = ""
        local = ""
        cidade = ""
        estado = ""
        
        if org_local_el:
            sub_divs = org_local_el.query_selector_all("div")
            if len(sub_divs) >= 2:
                raw_orgao = sub_divs[0].inner_text()
                orgao = raw_orgao.replace("Órgão:", "").strip()
                raw_local = sub_divs[1].inner_text()
                local = raw_local.replace("Local:", "").strip()
                
                # Parse city/state
                if "/" in local:
                    parts = local.split("/")
                    cidade = parts[0].strip()
                    estado = parts[1].strip() if len(parts) > 1 else ""
        
        # Object
        objeto_el = link.query_selector("div.col-md > span")
        objeto = ""
        if objeto_el:
            raw_objeto = objeto_el.inner_text()
            objeto = raw_objeto.replace("Objeto:", "").strip()
        
        # Link
        href = link.get_attribute("href")
        link_completo = f"https://pncp.gov.br{href}" if href and not href.startswith("http") else href or ""
        
        # Parse date
        date_posted = None
        if ultima_atualizacao:
            try:
                date_posted = datetime.strptime(ultima_atualizacao, "%d/%m/%Y")
            except:
                pass
        
        return {
            "titulo": titulo,
            "objeto": objeto,
            "orgao": orgao,
            "numero_processo": "",
            "modalidade": modalidade,
            "valor_estimado": "",
            "cidade": cidade,
            "estado": estado,
            "situacao": "aberta",
            "date_posted": date_posted,
            "data_sessao": None,
            "link": link_completo,
            "id_externo": id_pncp,
            "origin": "PNCP"
        }
    
    async def _extract_card_data(self, card) -> Dict:
        """Extrai dados de um card de licitação"""
        link = await card.query_selector("a")
        if not link:
            return None
        
        # Título
        titulo_el = await link.query_selector("div.col-md > div:nth-child(1) strong")
        titulo = await titulo_el.inner_text() if titulo_el else ""
        
        # ID PNCP
        id_el = await link.query_selector("div.col-md > div:nth-child(2) span")
        id_pncp = ""
        if id_el:
            raw_id = await id_el.inner_text()
            id_pncp = raw_id.replace("Id contratação PNCP:", "").strip()
        
        # Modalidade e atualização
        mod_el = await link.query_selector("div.col-md > div:nth-child(3)")
        modalidade = ""
        ultima_atualizacao = ""
        if mod_el:
            texto_mod = await mod_el.inner_text()
            if "Modalidade da Contratação:" in texto_mod:
                partes = texto_mod.split("Última Atualização:")
                modalidade = partes[0].replace("Modalidade da Contratação:", "").strip()
                if len(partes) > 1:
                    ultima_atualizacao = partes[1].strip()
        
        # Órgão e Local
        org_local_el = await link.query_selector("div.col-md > div:nth-child(4)")
        orgao = ""
        local = ""
        cidade = ""
        estado = ""
        
        if org_local_el:
            sub_divs = await org_local_el.query_selector_all("div")
            if len(sub_divs) >= 2:
                raw_orgao = await sub_divs[0].inner_text()
                orgao = raw_orgao.replace("Órgão:", "").strip()
                raw_local = await sub_divs[1].inner_text()
                local = raw_local.replace("Local:", "").strip()
                
                # Parse cidade/estado
                if "/" in local:
                    parts = local.split("/")
                    cidade = parts[0].strip()
                    estado = parts[1].strip() if len(parts) > 1 else ""
        
        # Objeto
        objeto_el = await link.query_selector("div.col-md > span")
        objeto = ""
        if objeto_el:
            raw_objeto = await objeto_el.inner_text()
            objeto = raw_objeto.replace("Objeto:", "").strip()
        
        # Link
        href = await link.get_attribute("href")
        link_completo = f"https://pncp.gov.br{href}" if href and not href.startswith("http") else href or ""
        
        # Parse data
        date_posted = None
        if ultima_atualizacao:
            try:
                date_posted = datetime.strptime(ultima_atualizacao, "%d/%m/%Y")
            except:
                pass
        
        return {
            "titulo": titulo,
            "objeto": objeto,
            "orgao": orgao,
            "numero_processo": "",
            "modalidade": modalidade,
            "valor_estimado": "",
            "cidade": cidade,
            "estado": estado,
            "situacao": "aberta",
            "date_posted": date_posted,
            "data_sessao": None,
            "link": link_completo,
            "id_externo": id_pncp,
            "origin": "PNCP"
        }

