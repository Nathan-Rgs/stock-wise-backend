from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=schemas.Dashboard)
def read_dashboard(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["ESTOQUE", "LOGISTICA", "FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    return crud.get_dashboard_stats(db, empresa_id=empresa_id)
