from datetime import timedelta, datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from .. import crud, schemas, database, models

# Config
SECRET_KEY = "sua_chave_secreta_super_segura_aqui" # Em prod, usar .env
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    print(f"get_current_user called. Token received: {token[:30]}...") # Log token safely
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            print("Email not found in token payload.")
            raise credentials_exception
        print(f"Email from token: {email}")
    except JWTError as e:
        print(f"JWTError decoding token: {e}")
        raise credentials_exception
    
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        print(f"User with email '{email}' not found in database.")
        raise credentials_exception
    
    print(f"User '{user.email}' found successfully. Perfil: {user.perfil}")
    return user

async def get_current_tenant(
    x_tenant: Optional[str] = Header(None, alias="X-Tenant"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(database.get_db)
) -> str:
    """
    Validates if the user has access to the requested tenant.
    Returns the tenant_id (empresa_id).
    """
    if not x_tenant:
         # Check if user has any company, if so return the first one as default?
         # Or return 400? Instructions say "Se o header não vier: retornar 400 com mensagem clara."
         raise HTTPException(status_code=400, detail="Header X-Tenant is required")
         
    # Check if user belongs to this tenant
    # user.empresas is a list of Empresa objects
    # We need to match ID or TipoOperacao?
    # The header usually sends the ID or a code. 
    # Data Implementation says: "X-Tenant: OLEO | FARINHA | GRAXARIA (ou UUID ...)"
    # Let's support both UUID or TipoOperacao matching.
    
    allowed = False
    target_id = None
    
    for emp in current_user.empresas:
        if emp.id == x_tenant or emp.tipo_operacao == x_tenant:
            allowed = True
            target_id = emp.id
            break
            
    if not allowed:
        # If the user is ADMIN, maybe allow all?
        if current_user.perfil == "ADMIN":
            # Need to find the empresa_id for the given code if it's a code
            emp = db.query(models.Empresa).filter((models.Empresa.id == x_tenant) | (models.Empresa.tipo_operacao == x_tenant)).first()
            if emp:
                return emp.id
        
        raise HTTPException(status_code=403, detail="User does not have access to this tenant")
        
    return target_id

def require_roles(allowed_roles: List[str]):
    def role_checker(current_user: models.User = Depends(get_current_user)):
        if current_user.perfil not in allowed_roles and current_user.perfil != "ADMIN":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operação não permitida para seu perfil"
            )
        return current_user
    return role_checker

@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    # Username is email
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not crud.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    crud.update_user_last_access(db, user.id)
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    # Construct UserPublic with empresa_ids
    empresa_ids = [e.id for e in user.empresas]
    user_public = schemas.UserPublic(
        id=user.id,
        email=user.email,
        nome=user.nome,
        perfil=user.perfil,
        ativo=user.ativo,
        empresa_ids=empresa_ids,
        ultimo_acesso=user.ultimo_acesso,
        created_at=user.created_at,
        updated_at=user.updated_at
    )
    
    return {"access_token": access_token, "token_type": "bearer", "user": user_public}

@router.get("/users/me", response_model=schemas.UserPublic)
async def read_users_me(current_user: models.User = Depends(get_current_user)):
    empresa_ids = [e.id for e in current_user.empresas]
    return schemas.UserPublic(
        id=current_user.id,
        email=current_user.email,
        nome=current_user.nome,
        perfil=current_user.perfil,
        ativo=current_user.ativo,
        empresa_ids=empresa_ids,
        ultimo_acesso=current_user.ultimo_acesso,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

@router.post("/auth/login", response_model=schemas.Token)
async def login_json(credentials: schemas.LoginCredentials, db: Session = Depends(database.get_db)):
    """Alternative login endpoint using JSON body for frontend convenience"""
    user = crud.get_user_by_email(db, email=credentials.email)
    if not user or not crud.verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    crud.update_user_last_access(db, user.id)
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    empresa_ids = [e.id for e in user.empresas]
    user_public = schemas.UserPublic(
        id=user.id,
        email=user.email,
        nome=user.nome,
        perfil=user.perfil,
        ativo=user.ativo,
        empresa_ids=empresa_ids,
        ultimo_acesso=user.ultimo_acesso,
        created_at=user.created_at,
        updated_at=user.updated_at
    )
    
    return {"access_token": access_token, "token_type": "bearer", "user": user_public}
