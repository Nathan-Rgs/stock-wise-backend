from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/fornecedores", tags=["fornecedores"])

@router.get("/", response_model=schemas.PaginatedResponse[schemas.Fornecedor])
def read_fornecedores(
    page: int = 1, 
    per_page: int = 10, 
    search: Optional[str] = None,
    ativo: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_fornecedores(db, empresa_id=empresa_id, page=page, per_page=per_page, search=search, ativo=ativo)
    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/", response_model=schemas.Fornecedor)
def create_fornecedor(
    fornecedor: schemas.FornecedorCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_fornecedor(db=db, fornecedor=fornecedor, empresa_id=empresa_id)
