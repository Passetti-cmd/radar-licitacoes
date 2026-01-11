"""
Classe base para scrapers de diferentes portais
Facilita a criação de scrapers para múltiplos portais
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime

class PortalScraper(ABC):
    """Interface base para scrapers de portais de licitações"""
    
    def __init__(self, portal_name: str):
        self.portal_name = portal_name
    
    @abstractmethod
    async def search(self, keyword: str) -> List[Dict]:
        """
        Busca licitações por palavra-chave
        
        Returns:
            Lista de dicionários com dados normalizados
        """
        pass
    
    def normalize_data(self, raw_data: Dict) -> Dict:
        """
        Normaliza dados de diferentes portais para formato único
        
        Formato padrão retornado:
        {
            "titulo": str,
            "objeto": str,
            "orgao": str,
            "numero_processo": str,
            "modalidade": str,
            "valor_estimado": str,
            "valor_estimado_numerico": float,
            "cidade": str,
            "estado": str,
            "situacao": str,
            "date_posted": datetime,
            "data_sessao": datetime,
            "link": str,
            "id_externo": str,  # ID único do portal
            "origin": str
        }
        """
        return {
            "titulo": raw_data.get("titulo", ""),
            "objeto": raw_data.get("objeto", ""),
            "orgao": raw_data.get("orgao", ""),
            "numero_processo": raw_data.get("numero_processo", ""),
            "modalidade": raw_data.get("modalidade", ""),
            "valor_estimado": raw_data.get("valor_estimado", ""),
            "valor_estimado_numerico": self._parse_valor(raw_data.get("valor_estimado", "")),
            "cidade": raw_data.get("cidade", ""),
            "estado": raw_data.get("estado", ""),
            "situacao": raw_data.get("situacao", "aberta"),
            "date_posted": raw_data.get("date_posted"),
            "data_sessao": raw_data.get("data_sessao"),
            "link": raw_data.get("link", ""),
            "id_externo": raw_data.get("id_externo", ""),
            "origin": self.portal_name
        }
    
    def _parse_valor(self, valor_str: str) -> Optional[float]:
        """Converte string de valor para float"""
        if not valor_str:
            return None
        
        # Remove R$, espaços, pontos e substitui vírgula por ponto
        cleaned = (
            valor_str.replace("R$", "")
            .replace(".", "")
            .replace(",", ".")
            .strip()
        )
        
        try:
            return float(cleaned)
        except:
            return None
    
    def _parse_data(self, data_str: str, format: str = "%d/%m/%Y") -> Optional[datetime]:
        """Converte string de data para datetime"""
        if not data_str:
            return None
        
        try:
            return datetime.strptime(data_str, format)
        except:
            return None

