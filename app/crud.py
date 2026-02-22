from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from . import models, schemas
from datetime import datetime, timedelta
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    pw = user.password
    print("DEBUG password type:", type(pw))
    print("DEBUG password len chars:", len(pw) if isinstance(pw, str) else None)
    print("DEBUG password len bytes:", len(pw.encode("utf-8")) if isinstance(pw, str) else None)
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, password_hash=hashed_password, nome=user.nome)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Produtos
def get_produtos(db: Session, skip: int = 0, limit: int = 10, search: str = None):
    query = db.query(models.Produto).filter(models.Produto.ativo == True)
    if search:
        search_filter = f"%{search}%"
        query = query.filter((models.Produto.nome.ilike(search_filter)) | (models.Produto.codigo.ilike(search_filter)))
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return items, total

def create_produto(db: Session, produto: schemas.ProdutoCreate):
    db_produto = models.Produto(**produto.dict())
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto

# Fornecedores
def get_fornecedores(db: Session, skip: int = 0, limit: int = 10, search: str = None):
    query = db.query(models.Fornecedor).filter(models.Fornecedor.ativo == True)
    if search:
        query = query.filter(models.Fornecedor.nome.ilike(f"%{search}%"))
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return items, total

def create_fornecedor(db: Session, fornecedor: schemas.FornecedorCreate):
    db_fornecedor = models.Fornecedor(**fornecedor.dict())
    db.add(db_fornecedor)
    db.commit()
    db.refresh(db_fornecedor)
    return db_fornecedor

# Lotes
def get_lotes(db: Session, skip: int = 0, limit: int = 10, produto_id: str = None, status_validade: str = None):
    query = db.query(models.Lote).options(joinedload(models.Lote.produto), joinedload(models.Lote.fornecedor))
    
    if produto_id:
        query = query.filter(models.Lote.produto_id == produto_id)
        
    # Validar status no Python ou via SQL complexo?
    # Vamos filtrar depois se precisar, mas idealmente no banco.
    # Por enquanto, retorna tudo e filtra se der, mas status_validade é calculado.
    # Se o frontend manda status_validade, ele quer filtrar.
    
    # Simplificação: retornar lotes com saldo > 0 primeiro ou ordenado por validade
    query = query.order_by(models.Lote.data_validade.asc())

    total = query.count()
    items = query.offset(skip).limit(limit).all()
    
    # Filtragem de status em memória (não ideal para grandes bases, mas ok para MVP)
    if status_validade:
        filtered_items = []
        for item in items:
            status = calculate_validity_status(item.data_validade)
            if status == status_validade:
                filtered_items.append(item)
        return filtered_items, len(filtered_items) # Total ficticio se filtrar em memoria

    return items, total

def get_lote(db: Session, lote_id: str):
    return db.query(models.Lote).options(joinedload(models.Lote.produto), joinedload(models.Lote.fornecedor)).filter(models.Lote.id == lote_id).first()

def calculate_validity_status(data_validade: datetime):
    # Ensure both are naive or both are aware. 
    # Since utcnow() is naive, we make data_validade naive (assuming it's UTC if it came from frontend ISO)
    if data_validade.tzinfo is not None:
        data_validade = data_validade.replace(tzinfo=None)
        
    now = datetime.utcnow()
    # Comparar apenas datas
    diff = (data_validade - now).days
    if diff < 0:
        return "VENCIDO"
    if diff <= 45:
        return "A_VENCER"
    return "NO_PRAZO"

def create_lote(db: Session, lote: schemas.LoteCreate, user_id: str):
    # Criar Lote
    db_lote = models.Lote(
        produto_id=lote.produto_id,
        fornecedor_id=lote.fornecedor_id,
        numero_lote=lote.numero_lote,
        nota_fiscal=lote.nota_fiscal,
        data_fabricacao=lote.data_fabricacao,
        data_validade=lote.data_validade,
        observacao=lote.observacao,
        saldo=lote.quantidade_inicial
    )
    db.add(db_lote)
    db.commit()
    db.refresh(db_lote)
    
    # Criar Movimentação de Entrada Inicial
    db_mov = models.Movimentacao(
        produto_id=lote.produto_id,
        lote_id=db_lote.id,
        tipo="ENTRADA",
        origem="COMPRA",
        quantidade=lote.quantidade_inicial,
        observacao=f"Entrada inicial do lote {lote.numero_lote}",
        usuario_id=user_id
    )
    db.add(db_mov)
    db.commit()
    
    return db_lote

# Movimentações
def get_movimentacoes(db: Session, skip: int = 0, limit: int = 10, 
                      produto_id: str = None, lote_id: str = None, 
                      tipo: str = None, origem: str = None):
    query = db.query(models.Movimentacao)
    
    if produto_id:
        query = query.filter(models.Movimentacao.produto_id == produto_id)
    if lote_id:
        query = query.filter(models.Movimentacao.lote_id == lote_id)
    if tipo:
        query = query.filter(models.Movimentacao.tipo == tipo)
    if origem:
        query = query.filter(models.Movimentacao.origem == origem)
        
    query = query.order_by(models.Movimentacao.created_at.desc())
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return items, total

def create_movimentacao(db: Session, mov: schemas.MovimentacaoCreate, user_id: str):
    # Verificar Lote
    lote = None
    if mov.lote_id:
        lote = db.query(models.Lote).filter(models.Lote.id == mov.lote_id).first()
        if not lote:
            raise ValueError("Lote não encontrado")
            
        # Atualizar Saldo
        if mov.tipo in ["SAIDA", "CONSUMO", "PERDA"]:
            if lote.saldo < mov.quantidade:
                raise ValueError(f"Saldo insuficiente no lote. Disponível: {lote.saldo}")
            lote.saldo -= mov.quantidade
        elif mov.tipo == "ENTRADA":
            lote.saldo += mov.quantidade
        elif mov.tipo == "AJUSTE":
             # Ajuste pode ser para mais ou menos, mas geralmente é setar o valor? 
             # Ou é delta? Assumindo delta (positivo/negativo no frontend?)
             # O frontend manda quantidade sempre positiva e o tipo define.
             # Ajuste de estoque geralmente é "setar" ou "adicionar/remover".
             # Vamos assumir que AJUSTE no frontend já manda a diferença ou vamos tratar como Entrada/Saida.
             # Pela lógica simples, se for ajuste, vamos assumir que o usuário sabe o que faz, mas o frontend não tem campo de sinal.
             # Vamos assumir que AJUSTE soma se for positivo? Não, o frontend tem tipo.
             # Se for AJUSTE, vamos assumir que é correção.
             # Na verdade, o frontend tem Origem.
             # Se Tipo for SAIDA/CONSUMO, subtrai. Se ENTRADA, soma.
             pass

        lote.updated_at = datetime.utcnow()
        db.add(lote)

    db_mov = models.Movimentacao(
        produto_id=mov.produto_id,
        lote_id=mov.lote_id,
        tipo=mov.tipo,
        origem=mov.origem,
        quantidade=mov.quantidade,
        observacao=mov.observacao,
        usuario_id=user_id
    )
    db.add(db_mov)
    db.commit()
    db.refresh(db_mov)
    return db_mov

# Dashboard & Estoque
def get_estoque_produtos(db: Session):
    # Agrupar saldo por produto
    # SQL: SELECT produto_id, SUM(saldo) FROM lotes GROUP BY produto_id
    results = db.query(models.Lote.produto_id, func.sum(models.Lote.saldo).label("total_saldo")).group_by(models.Lote.produto_id).all()
    
    estoque_map = {r.produto_id: r.total_saldo for r in results}
    
    produtos = db.query(models.Produto).filter(models.Produto.ativo == True).all()
    
    estoque_list = []
    for p in produtos:
        estoque_atual = estoque_map.get(p.id, 0.0)
        estoque_list.append({
            "produto_id": p.id,
            "produto": p,
            "estoque_atual": estoque_atual,
            "estoque_minimo": p.estoque_minimo,
            "critico": estoque_atual < p.estoque_minimo
        })
    return estoque_list

def get_dashboard_stats(db: Session):
    estoque = get_estoque_produtos(db)
    criticos = len([e for e in estoque if e['critico']])
    total_produtos = len(estoque)
    
    # Lotes Vencidos/A Vencer
    lotes = db.query(models.Lote).all() # Pode ser pesado se tiver muitos, mas ok pro inicio
    vencidos = 0
    a_vencer = 0
    
    for lote in lotes:
        status = calculate_validity_status(lote.data_validade)
        if status == "VENCIDO":
            vencidos += 1
        elif status == "A_VENCER":
            a_vencer += 1
            
    # Top Consumo (Movimentações de SAIDA/CONSUMO nos ultimos 30 dias)
    # Simplificação: pegar todas movimentações de consumo e agrupar
    # Ideal: filtrar por data
    
    return {
        "itens_criticos": criticos,
        "itens_vencidos": vencidos,
        "itens_a_vencer": a_vencer,
        "total_produtos": total_produtos,
        "valor_total": 0.0, # Nao temos preço ainda no modelo
        "top_consumo": [] # Implementar depois se der tempo
    }
