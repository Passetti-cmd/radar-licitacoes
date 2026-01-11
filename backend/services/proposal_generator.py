"""
Gerador automático de propostas usando IA
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
from models import Tender, User, Proposal
from datetime import datetime

class ProposalGenerator:
    """Gera propostas comerciais e técnicas automaticamente"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def generate_commercial_proposal(
        self,
        user: User,
        tender: Tender
    ) -> Dict:
        """
        Gera proposta comercial com preços
        
        TODO: Integrar com IA (OpenAI/Claude) para gerar conteúdo inteligente
        Por enquanto gera template básico
        """
        template = f"""
PROPOSTA COMERCIAL

Licitação: {tender.title}
Órgão: {tender.orgao}
Modalidade: {tender.modalidade}
Número do Processo: {tender.numero_processo or 'Não informado'}

OBJETO DA CONTRATAÇÃO
{tender.objeto or 'Não especificado'}

PROPOSTA DA EMPRESA
Empresa: {user.name if hasattr(user, 'name') else 'Sua Empresa'}
Email: {user.email}

VALOR PROPOSTO
R$ [VALOR A SER PREENCHIDO]

CONDIÇÕES DE PAGAMENTO
[CONDIÇÕES A SEREM DEFINIDAS]

PRAZO DE ENTREGA
[PRAZO A SER DEFINIDO]

OBSERVAÇÕES
[OBSERVAÇÕES ADICIONAIS]

Data: {datetime.now().strftime('%d/%m/%Y')}
"""
        
        return {
            "type": "comercial",
            "content": template,
            "tender_id": tender.id,
            "user_id": user.id
        }
    
    def generate_technical_proposal(
        self,
        user: User,
        tender: Tender
    ) -> Dict:
        """
        Gera proposta técnica
        
        TODO: Integrar com IA para análise do edital e geração inteligente
        """
        template = f"""
PROPOSTA TÉCNICA

Licitação: {tender.title}
Órgão: {tender.orgao}

1. APRESENTAÇÃO DA EMPRESA
[Descrição da empresa, histórico, experiência]

2. METODOLOGIA
[Metodologia proposta para execução]

3. EQUIPE TÉCNICA
[Composição da equipe e qualificações]

4. CRONOGRAMA DE EXECUÇÃO
[Cronograma detalhado das atividades]

5. ESPECIFICAÇÕES TÉCNICAS
[Detalhamento técnico da solução proposta]

6. GARANTIAS
[Garantias oferecidas]

Data: {datetime.now().strftime('%d/%m/%Y')}
"""
        
        return {
            "type": "tecnica",
            "content": template,
            "tender_id": tender.id,
            "user_id": user.id
        }
    
    def generate_complete_proposal(
        self,
        user: User,
        tender: Tender
    ) -> Dict:
        """Gera proposta completa (comercial + técnica)"""
        comercial = self.generate_commercial_proposal(user, tender)
        tecnica = self.generate_technical_proposal(user, tender)
        
        complete = f"""
{comercial['content']}

---

{tecnica['content']}
"""
        
        return {
            "type": "completa",
            "content": complete,
            "tender_id": tender.id,
            "user_id": user.id
        }
    
    def generate_document_checklist(self, tender: Tender) -> Dict:
        """Gera checklist de documentos obrigatórios"""
        # Lista padrão de documentos
        documentos = [
            "Proposta Comercial",
            "Proposta Técnica",
            "Declaração de não impedimento",
            "Certidão de regularidade do FGTS",
            "Certidão de regularidade da Receita Federal",
            "Certidão de regularidade do INSS",
            "Alvará de funcionamento",
            "Comprovação de capacidade técnica",
            "Comprovação de capacidade econômico-financeira"
        ]
        
        checklist = "\n".join([f"☐ {doc}" for doc in documentos])
        
        return {
            "type": "checklist",
            "content": f"""
CHECKLIST DE DOCUMENTOS OBRIGATÓRIOS

Licitação: {tender.title}

{checklist}

OBSERVAÇÕES:
- Verificar edital para lista completa de documentos
- Alguns documentos podem variar conforme modalidade
- Manter cópias autenticadas quando necessário
"""
        }
    
    def save_proposal(self, proposal_data: Dict) -> Proposal:
        """Salva proposta no banco"""
        proposal = Proposal(
            user_id=proposal_data["user_id"],
            tender_id=proposal_data["tender_id"],
            type=proposal_data["type"],
            content=proposal_data["content"],
            status="draft"
        )
        
        self.db.add(proposal)
        self.db.commit()
        self.db.refresh(proposal)
        
        return proposal

