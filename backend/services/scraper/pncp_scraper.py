"""
Scraper específico para o portal PNCP
"""
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from typing import List, Dict
from datetime import datetime
from .portal_base import PortalScraper

class PNCPScraper(PortalScraper):
    """Scraper para o portal PNCP (Portal Nacional de Contratações Públicas)"""
    
    def __init__(self):
        super().__init__("PNCP")
    
    async def search(self, keyword: str) -> List[Dict]:
        """Busca licitações no PNCP"""
        data = []
        browser = None
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Acessa a página de editais
                await page.goto("https://pncp.gov.br/app/editais", wait_until="networkidle")
                
                # Aguarda campo de busca
                await page.wait_for_selector("#keyword", timeout=10000)
                
                # Preenche e busca
                await page.fill("#keyword", keyword)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(5000)
                
                # Extrai resultados
                cards = await page.query_selector_all("pncp-items-list > div > div")
                
                for card in cards:
                    try:
                        tender_data = await self._extract_card_data(card)
                        if tender_data:
                            normalized = self.normalize_data(tender_data)
                            data.append(normalized)
                    except Exception as e:
                        print(f"Erro ao processar card PNCP: {e}")
                        continue
        
        except Exception as err:
            print(f"Erro geral no scraper PNCP: {err}")
        finally:
            if browser:
                await browser.close()
        
        return data
    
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

