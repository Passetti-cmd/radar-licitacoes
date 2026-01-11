from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from dependencies import get_current_user
from models import Keyword, UserKeyword, User
from services.scraper.multi_portal import MultiPortalScraper

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/run-scraper")
async def rodar_scraper(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Busca todas as palavras-chave do usuário
        query = (
            db.query(Keyword.keyword)
            .join(UserKeyword, Keyword.id == UserKeyword.keyword_id)
            .filter(UserKeyword.user_id == current_user.id)
        )
        keywords = [r.keyword for r in query.all()]

        if not keywords:
            raise HTTPException(status_code=400, detail="Nenhuma palavra-chave cadastrada.")

        print(f"🔍 Rodando robô para keywords: {keywords}")
        resultados_totais = []
        
        multi_scraper = MultiPortalScraper()

        for palavra in keywords:
            resultados = await multi_scraper.search_all(palavra)
            print(f"✅ {len(resultados)} resultados para '{palavra}'")
            for r in resultados:
                r["keyword"] = palavra
                resultados_totais.append(r)

        return {
            "status": "ok",
            "palavras_chave": keywords,
            "total_resultados": len(resultados_totais),
            "resultados": resultados_totais[:5]  # só mostra os 5 primeiros pra teste
        }

    except Exception as e:
        print("❌ Erro geral no robô:", e)
        raise HTTPException(status_code=500, detail="Erro ao rodar o robô")
