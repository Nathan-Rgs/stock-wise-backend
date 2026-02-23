from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc, or_
from . import models, schemas
from datetime import datetime
from passlib.context import CryptContext
import json

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# User & Auth
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).options(joinedload(models.User.empresas)).filter(models.User.email == email).first()

def get_user(db: Session, user_id: str):
    return db.query(models.User).options(joinedload(models.User.empresas)).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        password_hash=hashed_password,
        nome=user.nome,
        perfil=user.perfil,
        ativo=user.ativo
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Add companies
    if user.empresa_ids:
        empresas = db.query(models.Empresa).filter(models.Empresa.id.in_(user.empresa_ids)).all()
        db_user.empresas = empresas
        db.commit()
        db.refresh(db_user)
    
    return db_user

def update_user_last_access(db: Session, user_id: str):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        user.ultimo_acesso = datetime.utcnow()
        db.commit()

# Empresas
def get_empresa(db: Session, empresa_id: str):
    return db.query(models.Empresa).filter(models.Empresa.id == empresa_id).first()

def get_empresas(db: Session):
    return db.query(models.Empresa).all()

def create_empresa(db: Session, empresa: schemas.EmpresaCreate):
    db_empresa = models.Empresa(**empresa.model_dump())
    db.add(db_empresa)
    db.commit()
    db.refresh(db_empresa)
    return db_empresa

# Generic Pagination Helper
def paginate(query, page=1, per_page=10):
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total

# Produtos
def get_produtos(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, search: str = None, tipo: str = None, ativo: bool = None, controlado_por_lote: bool = None):
    query = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id)
    
    if ativo is not None:
        query = query.filter(models.Produto.ativo == ativo)
    
    if tipo:
        query = query.filter(models.Produto.tipo == tipo)

    if controlado_por_lote is not None:
        query = query.filter(models.Produto.controlado_por_lote == controlado_por_lote)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(or_(models.Produto.nome.ilike(search_filter), models.Produto.codigo.ilike(search_filter)))
    
    return paginate(query, page, per_page)

def create_produto(db: Session, produto: schemas.ProdutoCreate, empresa_id: str):
    # Check uniqueness of codigo per empresa
    existing = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id, models.Produto.codigo == produto.codigo).first()
    if existing:
        raise ValueError(f"Produto com código {produto.codigo} já existe nesta empresa.")
        
    db_produto = models.Produto(**produto.model_dump(), empresa_id=empresa_id)
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto

# Fornecedores
def get_fornecedores(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, search: str = None, ativo: bool = None):
    query = db.query(models.Fornecedor).filter(models.Fornecedor.empresa_id == empresa_id)
    
    if ativo is not None:
        query = query.filter(models.Fornecedor.ativo == ativo)
        
    if search:
        query = query.filter(or_(models.Fornecedor.nome.ilike(f"%{search}%"), models.Fornecedor.cnpj.ilike(f"%{search}%")))
    
    return paginate(query, page, per_page)

def create_fornecedor(db: Session, fornecedor: schemas.FornecedorCreate, empresa_id: str):
    db_fornecedor = models.Fornecedor(**fornecedor.model_dump(), empresa_id=empresa_id)
    db.add(db_fornecedor)
    db.commit()
    db.refresh(db_fornecedor)
    return db_fornecedor

# Clientes
def get_clientes(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, search: str = None, ativo: bool = None):
    query = db.query(models.Cliente).filter(models.Cliente.empresa_id == empresa_id)
    
    if ativo is not None:
        query = query.filter(models.Cliente.ativo == ativo)

    if search:
        query = query.filter(or_(models.Cliente.nome.ilike(f"%{search}%"), models.Cliente.cnpj_cpf.ilike(f"%{search}%")))
    
    return paginate(query, page, per_page)

def create_cliente(db: Session, cliente: schemas.ClienteCreate, empresa_id: str):
    db_cliente = models.Cliente(**cliente.model_dump(), empresa_id=empresa_id)
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

# Lotes
def calculate_validity_status(data_validade: datetime, dias_a_vencer=45):
    if not data_validade:
        return "NO_PRAZO"
    if data_validade.tzinfo is not None:
        data_validade = data_validade.replace(tzinfo=None)
    now = datetime.utcnow()
    diff = (data_validade - now).days
    if diff < 0:
        return "VENCIDO"
    if diff <= dias_a_vencer:
        return "A_VENCER"
    return "NO_PRAZO"

def get_lotes(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, produto_id: str = None, search: str = None, status_operacional: str = None):
    query = db.query(models.Lote).options(joinedload(models.Lote.produto), joinedload(models.Lote.fornecedor)).filter(models.Lote.empresa_id == empresa_id)
    
    if produto_id:
        query = query.filter(models.Lote.produto_id == produto_id)
    
    if status_operacional:
        query = query.filter(models.Lote.status_operacional == status_operacional)
        
    if search:
        query = query.filter(models.Lote.numero_lote.ilike(f"%{search}%"))

    query = query.order_by(models.Lote.data_validade.asc())
    
    return paginate(query, page, per_page)

def create_lote(db: Session, lote: schemas.LoteCreate, empresa_id: str, user_id: str):
    db_lote = models.Lote(
        empresa_id=empresa_id,
        produto_id=lote.produto_id,
        fornecedor_id=lote.fornecedor_id,
        numero_lote=lote.numero_lote,
        nota_fiscal=lote.nota_fiscal,
        data_fabricacao=lote.data_fabricacao,
        data_validade=lote.data_validade,
        observacao=lote.observacao,
        saldo=lote.quantidade_inicial,
        status_operacional="ATIVO" if lote.quantidade_inicial > 0 else "ESGOTADO"
    )
    db.add(db_lote)
    db.commit()
    db.refresh(db_lote)
    
    # Auto movement
    db_mov = models.Movimentacao(
        empresa_id=empresa_id,
        produto_id=lote.produto_id,
        lote_id=db_lote.id,
        tipo="ENTRADA",
        origem="COMPRA",
        quantidade=lote.quantidade_inicial,
        observacao=f"Entrada inicial lote {lote.numero_lote}",
        usuario_id=user_id,
        fornecedor_id=lote.fornecedor_id
    )
    db.add(db_mov)
    db.commit()
    
    return db_lote

# Movimentacoes
def get_movimentacoes(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, 
                      produto_id: str = None, lote_id: str = None, 
                      tipo: str = None, origem: str = None,
                      cliente_id: str = None, entrega_id: str = None):
    
    query = db.query(models.Movimentacao).options(
        joinedload(models.Movimentacao.produto), 
        joinedload(models.Movimentacao.lote),
        joinedload(models.Movimentacao.usuario),
        joinedload(models.Movimentacao.cliente)
    ).filter(models.Movimentacao.empresa_id == empresa_id)
    
    if produto_id: query = query.filter(models.Movimentacao.produto_id == produto_id)
    if lote_id: query = query.filter(models.Movimentacao.lote_id == lote_id)
    if tipo: query = query.filter(models.Movimentacao.tipo == tipo)
    if origem: query = query.filter(models.Movimentacao.origem == origem)
    if cliente_id: query = query.filter(models.Movimentacao.cliente_id == cliente_id)
    if entrega_id: query = query.filter(models.Movimentacao.entrega_id == entrega_id)
        
    query = query.order_by(desc(models.Movimentacao.created_at))
    return paginate(query, page, per_page)

def create_movimentacao(db: Session, mov: schemas.MovimentacaoCreate, empresa_id: str, user_id: str):
    # Logic for stock update
    empresa = db.query(models.Empresa).filter(models.Empresa.id == empresa_id).first()
    
    lote = None
    if mov.lote_id:
        lote = db.query(models.Lote).filter(models.Lote.id == mov.lote_id, models.Lote.empresa_id == empresa_id).first()
        if not lote:
            raise ValueError("Lote não encontrado")
            
        if mov.tipo in ["SAIDA", "CONSUMO"]:
            if lote.saldo < mov.quantidade:
                raise ValueError(f"Saldo insuficiente. Disponível: {lote.saldo}")
                
            # Check validade
            status_val = calculate_validity_status(lote.data_validade)
            if not empresa.config_permitir_saida_vencido and status_val == "VENCIDO":
                raise ValueError("Lote vencido. Saída bloqueada.")
                
            lote.saldo -= mov.quantidade
            if lote.saldo <= 0:
                lote.status_operacional = "ESGOTADO"
        
        elif mov.tipo == "ENTRADA":
            lote.saldo += mov.quantidade
            if lote.status_operacional == "ESGOTADO":
                lote.status_operacional = "ATIVO"
        
        elif mov.tipo == "AJUSTE":
            lote.saldo = mov.quantidade # Assuming simple adjustment to new value? 
            # WAIT, Frontend sends the QUANTITY of the movement, not the new balance usually.
            # But the mock implementation says: "lote.saldo = data.quantidade".
            # So I should follow the mock implementation for AJUSTE.
            lote.saldo = mov.quantidade
            if lote.saldo == 0:
                lote.status_operacional = "ESGOTADO"
            else:
                lote.status_operacional = "ATIVO"

        db.add(lote)
    
    db_mov = models.Movimentacao(
        **mov.model_dump(),
        empresa_id=empresa_id,
        usuario_id=user_id
    )
    db.add(db_mov)
    db.commit()
    db.refresh(db_mov)
    return db_mov

# Motoristas
def get_motoristas(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, search: str = None, ativo: bool = None):
    query = db.query(models.Motorista).filter(models.Motorista.empresa_id == empresa_id)
    if ativo is not None: query = query.filter(models.Motorista.ativo == ativo)
    if search: query = query.filter(or_(models.Motorista.nome.ilike(f"%{search}%"), models.Motorista.cpf.ilike(f"%{search}%")))
    return paginate(query, page, per_page)

def create_motorista(db: Session, motorista: schemas.MotoristaCreate, empresa_id: str):
    db_mot = models.Motorista(**motorista.model_dump(), empresa_id=empresa_id)
    db.add(db_mot)
    db.commit()
    db.refresh(db_mot)
    return db_mot

# Carretas
def get_carretas(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, search: str = None, ativo: bool = None):
    query = db.query(models.Carreta).filter(models.Carreta.empresa_id == empresa_id)
    if ativo is not None: query = query.filter(models.Carreta.ativo == ativo)
    if search: query = query.filter(models.Carreta.placa.ilike(f"%{search}%"))
    return paginate(query, page, per_page)

def create_carreta(db: Session, carreta: schemas.CarretaCreate, empresa_id: str):
    db_car = models.Carreta(**carreta.model_dump(), empresa_id=empresa_id)
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car

# Entregas
def get_entregas(db: Session, empresa_id: str, page: int = 1, per_page: int = 10, 
                 status: str = None, cliente_id: str = None, motorista_id: str = None):
    query = db.query(models.Entrega).filter(models.Entrega.empresa_id == empresa_id)
    if status: query = query.filter(models.Entrega.status == status)
    if cliente_id: query = query.filter(models.Entrega.cliente_id == cliente_id)
    if motorista_id: query = query.filter(models.Entrega.motorista_id == motorista_id)
    query = query.order_by(desc(models.Entrega.created_at))
    return paginate(query, page, per_page)

def create_entrega(db: Session, entrega: schemas.EntregaCreate, empresa_id: str):
    db_ent = models.Entrega(**entrega.model_dump(), empresa_id=empresa_id)
    db.add(db_ent)
    db.commit()
    db.refresh(db_ent)
    return db_ent

# Dashboard
def get_dashboard_stats(db: Session, empresa_id: str):
    # Similar to previous but filtered by empresa_id
    # Calculate Itens Criticos
    produtos = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id, models.Produto.ativo == True).all()
    
    estoque_map = {}
    lotes = db.query(models.Lote).filter(models.Lote.empresa_id == empresa_id).all()
    for l in lotes:
        estoque_map[l.produto_id] = estoque_map.get(l.produto_id, 0) + l.saldo
        
    criticos = 0
    for p in produtos:
        if estoque_map.get(p.id, 0) < p.estoque_minimo:
            criticos += 1
            
    # Vencidos
    vencidos = 0
    a_vencer = 0
    empresa = get_empresa(db, empresa_id)
    dias = empresa.config_dias_avencer if empresa else 45
    
    for l in lotes:
        st = calculate_validity_status(l.data_validade, dias)
        if st == "VENCIDO": vencidos += 1
        elif st == "A_VENCER": a_vencer += 1
        
    # Entregas atrasadas
    now_dt = datetime.utcnow()
    entregas_atrasadas = db.query(models.Entrega).filter(
        models.Entrega.empresa_id == empresa_id,
        models.Entrega.status.in_(["AGENDADA", "EM_TRANSITO"]),
        models.Entrega.data_prevista_entrega < now_dt
    ).count()
    
    entregas_hoje = db.query(models.Entrega).filter(
        models.Entrega.empresa_id == empresa_id,
        func.date(models.Entrega.data_prevista_entrega) == now_dt.date()
    ).count()

    return {
        "itens_criticos": criticos,
        "itens_vencidos": vencidos,
        "itens_a_vencer": a_vencer,
        "total_produtos": len(produtos),
        "entregas_atrasadas": entregas_atrasadas,
        "entregas_hoje": entregas_hoje,
        "top_consumo": [] # Implement if needed
    }

def get_estoque_produtos(db: Session, empresa_id: str):
    produtos = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id, models.Produto.ativo == True).all()
    lotes = db.query(models.Lote).filter(models.Lote.empresa_id == empresa_id).all()
    
    mapa = {}
    for l in lotes:
        mapa[l.produto_id] = mapa.get(l.produto_id, 0) + l.saldo
        
    res = []
    for p in produtos:
        atual = mapa.get(p.id, 0)
        res.append({
            "produto_id": p.id,
            "produto": p,
            "estoque_atual": atual,
            "estoque_minimo": p.estoque_minimo,
            "critico": atual < p.estoque_minimo
        })
    return res

def get_estoque_lotes(db: Session, empresa_id: str):
    lotes = db.query(models.Lote).options(joinedload(models.Lote.produto)).filter(models.Lote.empresa_id == empresa_id).all()
    empresa = get_empresa(db, empresa_id)
    dias = empresa.config_dias_avencer if empresa else 45
    
    res = []
    for l in lotes:
        st = calculate_validity_status(l.data_validade, dias)
        res.append({
            "lote_id": l.id,
            "lote": l,
            "produto": l.produto,
            "saldo": l.saldo,
            "data_validade": l.data_validade,
            "status_validade": st
        })
    return res

# Avisos
def get_avisos(db: Session, empresa_id: str):
    return db.query(models.Aviso).filter(models.Aviso.empresa_id == empresa_id).order_by(desc(models.Aviso.created_at)).all()
