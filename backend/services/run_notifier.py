import sys
import os
import asyncio
from datetime import datetime

# Garante que o diretório raiz do projeto esteja no path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

# Imports funcionais
from database import SessionLocal
from models import User, Keyword, Tender, Match, UserKeyword
from utils.email import enviar_email
from services.scraper.scraper import buscar_licitacoes

# Flag para desativar envio de e-mails
ENVIAR_EMAIL = False

async def main():
    db = SessionLocal()

    usuarios = db.query(User).all()

    for user in usuarios:
        user_keywords = (
            db.query(Keyword)
            .join(UserKeyword)
            .filter(UserKeyword.user_id == user.id)
            .all()
        )

        for keyword in user_keywords:
            try:
                resultados = await buscar_licitacoes(keyword.keyword)
            except Exception as e:
                print(f"Erro ao buscar licitações para '{keyword.keyword}': {e}")
                continue

            for r in resultados:
                # Verifica se essa licitação já foi salva
                existe = db.query(Tender).filter(Tender.title == r["titulo"]).first()
                if not existe:
                    novo = Tender(
                        title=r["titulo"],
                        link=r.get("link", "#"),
                        date_posted=datetime.utcnow(),
                        origin="PNCP",
                        body=r["objeto"]
                    )
                    db.add(novo)
                    db.commit()
                    db.refresh(novo)

                    match = Match(
                        tender_id=novo.id,
                        user_id=user.id,
                        keyword=keyword.keyword,
                        notified=ENVIAR_EMAIL
                    )
                    db.add(match)
                    db.commit()

                    if ENVIAR_EMAIL:
                        enviar_email(
                            destinatario=user.email,
                            assunto=f"Licitação encontrada: {keyword.keyword}",
                            corpo=f"Nova licitação encontrada!\n\nTítulo: {novo.title}\nLink: {novo.link}"
                        )

    db.close()
    print("Verificação finalizada.")

if __name__ == "__main__":
    asyncio.run(main())
