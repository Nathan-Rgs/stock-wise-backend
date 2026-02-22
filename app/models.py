from sqlalchemy import Column, String, Float, Boolean, ForeignKey, DateTime, Integer
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    nome = Column(String)
    
    movimentacoes = relationship("Movimentacao", back_populates="usuario")

class Produto(Base):
    __tablename__ = "produtos"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    codigo = Column(String, unique=True, index=True)
    nome = Column(String, index=True)
    tipo = Column(String)
    unidade = Column(String)
    estoque_minimo = Column(Float, default=0.0)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lotes = relationship("Lote", back_populates="produto")
    movimentacoes = relationship("Movimentacao", back_populates="produto")

class Fornecedor(Base):
    __tablename__ = "fornecedores"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    nome = Column(String, index=True)
    cnpj = Column(String, nullable=True)
    endereco = Column(String, nullable=True)
    contato = Column(String, nullable=True)
    email = Column(String, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    lotes = relationship("Lote", back_populates="fornecedor")

class Lote(Base):
    __tablename__ = "lotes"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    produto_id = Column(String, ForeignKey("produtos.id"))
    fornecedor_id = Column(String, ForeignKey("fornecedores.id"), nullable=True)
    numero_lote = Column(String)
    nota_fiscal = Column(String, nullable=True)
    data_fabricacao = Column(DateTime, nullable=True)
    data_validade = Column(DateTime)
    observacao = Column(String, nullable=True)
    saldo = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    produto = relationship("Produto", back_populates="lotes")
    fornecedor = relationship("Fornecedor", back_populates="lotes")
    movimentacoes = relationship("Movimentacao", back_populates="lote")

class Movimentacao(Base):
    __tablename__ = "movimentacoes"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    produto_id = Column(String, ForeignKey("produtos.id"))
    lote_id = Column(String, ForeignKey("lotes.id"), nullable=True)
    tipo = Column(String) # ENTRADA, SAIDA, CONSUMO, AJUSTE
    origem = Column(String) # COMPRA, PRODUCAO, VENDA, PERDA, AJUSTE, TRANSFERENCIA
    quantidade = Column(Float)
    observacao = Column(String, nullable=True)
    usuario_id = Column(String, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    produto = relationship("Produto", back_populates="movimentacoes")
    lote = relationship("Lote", back_populates="movimentacoes")
    usuario = relationship("User", back_populates="movimentacoes")
