# backend/services/scraper/comprasnet.py

import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from ...database import SessionLocal
from ...models import Tender
from datetime import datetime

def scrape_comprasnet():
    db = SessionLocal()
    try:
        url = "https://www.comprasnet.gov.br/Licitacoes/"
        response = requests.get(url)
        if response.status_code == 200:
            # parse HTML
            soup = BeautifulSoup(response.text, "html.parser")
            # Exemplo genérico: supomos que cada edital tá em <div class="edital">
            editais = soup.select("div.edital")
            for e in editais:
                title = e.select_one("h3").get_text()
                link = e.select_one("a")["href"]

                # Verifica se ja existe no DB
                existing = db.query(Tender).filter(Tender.link == link).first()
                if not existing:
                    new_tender = Tender(
                        title=title,
                        link=link,
                        origin="comprasnet",
                        created_at=datetime.utcnow()
                    )
                    db.add(new_tender)
            db.commit()
    finally:
        db.close()
