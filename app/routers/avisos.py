from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/alerts", tags=["avisos"]) # Frontend calls /api/alerts

@router.get("/", response_model=List[schemas.Aviso])
def read_avisos(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.get_avisos(db, empresa_id=empresa_id)
