from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/logistica", tags=["logistica"])

# Motoristas
@router.get("/motoristas/", response_model=schemas.PaginatedResponse[schemas.Motorista])
def read_motoristas(
    page: int = 1, 
    per_page: int = 10, 
    search: Optional[str] = None,
    ativo: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA", "FINANCEIRO", "ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_motoristas(db, empresa_id=empresa_id, page=page, per_page=per_page, search=search, ativo=ativo)
    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/motoristas", response_model=schemas.Motorista)
def create_motorista(
    motorista: schemas.MotoristaCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_motorista(db=db, motorista=motorista, empresa_id=empresa_id)

# Carretas
@router.get("/carretas/", response_model=schemas.PaginatedResponse[schemas.Carreta])
def read_carretas(
    page: int = 1, 
    per_page: int = 10, 
    search: Optional[str] = None,
    ativo: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA", "FINANCEIRO", "ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_carretas(db, empresa_id=empresa_id, page=page, per_page=per_page, search=search, ativo=ativo)
    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/carretas", response_model=schemas.Carreta)
def create_carreta(
    carreta: schemas.CarretaCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_carreta(db=db, carreta=carreta, empresa_id=empresa_id)

# Entregas
@router.get("/entregas/", response_model=schemas.PaginatedResponse[schemas.Entrega])
def read_entregas(
    page: int = 1, 
    per_page: int = 10, 
    status: Optional[str] = None,
    cliente_id: Optional[str] = None,
    motorista_id: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA", "FINANCEIRO", "ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_entregas(db, empresa_id=empresa_id, page=page, per_page=per_page, status=status, cliente_id=cliente_id, motorista_id=motorista_id)
    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/entregas", response_model=schemas.Entrega)
def create_entrega(
    entrega: schemas.EntregaCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["LOGISTICA"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_entrega(db=db, entrega=entrega, empresa_id=empresa_id)
