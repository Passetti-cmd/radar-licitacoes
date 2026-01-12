# backend/routes/licitacoes.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc
from typing import Optional
from datetime import datetime
from database import SessionLocal
from dependencies import get_current_user
from models import User, UserKeyword, Keyword, Tender, Match, UserTenderAction
from services.scraper.multi_portal import MultiPortalScraper
from services.deduplication import DeduplicationService
from services.category_detector import CategoryDetector

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def parse_local(local: str) -> tuple[Optional[str], Optional[str]]:
    """Extrai cidade e estado de uma string 'Cidade/UF'"""
    if not local:
        return None, None
    parts = local.split("/")
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return None, None

def parse_valor(valor_str: str) -> Optional[float]:
    """Converte string de valor (ex: 'R$ 100.000,00') para float"""
    if not valor_str:
        return None
    # Remove R$, espaços e pontos, substitui vírgula por ponto
    cleaned = valor_str.replace("R$", "").replace(".", "").replace(",", ".").strip()
    try:
        return float(cleaned)
    except:
        return None

@router.post("")
async def executar_scraper(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Executes the scraper for all user keywords and saves new tenders.
    The scraper handles Windows compatibility automatically.
    """
    try:
        # Busca as keywords do usuário
        user_keywords = (
            db.query(Keyword)
            .join(UserKeyword)
            .filter(UserKeyword.user_id == current_user.id)
            .all()
        )
        
        if not user_keywords:
            return {"message": "Nenhuma palavra-chave cadastrada", "licitacoes": []}

        todas_licitacoes = []
        deduplication = DeduplicationService(db)
        category_detector = CategoryDetector()
        multi_scraper = MultiPortalScraper()
        
        # Busca em todos os portais para cada keyword
        for k in user_keywords:
            # Busca em múltiplos portais simultaneamente
            resultados = await multi_scraper.search_all(k.keyword)
            
            # Remove duplicatas
            resultados = deduplication.deduplicate_list(resultados)
            
            for r in resultados:
                # Verifica se a licitação já existe no banco
                tender_existente = None
                
                # Tenta encontrar por ID externo primeiro (mais confiável)
                if r.get("id_externo"):
                    tender_existente = (
                        db.query(Tender)
                        .filter(
                            Tender.id_pncp == r.get("id_externo"),
                            Tender.origin == r.get("origin", "PNCP")
                        )
                        .first()
                    )
                
                # Se não encontrou por ID, tenta por título + órgão
                if not tender_existente and r.get("titulo") and r.get("orgao"):
                    tender_existente = (
                        db.query(Tender)
                        .filter(
                            Tender.title == r.get("titulo"),
                            Tender.orgao == r.get("orgao")
                        )
                        .first()
                    )
                
                # Se a licitação já existe, usa ela; senão cria nova
                if tender_existente:
                    tender = tender_existente
                    is_new = False
                else:
                    # Detecta categoria automaticamente
                    categoria = category_detector.detect_category(
                        r.get("titulo", ""),
                        r.get("objeto", "")
                    )
                    
                    # Parse local para cidade/estado
                    cidade = r.get("cidade", "")
                    estado = r.get("estado", "")
                    
                    # Parse data
                    date_posted = r.get("date_posted")
                    if isinstance(date_posted, str):
                        try:
                            date_posted = datetime.strptime(date_posted, "%d/%m/%Y")
                        except:
                            date_posted = None
                    
                    tender = Tender(
                        title=r.get("titulo", ""),
                        link=r.get("link", ""),
                        objeto=r.get("objeto", ""),
                        orgao=r.get("orgao", ""),
                        modalidade=r.get("modalidade", ""),
                        numero_processo=r.get("numero_processo", ""),
                        valor_estimado=r.get("valor_estimado", ""),
                        valor_estimado_numerico=r.get("valor_estimado_numerico"),
                        cidade=cidade,
                        estado=estado,
                        situacao=r.get("situacao", "aberta"),
                        id_pncp=r.get("id_externo", ""),
                        id_externo=r.get("id_externo", ""),
                        categoria=categoria,
                        data_sessao=r.get("data_sessao"),
                        ultima_atualizacao=datetime.utcnow(),
                        origin=r.get("origin", "PNCP"),
                        date_posted=date_posted.date() if date_posted and hasattr(date_posted, 'date') else date_posted
                    )
                    db.add(tender)
                    db.commit()
                    db.refresh(tender)
                    is_new = True

                # Verifica se já existe match para este usuário e keyword nesta licitação
                match_existente = (
                    db.query(Match)
                    .filter(
                        Match.tender_id == tender.id,
                        Match.user_id == current_user.id,
                        Match.keyword == k.keyword
                    )
                    .first()
                )
                
                # Cria match apenas se não existir
                if not match_existente:
                    match = Match(
                        tender_id=tender.id,
                        user_id=current_user.id,
                        keyword=k.keyword,
                        notified=False
                    )
                    db.add(match)
                    db.commit()
                
                # Adiciona à lista apenas se for nova ou se criou match novo
                if is_new or not match_existente:
                    todas_licitacoes.append({
                        "id": tender.id,
                        "titulo": tender.title,
                        "link": tender.link,
                        "objeto": tender.objeto,
                        "orgao": tender.orgao,
                        "modalidade": tender.modalidade,
                        "categoria": tender.categoria
                    })

        return {
            "message": f"{len(todas_licitacoes)} novas licitações encontradas",
            "licitacoes": todas_licitacoes
        }

    except Exception as e:
        print("Erro na rota executar_scraper:", e)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recomendadas")
def get_recomendadas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Retorna as melhores licitações baseadas em scoring.
    Scoring considera: número de matches, data recente, valor estimado.
    IMPORTANT: Only returns tenders that have matches for the current user.
    """
    # SECURITY: Check if user has any matches first
    user_matches_count = db.query(func.count(Match.id)).filter(Match.user_id == current_user.id).scalar() or 0
    
    if user_matches_count == 0:
        # User has no matches yet - return empty list
        # They need to add keywords and run the scraper first
        return {"propostas": [], "total": 0, "message": "No matches found. Add keywords and run the scraper to find tenders."}
    
    # Busca licitações que têm matches para o usuário
    # SECURITY: Only get tenders that have matches for this specific user
    subquery = (
        db.query(Match.tender_id, func.count(Match.id).label("matches_count"))
        .filter(Match.user_id == current_user.id)
        .group_by(Match.tender_id)
        .subquery()
    )
    
    # SECURITY FIX: Use inner join to ensure only tenders with matches are returned
    query = (
        db.query(
            Tender,
            func.coalesce(subquery.c.matches_count, 0).label("matches_count")
        )
        .join(subquery, Tender.id == subquery.c.tender_id)  # Inner join - only tenders with matches
        .filter(
            # Exclui licitações ignoradas pelo usuário
            ~db.query(UserTenderAction)
            .filter(
                and_(
                    UserTenderAction.tender_id == Tender.id,
                    UserTenderAction.user_id == current_user.id,
                    UserTenderAction.ignored == True
                )
            ).exists()
        )
        .order_by(
            desc(subquery.c.matches_count),  # Mais matches primeiro
            desc(Tender.date_posted),  # Mais recentes primeiro
            desc(Tender.valor_estimado_numerico)  # Maior valor primeiro
        )
        .limit(limit)
    )
    
    results = []
    for tender, matches_count in query.all():
        results.append({
            "id": tender.id,
            "titulo": tender.title,
            "link": tender.link,  # Link do edital
            "objeto": tender.objeto,  # Descrição/objeto do edital
            "orgao": tender.orgao,
            "modalidade": tender.modalidade,
            "valor_estimado": tender.valor_estimado,
            "valor_estimado_numerico": float(tender.valor_estimado_numerico) if tender.valor_estimado_numerico else None,
            "cidade": tender.cidade,
            "estado": tender.estado,
            "situacao": tender.situacao,
            "date_posted": str(tender.date_posted) if tender.date_posted else None,
            "matches_count": matches_count
        })
    
    return {"propostas": results, "total": len(results)}

@router.post("/create-matches-from-existing")
def create_matches_from_existing_tenders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Creates matches for existing tenders that match user keywords.
    This is useful when a new user wants to see tenders that were already in the database.
    """
    # Get user keywords
    user_keywords = (
        db.query(Keyword)
        .join(UserKeyword)
        .filter(UserKeyword.user_id == current_user.id)
        .all()
    )
    
    if not user_keywords:
        return {
            "message": "No keywords found. Add keywords first.",
            "matches_created": 0
        }
    
    matches_created = 0
    
    # For each keyword, find existing tenders that match
    for keyword_obj in user_keywords:
        keyword = keyword_obj.keyword.lower()
        
        # Search for tenders that contain the keyword in title or objeto
        matching_tenders = (
            db.query(Tender)
            .filter(
                or_(
                    Tender.title.ilike(f"%{keyword}%"),
                    Tender.objeto.ilike(f"%{keyword}%")
                )
            )
            .all()
        )
        
        for tender in matching_tenders:
            # Check if match already exists
            existing_match = (
                db.query(Match)
                .filter(
                    Match.tender_id == tender.id,
                    Match.user_id == current_user.id,
                    Match.keyword == keyword_obj.keyword
                )
                .first()
            )
            
            if not existing_match:
                match = Match(
                    tender_id=tender.id,
                    user_id=current_user.id,
                    keyword=keyword_obj.keyword,
                    notified=False
                )
                db.add(match)
                matches_created += 1
    
    db.commit()
    
    return {
        "message": f"Created {matches_created} matches from existing tenders",
        "matches_created": matches_created
    }

@router.get("/filtradas")
def buscar_filtradas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    palavra_chave: Optional[str] = None,
    orgao: Optional[str] = None,
    categoria: Optional[str] = Query(None, description="Categoria: TI, Saúde, Serviços, Obras, Material, Alimentação"),
    tipo_empresa: Optional[str] = Query(None, description="Tipo: MEI, ME, EPP"),
    estado: Optional[str] = None,
    cidade: Optional[str] = None,
    valor_minimo: Optional[float] = None,
    valor_maximo: Optional[float] = None,
    modalidade: Optional[str] = None,
    situacao: Optional[str] = None,
    ordenar_por: Optional[str] = Query("score", regex="^(score|valor|data)$"),
    ordem: Optional[str] = Query("desc", regex="^(asc|desc)$"),
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(20, ge=1, le=100)
):
    """
    Busca licitações com filtros avançados e paginação.
    """
    # Base query: licitações que têm matches para o usuário
    query = (
        db.query(
            Tender,
            func.count(Match.id).label("matches_count")
        )
        .join(Match, Tender.id == Match.tender_id)
        .filter(Match.user_id == current_user.id)
        .group_by(Tender.id)
    )
    
    # Aplica filtros
    if palavra_chave:
        query = query.filter(
            or_(
                Tender.title.ilike(f"%{palavra_chave}%"),
                Tender.objeto.ilike(f"%{palavra_chave}%")
            )
        )
    
    if orgao:
        query = query.filter(Tender.orgao.ilike(f"%{orgao}%"))
    
    if estado:
        query = query.filter(Tender.estado == estado.upper())
    
    if cidade:
        query = query.filter(Tender.cidade.ilike(f"%{cidade}%"))
    
    if modalidade:
        query = query.filter(Tender.modalidade.ilike(f"%{modalidade}%"))
    
    if situacao:
        query = query.filter(Tender.situacao.ilike(f"%{situacao}%"))
    
    if categoria:
        query = query.filter(Tender.categoria.ilike(f"%{categoria}%"))
    
    # Filtro por tipo de empresa (baseado em modalidade e valor)
    if tipo_empresa:
        if tipo_empresa.upper() == "MEI":
            # MEI geralmente em dispensas e valores menores
            query = query.filter(
                or_(
                    Tender.modalidade.ilike("%dispensa%"),
                    Tender.modalidade.ilike("%inexigibilidade%")
                )
            )
        elif tipo_empresa.upper() == "ME":
            # ME em pregões e valores médios
            query = query.filter(
                or_(
                    Tender.modalidade.ilike("%pregão%"),
                    Tender.modalidade.ilike("%dispensa%")
                )
            )
    
    if valor_minimo is not None:
        query = query.filter(
            or_(
                Tender.valor_estimado_numerico >= valor_minimo,
                Tender.valor_estimado_numerico.is_(None)
            )
        )
    
    if valor_maximo is not None:
        query = query.filter(
            or_(
                Tender.valor_estimado_numerico <= valor_maximo,
                Tender.valor_estimado_numerico.is_(None)
            )
        )
    
    # Exclui ignoradas
    query = query.filter(
        ~db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.tender_id == Tender.id,
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.ignored == True
            )
        ).exists()
    )
    
    # Ordenação
    if ordenar_por == "score":
        order_col = "matches_count"
    elif ordenar_por == "valor":
        order_col = Tender.valor_estimado_numerico
    else:  # data
        order_col = Tender.date_posted
    
    if ordem == "asc":
        query = query.order_by(asc(order_col))
    else:
        query = query.order_by(desc(order_col))
    
    # Paginação
    total = query.count()
    offset = (pagina - 1) * por_pagina
    results = query.offset(offset).limit(por_pagina).all()
    
    licitacoes = []
    for tender, matches_count in results:
        licitacoes.append({
            "id": tender.id,
            "titulo": tender.title,
            "link": tender.link,
            "objeto": tender.objeto,
            "orgao": tender.orgao,
            "modalidade": tender.modalidade,
            "numero_processo": tender.numero_processo,
            "valor_estimado": tender.valor_estimado,
            "valor_estimado_numerico": float(tender.valor_estimado_numerico) if tender.valor_estimado_numerico else None,
            "cidade": tender.cidade,
            "estado": tender.estado,
            "situacao": tender.situacao,
            "id_pncp": tender.id_pncp,
            "date_posted": str(tender.date_posted) if tender.date_posted else None,
            "ultima_atualizacao": str(tender.ultima_atualizacao) if tender.ultima_atualizacao else None,
            "origin": tender.origin,
            "matches_count": matches_count
        })
    
    total_paginas = (total + por_pagina - 1) // por_pagina
    
    return {
        "licitacoes": licitacoes,
        "total": total,
        "pagina": pagina,
        "por_pagina": por_pagina,
        "total_paginas": total_paginas
    }

# ========== ROTAS DE AÇÕES (Favoritar, Arquivar, Ignorar, Notas) ==========

def get_or_create_action(db: Session, user_id: int, tender_id: int) -> UserTenderAction:
    """Obtém ou cria uma ação do usuário para uma licitação"""
    action = (
        db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.user_id == user_id,
                UserTenderAction.tender_id == tender_id
            )
        )
        .first()
    )
    
    if not action:
        action = UserTenderAction(
            user_id=user_id,
            tender_id=tender_id,
            favorited=False,
            archived=False,
            ignored=False
        )
        db.add(action)
        db.commit()
        db.refresh(action)
    
    return action

@router.post("/{tender_id}/favoritar")
def favoritar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marca uma licitação como favorita"""
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    action = get_or_create_action(db, current_user.id, tender_id)
    action.favorited = True
    action.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Licitação favoritada com sucesso"}

@router.delete("/{tender_id}/favoritar")
def desfavoritar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove uma licitação dos favoritos"""
    action = (
        db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.tender_id == tender_id
            )
        )
        .first()
    )
    
    if action:
        action.favorited = False
        action.updated_at = datetime.utcnow()
        db.commit()
    
    return {"message": "Licitação removida dos favoritos"}

@router.post("/{tender_id}/arquivar")
def arquivar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Arquiva uma licitação"""
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    action = get_or_create_action(db, current_user.id, tender_id)
    action.archived = True
    action.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Licitação arquivada com sucesso"}

@router.delete("/{tender_id}/arquivar")
def desarquivar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove uma licitação dos arquivados"""
    action = (
        db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.tender_id == tender_id
            )
        )
        .first()
    )
    
    if action:
        action.archived = False
        action.updated_at = datetime.utcnow()
        db.commit()
    
    return {"message": "Licitação desarquivada com sucesso"}

@router.post("/{tender_id}/ignorar")
def ignorar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marca uma licitação como ignorada"""
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    action = get_or_create_action(db, current_user.id, tender_id)
    action.ignored = True
    action.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Licitação ignorada com sucesso"}

@router.delete("/{tender_id}/ignorar")
def designorar_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove uma licitação dos ignorados"""
    action = (
        db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.tender_id == tender_id
            )
        )
        .first()
    )
    
    if action:
        action.ignored = False
        action.updated_at = datetime.utcnow()
        db.commit()
    
    return {"message": "Licitação removida dos ignorados"}

@router.get("/{tender_id}/acoes")
def obter_acoes_licitacao(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna o status das ações do usuário para uma licitação"""
    action = (
        db.query(UserTenderAction)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.tender_id == tender_id
            )
        )
        .first()
    )
    
    if not action:
        return {
            "favorited": False,
            "archived": False,
            "ignored": False,
            "notes": None
        }
    
    return {
        "favorited": action.favorited,
        "archived": action.archived,
        "ignored": action.ignored,
        "notes": action.notes
    }

@router.put("/{tender_id}/notas")
def atualizar_notas(
    tender_id: int,
    notes: str = Query(..., description="Notas sobre a licitação"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza as notas de uma licitação"""
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    action = get_or_create_action(db, current_user.id, tender_id)
    action.notes = notes
    action.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Notas atualizadas com sucesso"}

# ========== ROTAS DE LISTAGEM (Favoritas, Arquivadas, Ignoradas) ==========

@router.get("/favoritas")
def listar_favoritas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista licitações favoritadas pelo usuário"""
    query = (
        db.query(Tender, UserTenderAction)
        .join(UserTenderAction, Tender.id == UserTenderAction.tender_id)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.favorited == True
            )
        )
        .order_by(desc(UserTenderAction.updated_at))
    )
    
    total = query.count()
    results = query.offset(offset).limit(limit).all()
    
    licitacoes = []
    for tender, action in results:
        licitacoes.append({
            "id": tender.id,
            "titulo": tender.title,
            "link": tender.link,
            "objeto": tender.objeto,
            "orgao": tender.orgao,
            "modalidade": tender.modalidade,
            "valor_estimado": tender.valor_estimado,
            "valor_estimado_numerico": float(tender.valor_estimado_numerico) if tender.valor_estimado_numerico else None,
            "cidade": tender.cidade,
            "estado": tender.estado,
            "situacao": tender.situacao,
            "date_posted": str(tender.date_posted) if tender.date_posted else None,
            "action_created_at": str(action.created_at),
            "notes": action.notes
        })
    
    return {
        "licitacoes": licitacoes,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }

@router.get("/arquivadas")
def listar_arquivadas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista licitações arquivadas pelo usuário"""
    query = (
        db.query(Tender, UserTenderAction)
        .join(UserTenderAction, Tender.id == UserTenderAction.tender_id)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.archived == True
            )
        )
        .order_by(desc(UserTenderAction.updated_at))
    )
    
    total = query.count()
    results = query.offset(offset).limit(limit).all()
    
    licitacoes = []
    for tender, action in results:
        licitacoes.append({
            "id": tender.id,
            "titulo": tender.title,
            "link": tender.link,
            "objeto": tender.objeto,
            "orgao": tender.orgao,
            "modalidade": tender.modalidade,
            "valor_estimado": tender.valor_estimado,
            "valor_estimado_numerico": float(tender.valor_estimado_numerico) if tender.valor_estimado_numerico else None,
            "cidade": tender.cidade,
            "estado": tender.estado,
            "situacao": tender.situacao,
            "date_posted": str(tender.date_posted) if tender.date_posted else None,
            "action_created_at": str(action.created_at),
            "notes": action.notes
        })
    
    return {
        "licitacoes": licitacoes,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }

@router.get("/ignoradas")
def listar_ignoradas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista licitações ignoradas pelo usuário"""
    query = (
        db.query(Tender, UserTenderAction)
        .join(UserTenderAction, Tender.id == UserTenderAction.tender_id)
        .filter(
            and_(
                UserTenderAction.user_id == current_user.id,
                UserTenderAction.ignored == True
            )
        )
        .order_by(desc(UserTenderAction.updated_at))
    )
    
    total = query.count()
    results = query.offset(offset).limit(limit).all()
    
    licitacoes = []
    for tender, action in results:
        licitacoes.append({
            "id": tender.id,
            "titulo": tender.title,
            "link": tender.link,
            "objeto": tender.objeto,
            "orgao": tender.orgao,
            "modalidade": tender.modalidade,
            "valor_estimado": tender.valor_estimado,
            "valor_estimado_numerico": float(tender.valor_estimado_numerico) if tender.valor_estimado_numerico else None,
            "cidade": tender.cidade,
            "estado": tender.estado,
            "situacao": tender.situacao,
            "date_posted": str(tender.date_posted) if tender.date_posted else None,
            "action_created_at": str(action.created_at),
            "notes": action.notes
        })
    
    return {
        "licitacoes": licitacoes,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }
