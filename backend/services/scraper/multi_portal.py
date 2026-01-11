"""
Scraper multi-portal que coordena busca em vários portais simultaneamente
"""
import asyncio
from typing import List, Dict
from .portal_base import PortalScraper
from .pncp_scraper import PNCPScraper
from .comprasnet_scraper import ComprasNetScraper

class MultiPortalScraper:
    """Coordena scraping em múltiplos portais"""
    
    def __init__(self):
        self.scrapers: List[PortalScraper] = [
            PNCPScraper(),
            # ComprasNetScraper(),  # Descomente quando implementar
            # BLLScraper(),  # A implementar
            # BBScraper(),  # A implementar
            # SACOPScraper(),  # A implementar
        ]
    
    async def search_all(self, keyword: str) -> List[Dict]:
        """
        Busca em todos os portais simultaneamente
        
        Args:
            keyword: Palavra-chave para busca
            
        Returns:
            Lista unificada de licitações de todos os portais
        """
        # Executa busca em paralelo em todos os portais
        tasks = [scraper.search(keyword) for scraper in self.scrapers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combina resultados e remove duplicatas
        all_tenders = []
        for result in results:
            if isinstance(result, Exception):
                print(f"Erro em um scraper: {result}")
                continue
            all_tenders.extend(result)
        
        # Remove duplicatas baseado em título + órgão ou ID externo
        unique_tenders = self._deduplicate(all_tenders)
        
        return unique_tenders
    
    def _deduplicate(self, tenders: List[Dict]) -> List[Dict]:
        """
        Remove licitações duplicadas
        
        Estratégia:
        1. Se tiver id_externo, usa como chave única
        2. Senão, usa título + órgão + data como chave
        """
        seen = set()
        unique = []
        
        for tender in tenders:
            # Gera chave única
            if tender.get("id_externo"):
                key = f"{tender['id_externo']}_{tender.get('origin', '')}"
            else:
                key = f"{tender.get('titulo', '')}_{tender.get('orgao', '')}_{tender.get('date_posted', '')}"
            
            key = key.lower().strip()
            
            if key and key not in seen:
                seen.add(key)
                unique.append(tender)
        
        return unique

