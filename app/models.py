from sqlalchemy import Column, String, Float, Boolean, ForeignKey, DateTime, Integer, Table, Text
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

# Association table for User-Empresa (Many-to-Many)
user_empresas = Table(
    'user_empresas', Base.metadata,
    Column('user_id', String, ForeignKey('users.id'), primary_key=True),
    Column('empresa_id', String, ForeignKey('empresas.id'), primary_key=True)
)

class Empresa(Base):
    __tablename__ = "empresas"

    id = Column(String, primary_key=True, default=generate_uuid)
    nome_fantasia = Column(String, index=True)
    razao_social = Column(String)
    cnpj = Column(String, unique=True, index=True)
    endereco = Column(String, nullable=True)
    tipo_operacao = Column(String) # OLEO, FARINHA, GRAXARIA
    ativo = Column(Boolean, default=True)
    config_dias_avencer = Column(Integer, default=45)
    config_permitir_saida_vencido = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    users = relationship("User", secondary=user_empresas, back_populates="empresas")
    # Relationships to other entities are defined in those entities via backref or explicitly here if needed.

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    nome = Column(String)
    perfil = Column(String) # ADMIN, ESTOQUE, LOGISTICA, FINANCEIRO
    ativo = Column(Boolean, default=True)
    ultimo_acesso = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    empresas = relationship("Empresa", secondary=user_empresas, back_populates="users")
    movimentacoes = relationship("Movimentacao", back_populates="usuario")

class Produto(Base):
    __tablename__ = "produtos"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    codigo = Column(String, index=True) # Unique per empresa handled in logic
    nome = Column(String, index=True)
    tipo = Column(String) # INSUMO, EMBALAGEM, PRODUTO_FINAL, SUBPRODUTO, RESIDUO
    unidade = Column(String) # KG, L, UN, G, ML, TON
    estoque_minimo = Column(Float, default=0.0)
    ativo = Column(Boolean, default=True)
    controlado_por_lote = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    empresa = relationship("Empresa")
    lotes = relationship("Lote", back_populates="produto")
    movimentacoes = relationship("Movimentacao", back_populates="produto")

class Fornecedor(Base):
    __tablename__ = "fornecedores"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String, index=True)
    cnpj = Column(String, nullable=True)
    endereco = Column(String, nullable=True)
    contato = Column(String, nullable=True)
    email = Column(String, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    empresa = relationship("Empresa")
    lotes = relationship("Lote", back_populates="fornecedor")

class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String, index=True)
    cnpj_cpf = Column(String, nullable=True)
    endereco = Column(String, nullable=True)
    cidade = Column(String, nullable=True)
    telefone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    contato_responsavel = Column(String, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    empresa = relationship("Empresa")
    movimentacoes = relationship("Movimentacao", back_populates="cliente")
    entregas = relationship("Entrega", back_populates="cliente")

class Lote(Base):
    __tablename__ = "lotes"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(String, ForeignKey("produtos.id"), nullable=False)
    fornecedor_id = Column(String, ForeignKey("fornecedores.id"), nullable=True)
    numero_lote = Column(String, index=True)
    nota_fiscal = Column(String, nullable=True)
    data_fabricacao = Column(DateTime, nullable=True)
    data_validade = Column(DateTime)
    observacao = Column(String, nullable=True)
    saldo = Column(Float, default=0.0)
    status_operacional = Column(String, default="ATIVO") # ATIVO, ESGOTADO, BLOQUEADO
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    empresa = relationship("Empresa")
    produto = relationship("Produto", back_populates="lotes")
    fornecedor = relationship("Fornecedor", back_populates="lotes")
    movimentacoes = relationship("Movimentacao", back_populates="lote")

class Motorista(Base):
    __tablename__ = "motoristas"

    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    nome = Column(String, index=True)
    cpf = Column(String, nullable=True)
    telefone = Column(String, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    empresa = relationship("Empresa")
    entregas = relationship("Entrega", back_populates="motorista")

class Carreta(Base):
    __tablename__ = "carretas"

    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    placa = Column(String, index=True)
    capacidade_kg = Column(Float, default=0.0)
    tipo = Column(String, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    empresa = relationship("Empresa")
    entregas = relationship("Entrega", back_populates="carreta")

class Entrega(Base):
    __tablename__ = "entregas"

    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    cliente_id = Column(String, ForeignKey("clientes.id"), nullable=False)
    motorista_id = Column(String, ForeignKey("motoristas.id"), nullable=True)
    carreta_id = Column(String, ForeignKey("carretas.id"), nullable=True)
    data_saida = Column(DateTime)
    data_prevista_entrega = Column(DateTime)
    data_entrega = Column(DateTime, nullable=True)
    status = Column(String, default="AGENDADA") # AGENDADA, EM_TRANSITO, ENTREGUE, CANCELADA
    observacoes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    empresa = relationship("Empresa")
    cliente = relationship("Cliente", back_populates="entregas")
    motorista = relationship("Motorista", back_populates="entregas")
    carreta = relationship("Carreta", back_populates="entregas")
    movimentacoes = relationship("Movimentacao", back_populates="entrega")

class Movimentacao(Base):
    __tablename__ = "movimentacoes"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    produto_id = Column(String, ForeignKey("produtos.id"), nullable=False)
    lote_id = Column(String, ForeignKey("lotes.id"), nullable=True)
    tipo = Column(String) # ENTRADA, SAIDA, CONSUMO, AJUSTE
    origem = Column(String) # COMPRA, PRODUCAO, VENDA, PERDA, AJUSTE, TRANSFERENCIA
    quantidade = Column(Float)
    observacao = Column(String, nullable=True)
    usuario_id = Column(String, ForeignKey("users.id"), nullable=True)
    
    cliente_id = Column(String, ForeignKey("clientes.id"), nullable=True)
    fornecedor_id = Column(String, ForeignKey("fornecedores.id"), nullable=True)
    motorista_id = Column(String, ForeignKey("motoristas.id"), nullable=True)
    carreta_id = Column(String, ForeignKey("carretas.id"), nullable=True)
    entrega_id = Column(String, ForeignKey("entregas.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    empresa = relationship("Empresa")
    produto = relationship("Produto", back_populates="movimentacoes")
    lote = relationship("Lote", back_populates="movimentacoes")
    usuario = relationship("User", back_populates="movimentacoes")
    cliente = relationship("Cliente", back_populates="movimentacoes")
    fornecedor = relationship("Fornecedor")
    entrega = relationship("Entrega", back_populates="movimentacoes")

class Aviso(Base):
    __tablename__ = "avisos"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    empresa_id = Column(String, ForeignKey("empresas.id"), nullable=False, index=True)
    tipo = Column(String)
    titulo = Column(String)
    descricao = Column(String, nullable=True)
    refs = Column(Text, nullable=True) # JSON string for references
    created_at = Column(DateTime, default=datetime.utcnow)
    
    empresa = relationship("Empresa")
