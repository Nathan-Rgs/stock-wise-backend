from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Enums
class TipoProduto(str, Enum):
    INSUMO = "INSUMO"
    EMBALAGEM = "EMBALAGEM"
    PRODUTO_FINAL = "PRODUTO_FINAL"

class UnidadeMedida(str, Enum):
    KG = "KG"
    L = "L"
    UN = "UN"
    G = "G"
    ML = "ML"

class TipoMovimentacao(str, Enum):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    CONSUMO = "CONSUMO"
    AJUSTE = "AJUSTE"

class OrigemMovimentacao(str, Enum):
    COMPRA = "COMPRA"
    PRODUCAO = "PRODUCAO"
    VENDA = "VENDA"
    PERDA = "PERDA"
    AJUSTE = "AJUSTE"
    TRANSFERENCIA = "TRANSFERENCIA"

class StatusValidade(str, Enum):
    VENCIDO = "VENCIDO"
    A_VENCER = "A_VENCER"
    NO_PRAZO = "NO_PRAZO"

# Base Models

class ProdutoBase(BaseModel):
    codigo: str
    nome: str
    tipo: TipoProduto
    unidade: UnidadeMedida
    estoque_minimo: float
    ativo: bool = True

class ProdutoCreate(ProdutoBase):
    pass

class Produto(ProdutoBase):
    id: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class FornecedorBase(BaseModel):
    nome: str
    cnpj: Optional[str] = None
    endereco: Optional[str] = None
    contato: Optional[str] = None
    email: Optional[str] = None
    ativo: bool = True

class FornecedorCreate(FornecedorBase):
    pass

class Fornecedor(FornecedorBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LoteBase(BaseModel):
    produto_id: str
    fornecedor_id: Optional[str] = None
    numero_lote: str
    nota_fiscal: Optional[str] = None
    data_fabricacao: Optional[datetime] = None
    data_validade: datetime
    observacao: Optional[str] = None
    saldo: float = 0.0

class LoteCreate(BaseModel):
    produto_id: str
    fornecedor_id: Optional[str] = None
    numero_lote: str
    nota_fiscal: Optional[str] = None
    data_fabricacao: Optional[datetime] = None
    data_validade: datetime
    observacao: Optional[str] = None
    quantidade_inicial: float

class Lote(LoteBase):
    id: str
    created_at: datetime
    updated_at: datetime
    produto: Optional[Produto] = None
    fornecedor: Optional[Fornecedor] = None
    status_validade: Optional[StatusValidade] = None # Calculated field

    model_config = ConfigDict(from_attributes=True)

class MovimentacaoBase(BaseModel):
    produto_id: str
    lote_id: Optional[str] = None
    tipo: TipoMovimentacao
    origem: OrigemMovimentacao
    quantidade: float
    observacao: Optional[str] = None

class MovimentacaoCreate(MovimentacaoBase):
    pass

class Movimentacao(MovimentacaoBase):
    id: str
    usuario_id: Optional[str] = None
    created_at: datetime
    produto: Optional[Produto] = None
    lote: Optional[Lote] = None
    usuario_nome: Optional[str] = None # Calculated field

    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    email: str
    nome: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class EstoqueProduto(BaseModel):
    produto_id: str
    produto: Produto
    estoque_atual: float
    estoque_minimo: float
    critico: bool

class EstoqueLote(BaseModel):
    lote_id: str
    lote: Lote
    produto: Produto
    saldo: float
    data_validade: datetime
    status_validade: StatusValidade

class Dashboard(BaseModel):
    itens_criticos: int
    itens_vencidos: int
    itens_a_vencer: int
    total_produtos: int
    valor_total: Optional[float] = 0.0
    top_consumo: List[dict]

class PaginatedResponse(BaseModel):
    data: List[Lote]
    total: int
    page: int
    per_page: int
    total_pages: int
