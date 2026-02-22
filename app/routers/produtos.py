from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user

router = APIRouter(prefix="/produtos", tags=["produtos"])

@router.get("/", response_model=schemas.PaginatedResponse)
def read_produtos(
    skip: int = 0, 
    limit: int = 10, 
    search: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    items, total = crud.get_produtos(db, skip=skip, limit=limit, search=search)
    return {
        "data": items,
        "total": total,
        "page": (skip // limit) + 1,
        "per_page": limit,
        "total_pages": (total + limit - 1) // limit
    }

@router.post("/", response_model=schemas.Produto)
def create_produto(
    produto: schemas.ProdutoCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_produto(db=db, produto=produto)
