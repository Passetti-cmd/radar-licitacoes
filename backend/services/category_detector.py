"""
Sistema de detecção automática de categorias de licitações
"""
from typing import List, Optional, Dict

class CategoryDetector:
    """Detecta categoria de uma licitação baseado em palavras-chave"""
    
    CATEGORIES = {
        "TI": {
            "keywords": [
                "software", "sistema", "aplicativo", "app", "desenvolvimento",
                "programação", "informática", "computador", "servidor", "rede",
                "internet", "web", "site", "plataforma", "cloud", "nuvem",
                "banco de dados", "database", "api", "ti", "tic", "tecnologia"
            ],
            "description": "Tecnologia da Informação"
        },
        "Saúde": {
            "keywords": [
                "medicamento", "equipamento médico", "hospital", "clínica",
                "saúde", "remédio", "vacina", "exame", "laboratório",
                "material hospitalar", "ambulância", "enfermagem"
            ],
            "description": "Saúde"
        },
        "Serviços": {
            "keywords": [
                "serviço", "manutenção", "limpeza", "segurança", "vigilância",
                "consultoria", "treinamento", "capacitação", "suporte",
                "atendimento", "call center", "telemarketing"
            ],
            "description": "Serviços"
        },
        "Obras": {
            "keywords": [
                "obra", "construção", "reforma", "engenharia", "arquitetura",
                "infraestrutura", "pavimentação", "drenagem", "ponte",
                "edificação", "alvenaria", "instalação elétrica", "hidráulica"
            ],
            "description": "Obras e Construção"
        },
        "Material": {
            "keywords": [
                "material", "equipamento", "mobiliário", "móvel", "cadeira",
                "mesa", "armário", "estante", "papel", "caneta", "impressora"
            ],
            "description": "Materiais e Equipamentos"
        },
        "Alimentação": {
            "keywords": [
                "alimentação", "refeição", "merenda", "café", "lanche",
                "restaurante", "catering", "nutrição"
            ],
            "description": "Alimentação"
        }
    }
    
    def detect_category(self, title: str, objeto: str = "") -> Optional[str]:
        """
        Detecta a categoria de uma licitação
        
        Returns:
            Nome da categoria ou None
        """
        text = f"{title} {objeto}".lower()
        
        category_scores = {}
        
        for category, data in self.CATEGORIES.items():
            score = 0
            for keyword in data["keywords"]:
                if keyword.lower() in text:
                    score += 1
            
            if score > 0:
                category_scores[category] = score
        
        if not category_scores:
            return None
        
        # Retorna categoria com maior score
        return max(category_scores, key=category_scores.get)
    
    def get_all_categories(self) -> List[Dict]:
        """Retorna lista de todas as categorias disponíveis"""
        return [
            {
                "id": cat,
                "name": data["description"],
                "keywords": data["keywords"]
            }
            for cat, data in self.CATEGORIES.items()
        ]

