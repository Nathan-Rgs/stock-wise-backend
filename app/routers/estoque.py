from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant

router = APIRouter(prefix="/estoque", tags=["estoque"])

@router.get("/produtos", response_model=List[schemas.EstoqueProduto])
def read_estoque_produtos(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.get_estoque_produtos(db, empresa_id=empresa_id)

@router.get("/lotes", response_model=List[schemas.EstoqueLote])
def read_estoque_lotes(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.get_estoque_lotes(db, empresa_id=empresa_id)
