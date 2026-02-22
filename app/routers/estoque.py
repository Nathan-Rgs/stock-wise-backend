from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user

router = APIRouter(prefix="/estoque", tags=["estoque"])

@router.get("/produtos", response_model=List[schemas.EstoqueProduto])
def read_estoque_produtos(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_estoque_produtos(db)

@router.get("/lotes", response_model=List[schemas.EstoqueLote])
def read_estoque_lotes(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    lotes = db.query(models.Lote).filter(models.Lote.saldo > 0).all()
    result = []
    for lote in lotes:
        status = crud.calculate_validity_status(lote.data_validade)
        result.append({
            "lote_id": lote.id,
            "lote": lote,
            "produto": lote.produto,
            "saldo": lote.saldo,
            "data_validade": lote.data_validade,
            "status_validade": status
        })
    return result
