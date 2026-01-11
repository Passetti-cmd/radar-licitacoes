"""
Scraper para ComprasNet (estrutura básica - precisa implementação completa)
"""
from typing import List, Dict
from .portal_base import PortalScraper

class ComprasNetScraper(PortalScraper):
    """Scraper para ComprasNet"""
    
    def __init__(self):
        super().__init__("ComprasNet")
    
    async def search(self, keyword: str) -> List[Dict]:
        """
        TODO: Implementar scraping do ComprasNet
        Por enquanto retorna lista vazia
        """
        # Implementação futura
        return []

