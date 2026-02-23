from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/movimentacoes", tags=["movimentacoes"])

@router.get("/", response_model=schemas.PaginatedResponse[schemas.MovimentacaoView])
def read_movimentacoes(
    page: int = 1, 
    per_page: int = 10, 
    produto_id: Optional[str] = None,
    lote_id: Optional[str] = None,
    tipo: Optional[str] = None,
    origem: Optional[str] = None,
    cliente_id: Optional[str] = None,
    entrega_id: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_movimentacoes(
        db, 
        empresa_id=empresa_id, 
        page=page, 
        per_page=per_page, 
        produto_id=produto_id, 
        lote_id=lote_id, 
        tipo=tipo, 
        origem=origem,
        cliente_id=cliente_id,
        entrega_id=entrega_id
    )
    
    for item in items:
        if item.usuario:
            item.usuario_nome = item.usuario.nome

    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/", response_model=schemas.Movimentacao)
def create_movimentacao(
    movimentacao: schemas.MovimentacaoCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA"])),
    empresa_id: str = Depends(get_current_tenant)
):
    try:
        return crud.create_movimentacao(db=db, mov=movimentacao, empresa_id=empresa_id, user_id=current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
