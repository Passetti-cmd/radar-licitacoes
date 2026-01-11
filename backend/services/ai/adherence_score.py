"""
Sistema de IA para cálculo de Score de Aderência (0-100%)
Analisa CNAE, palavras-chave, histórico e requisitos do edital
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from models import User, Tender, TenderScore, Keyword, UserKeyword, Match

class AdherenceCalculator:
    """Calcula score de aderência entre usuário e licitação"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_score(self, user: User, tender: Tender) -> Dict:
        """
        Calcula score de aderência (0-100%) e retorna explicação
        
        Fatores analisados:
        1. Palavras-chave (40%)
        2. CNAE e categoria (30%)
        3. Localização (10%)
        4. Valor estimado (10%)
        5. Modalidade (10%)
        """
        factors = {}
        total_score = 0.0
        
        # 1. Análise de palavras-chave (40%)
        keyword_score, keyword_explanation = self._analyze_keywords(user, tender)
        factors["keywords"] = {
            "score": keyword_score,
            "weight": 40,
            "explanation": keyword_explanation
        }
        total_score += keyword_score * 0.4
        
        # 2. Análise de CNAE e categoria (30%)
        cnae_score, cnae_explanation = self._analyze_cnae(user, tender)
        factors["cnae"] = {
            "score": cnae_score,
            "weight": 30,
            "explanation": cnae_explanation
        }
        total_score += cnae_score * 0.3
        
        # 3. Análise de localização (10%)
        location_score, location_explanation = self._analyze_location(user, tender)
        factors["location"] = {
            "score": location_score,
            "weight": 10,
            "explanation": location_explanation
        }
        total_score += location_score * 0.1
        
        # 4. Análise de valor (10%)
        value_score, value_explanation = self._analyze_value(user, tender)
        factors["value"] = {
            "score": value_score,
            "weight": 10,
            "explanation": value_explanation
        }
        total_score += value_score * 0.1
        
        # 5. Análise de modalidade (10%)
        modality_score, modality_explanation = self._analyze_modality(user, tender)
        factors["modality"] = {
            "score": modality_score,
            "weight": 10,
            "explanation": modality_explanation
        }
        total_score += modality_score * 0.1
        
        # Garante que o score está entre 0 e 100
        final_score = min(100.0, max(0.0, total_score))
        
        # Gera explicação inteligente
        explanation = self._generate_explanation(final_score, factors, tender)
        
        return {
            "score": round(final_score, 2),
            "explanation": explanation,
            "factors": factors
        }
    
    def _analyze_keywords(self, user: User, tender: Tender) -> Tuple[float, str]:
        """Analisa correspondência de palavras-chave (0-100)"""
        # Busca keywords do usuário
        user_keywords = (
            self.db.query(Keyword.keyword)
            .join(UserKeyword)
            .filter(UserKeyword.user_id == user.id)
            .all()
        )
        
        if not user_keywords:
            return 0.0, "Nenhuma palavra-chave cadastrada"
        
        keywords_list = [k.keyword.lower() for k in user_keywords]
        
        # Texto completo para análise
        text_to_analyze = f"{tender.title} {tender.objeto or ''}".lower()
        
        matches = 0
        matched_keywords = []
        
        for keyword in keywords_list:
            if keyword in text_to_analyze:
                matches += 1
                matched_keywords.append(keyword)
        
        if not keywords_list:
            return 0.0, "Nenhuma palavra-chave cadastrada"
        
        score = (matches / len(keywords_list)) * 100
        
        if score > 0:
            explanation = f"Alta correspondência: {len(matched_keywords)} de {len(keywords_list)} palavras-chave encontradas ({', '.join(matched_keywords[:3])})"
        else:
            explanation = "Nenhuma palavra-chave encontrada no edital"
        
        return min(100.0, score), explanation
    
    def _analyze_cnae(self, user: User, tender: Tender) -> Tuple[float, str]:
        """Analisa compatibilidade de CNAE (0-100)"""
        # Mapeamento básico de CNAE para categorias
        cnae_categories = {
            "62": ["software", "sistema", "desenvolvimento", "programação", "ti", "informática"],
            "63": ["internet", "web", "hosting", "cloud"],
            "71": ["arquitetura", "engenharia", "projeto"],
            "72": ["pesquisa", "desenvolvimento", "inovação"],
            "85": ["educação", "ensino", "curso"],
        }
        
        user_cnae = (user.cnae or "").strip()[:2] if user.cnae else None
        
        if not user_cnae:
            return 50.0, "CNAE não informado - análise baseada em palavras-chave"
        
        # Busca categorias relacionadas ao CNAE do usuário
        related_terms = cnae_categories.get(user_cnae, [])
        
        if not related_terms:
            return 50.0, "CNAE não mapeado - análise neutra"
        
        # Analisa se termos relacionados aparecem no edital
        text_to_analyze = f"{tender.title} {tender.objeto or ''}".lower()
        
        matches = sum(1 for term in related_terms if term in text_to_analyze)
        score = min(100.0, (matches / len(related_terms)) * 100) if related_terms else 50.0
        
        if score > 70:
            explanation = f"Alta compatibilidade: CNAE {user_cnae} relacionado ao objeto da licitação"
        elif score > 40:
            explanation = f"Compatibilidade moderada: CNAE {user_cnae} parcialmente relacionado"
        else:
            explanation = f"Baixa compatibilidade: CNAE {user_cnae} não relacionado diretamente"
        
        return score, explanation
    
    def _analyze_location(self, user: User, tender: Tender) -> Tuple[float, str]:
        """Analisa compatibilidade de localização (0-100)"""
        # Se não há informação de localização, retorna neutro
        if not tender.cidade and not tender.estado:
            return 50.0, "Localização não especificada"
        
        # Por enquanto, retorna neutro (pode ser melhorado com preferências do usuário)
        return 50.0, "Análise de localização neutra"
    
    def _analyze_value(self, user: User, tender: Tender) -> Tuple[float, str]:
        """Analisa compatibilidade de valor (0-100)"""
        if not tender.valor_estimado_numerico:
            return 50.0, "Valor não especificado"
        
        # Por enquanto, retorna neutro (pode ser melhorado com histórico)
        return 50.0, "Análise de valor neutra"
    
    def _analyze_modality(self, user: User, tender: Tender) -> Tuple[float, str]:
        """Analisa compatibilidade de modalidade (0-100)"""
        if not tender.modalidade:
            return 50.0, "Modalidade não especificada"
        
        # Modalidades mais comuns para pequenas empresas
        preferred_modalities = ["dispensa", "inexigibilidade", "pregão"]
        
        modality_lower = tender.modalidade.lower()
        score = 100.0 if any(pref in modality_lower for pref in preferred_modalities) else 70.0
        
        explanation = f"Modalidade '{tender.modalidade}' analisada"
        
        return score, explanation
    
    def _generate_explanation(self, score: float, factors: Dict, tender: Tender) -> str:
        """Gera explicação inteligente do score"""
        if score >= 80:
            level = "Alta aderência"
            reason = "Esta licitação apresenta alta compatibilidade com seu perfil."
        elif score >= 60:
            level = "Média aderência"
            reason = "Esta licitação apresenta compatibilidade moderada."
        elif score >= 40:
            level = "Baixa aderência"
            reason = "Esta licitação apresenta baixa compatibilidade."
        else:
            level = "Muito baixa aderência"
            reason = "Esta licitação não é recomendada para seu perfil."
        
        # Adiciona principais fatores
        main_factors = []
        if factors.get("keywords", {}).get("score", 0) > 70:
            main_factors.append("palavras-chave correspondentes")
        if factors.get("cnae", {}).get("score", 0) > 70:
            main_factors.append("CNAE compatível")
        
        if main_factors:
            reason += f" Principais fatores: {', '.join(main_factors)}."
        
        return f"{level} ({score:.1f}%): {reason}"
    
    def save_score(self, user: User, tender: Tender) -> TenderScore:
        """Calcula e salva o score no banco"""
        result = self.calculate_score(user, tender)
        
        # Verifica se já existe score
        existing = (
            self.db.query(TenderScore)
            .filter(
                TenderScore.tender_id == tender.id,
                TenderScore.user_id == user.id
            )
            .first()
        )
        
        if existing:
            existing.score = result["score"]
            existing.explanation = result["explanation"]
            existing.factors = json.dumps(result["factors"])
            existing.updated_at = datetime.utcnow()
            self.db.commit()
            return existing
        else:
            new_score = TenderScore(
                tender_id=tender.id,
                user_id=user.id,
                score=result["score"],
                explanation=result["explanation"],
                factors=json.dumps(result["factors"])
            )
            self.db.add(new_score)
            self.db.commit()
            self.db.refresh(new_score)
            return new_score

