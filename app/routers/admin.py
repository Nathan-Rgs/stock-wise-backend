from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/tenants", response_model=List[schemas.Empresa])
def read_tenants(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.perfil != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso negado")
    return crud.get_empresas(db)

@router.post("/tenants", response_model=schemas.Empresa)
def create_tenant(
    empresa: schemas.EmpresaCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.perfil != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso negado")
    return crud.create_empresa(db, empresa)

@router.get("/users", response_model=List[schemas.UserPublic])
def read_users(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.perfil != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    users = db.query(models.User).all()
    res = []
    for u in users:
        emp_ids = [e.id for e in u.empresas]
        res.append(schemas.UserPublic(
            id=u.id,
            email=u.email,
            nome=u.nome,
            perfil=u.perfil,
            ativo=u.ativo,
            empresa_ids=emp_ids,
            ultimo_acesso=u.ultimo_acesso,
            created_at=u.created_at,
            updated_at=u.updated_at
        ))
    return res

@router.post("/users", response_model=schemas.UserPublic)
def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.perfil != "ADMIN":
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    db_user = crud.create_user(db, user)
    emp_ids = [e.id for e in db_user.empresas]
    return schemas.UserPublic(
        id=db_user.id,
        email=db_user.email,
        nome=db_user.nome,
        perfil=db_user.perfil,
        ativo=db_user.ativo,
        empresa_ids=emp_ids,
        ultimo_acesso=db_user.ultimo_acesso,
        created_at=db_user.created_at,
        updated_at=db_user.updated_at
    )
