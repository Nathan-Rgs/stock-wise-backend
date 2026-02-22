from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user

router = APIRouter(prefix="/lotes", tags=["lotes"])

@router.get("/", response_model=schemas.PaginatedResponse)
def read_lotes(
    skip: int = 0, 
    limit: int = 10, 
    produto_id: Optional[str] = None,
    status_validade: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    items, total = crud.get_lotes(db, skip=skip, limit=limit, produto_id=produto_id, status_validade=status_validade)
    
    # Calculate status_validade for each item before returning
    for item in items:
        item.status_validade = crud.calculate_validity_status(item.data_validade)

    return {
        "data": items,
        "total": total,
        "page": (skip // limit) + 1,
        "per_page": limit,
        "total_pages": (total + limit - 1) // limit
    }

@router.get("/{lote_id}", response_model=schemas.Lote)
def read_lote(lote_id: str, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    db_lote = crud.get_lote(db, lote_id=lote_id)
    if db_lote is None:
        raise HTTPException(status_code=404, detail="Lote not found")
    db_lote.status_validade = crud.calculate_validity_status(db_lote.data_validade)
    return db_lote

@router.post("/", response_model=schemas.Lote)
def create_lote(
    lote: schemas.LoteCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_lote(db=db, lote=lote, user_id=current_user.id)

@router.get("/disponiveis/{produto_id}", response_model=List[schemas.Lote])
def read_lotes_disponiveis(
    produto_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Reuse crud.get_lotes but filter for balance > 0
    # Or make a specific query
    lotes, _ = crud.get_lotes(db, limit=1000, produto_id=produto_id) # limit 1000 for now
    available = [l for l in lotes if l.saldo > 0]
    for l in available:
        l.status_validade = crud.calculate_validity_status(l.data_validade)
    return available
