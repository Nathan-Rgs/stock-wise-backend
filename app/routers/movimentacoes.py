from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user

router = APIRouter(prefix="/movimentacoes", tags=["movimentacoes"])

@router.get("/", response_model=schemas.PaginatedResponse)
def read_movimentacoes(
    skip: int = 0, 
    limit: int = 10, 
    produto_id: Optional[str] = None,
    lote_id: Optional[str] = None,
    tipo: Optional[str] = None,
    origem: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    items, total = crud.get_movimentacoes(db, skip=skip, limit=limit, produto_id=produto_id, lote_id=lote_id, tipo=tipo, origem=origem)
    
    # Populate usuario_nome if possible (or frontend fetches user separately)
    # The model has relationship 'usuario', so we can access user.nome
    for item in items:
        if item.usuario:
            item.usuario_nome = item.usuario.nome

    return {
        "data": items,
        "total": total,
        "page": (skip // limit) + 1,
        "per_page": limit,
        "total_pages": (total + limit - 1) // limit
    }

@router.post("/", response_model=schemas.Movimentacao)
def create_movimentacao(
    movimentacao: schemas.MovimentacaoCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    try:
        return crud.create_movimentacao(db=db, mov=movimentacao, user_id=current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
