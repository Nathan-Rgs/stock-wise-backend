from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/produtos", tags=["produtos"])

@router.get("/", response_model=schemas.PaginatedResponse[schemas.Produto])
def read_produtos(
    page: int = 1, 
    per_page: int = 10, 
    search: Optional[str] = None,
    tipo: Optional[str] = None,
    ativo: Optional[bool] = None,
    controlado_por_lote: Optional[bool] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_produtos(
        db, 
        empresa_id=empresa_id, 
        page=page, 
        per_page=per_page, 
        search=search, 
        tipo=tipo, 
        ativo=ativo, 
        controlado_por_lote=controlado_por_lote
    )
    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.post("/", response_model=schemas.Produto)
def create_produto(
    produto: schemas.ProdutoCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_produto(db=db, produto=produto, empresa_id=empresa_id)
