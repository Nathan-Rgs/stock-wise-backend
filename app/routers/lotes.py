from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/lotes", tags=["lotes"])

@router.get("/", response_model=schemas.PaginatedResponse[schemas.Lote])
def read_lotes(
    page: int = 1, 
    per_page: int = 10, 
    produto_id: Optional[str] = None,
    search: Optional[str] = None,
    status_operacional: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "FINANCEIRO", "LOGISTICA"])),
    empresa_id: str = Depends(get_current_tenant)
):
    items, total = crud.get_lotes(
        db, 
        empresa_id=empresa_id, 
        page=page, 
        per_page=per_page, 
        produto_id=produto_id, 
        search=search, 
        status_operacional=status_operacional
    )
    
    # Calculate status_validade and enrich
    empresa = crud.get_empresa(db, empresa_id)
    dias = empresa.config_dias_avencer if empresa else 45
    
    for item in items:
        item.status_validade = crud.calculate_validity_status(item.data_validade, dias)

    return {
        "data": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
    }

@router.get("/{lote_id}", response_model=schemas.Lote)
def read_lote(lote_id: str, db: Session = Depends(database.get_db), current_user: models.User = Depends(require_roles(["ESTOQUE", "FINANCEIRO", "LOGISTICA"])), empresa_id: str = Depends(get_current_tenant)):
    db_lote = crud.get_lote(db, lote_id=lote_id)
    if db_lote is None or db_lote.empresa_id != empresa_id:
        raise HTTPException(status_code=404, detail="Lote not found")
        
    empresa = crud.get_empresa(db, empresa_id)
    dias = empresa.config_dias_avencer if empresa else 45
    db_lote.status_validade = crud.calculate_validity_status(db_lote.data_validade, dias)
    return db_lote

@router.post("/", response_model=schemas.Lote)
def create_lote(
    lote: schemas.LoteCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.create_lote(db=db, lote=lote, empresa_id=empresa_id, user_id=current_user.id)

@router.get("/disponiveis/{produto_id}", response_model=List[schemas.Lote])
def read_lotes_disponiveis(
    produto_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    lotes, _ = crud.get_lotes(db, empresa_id=empresa_id, per_page=1000, produto_id=produto_id, status_operacional="ATIVO")
    
    empresa = crud.get_empresa(db, empresa_id)
    dias = empresa.config_dias_avencer if empresa else 45
    
    available = [l for l in lotes if l.saldo > 0]
    for l in available:
        l.status_validade = crud.calculate_validity_status(l.data_validade, dias)
    return available
