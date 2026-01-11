"""
Sistema inteligente de deduplicação de licitações
"""
from typing import List, Dict
from sqlalchemy.orm import Session
from models import Tender
from difflib import SequenceMatcher

class DeduplicationService:
    """Serviço para detectar e remover licitações duplicadas"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def is_duplicate(self, tender_data: Dict) -> bool:
        """
        Verifica se uma licitação já existe no banco
        
        Estratégias:
        1. ID externo (mais confiável)
        2. Título + Órgão + Data
        3. Similaridade de título (fuzzy matching)
        """
        # 1. Verifica por ID externo
        if tender_data.get("id_externo"):
            existing = (
                self.db.query(Tender)
                .filter(
                    Tender.id_pncp == tender_data["id_externo"],
                    Tender.origin == tender_data.get("origin", "")
                )
                .first()
            )
            if existing:
                return True
        
        # 2. Verifica por título + órgão + data
        if tender_data.get("titulo") and tender_data.get("orgao"):
            existing = (
                self.db.query(Tender)
                .filter(
                    Tender.title == tender_data["titulo"],
                    Tender.orgao == tender_data["orgao"]
                )
                .first()
            )
            if existing:
                return True
        
        # 3. Verifica similaridade de título (fuzzy matching)
        if tender_data.get("titulo"):
            all_tenders = self.db.query(Tender).all()
            for existing in all_tenders:
                similarity = SequenceMatcher(
                    None,
                    tender_data["titulo"].lower(),
                    existing.title.lower()
                ).ratio()
                
                # Se similaridade > 90%, considera duplicado
                if similarity > 0.90:
                    return True
        
        return False
    
    def deduplicate_list(self, tenders: List[Dict]) -> List[Dict]:
        """
        Remove duplicatas de uma lista de licitações
        """
        unique = []
        seen_keys = set()
        
        for tender in tenders:
            # Gera chave única
            if tender.get("id_externo"):
                key = f"{tender['id_externo']}_{tender.get('origin', '')}"
            else:
                key = f"{tender.get('titulo', '')}_{tender.get('orgao', '')}_{tender.get('date_posted', '')}"
            
            key = key.lower().strip()
            
            if key and key not in seen_keys:
                # Verifica também no banco
                if not self.is_duplicate(tender):
                    seen_keys.add(key)
                    unique.append(tender)
        
        return unique

