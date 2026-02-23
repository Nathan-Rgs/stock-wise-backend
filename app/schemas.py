from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Dict, Any, TypeVar, Generic
from datetime import datetime
from enum import Enum

# Enums
class TipoProduto(str, Enum):
    INSUMO = "INSUMO"
    EMBALAGEM = "EMBALAGEM"
    PRODUTO_FINAL = "PRODUTO_FINAL"
    SUBPRODUTO = "SUBPRODUTO"
    RESIDUO = "RESIDUO"

class UnidadeMedida(str, Enum):
    KG = "KG"
    L = "L"
    UN = "UN"
    G = "G"
    ML = "ML"
    TON = "TON"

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

class StatusOperacional(str, Enum):
    ATIVO = "ATIVO"
    ESGOTADO = "ESGOTADO"
    BLOQUEADO = "BLOQUEADO"

class PerfilUsuario(str, Enum):
    ADMIN = "ADMIN"
    ESTOQUE = "ESTOQUE"
    LOGISTICA = "LOGISTICA"
    FINANCEIRO = "FINANCEIRO"

class TipoOperacao(str, Enum):
    OLEO = "OLEO"
    FARINHA = "FARINHA"
    GRAXARIA = "GRAXARIA"

class StatusEntrega(str, Enum):
    AGENDADA = "AGENDADA"
    EM_TRANSITO = "EM_TRANSITO"
    ENTREGUE = "ENTREGUE"
    CANCELADA = "CANCELADA"

# Base Models

class EmpresaBase(BaseModel):
    nome_fantasia: str
    razao_social: str
    cnpj: str
    endereco: Optional[str] = None
    tipo_operacao: TipoOperacao
    ativo: bool = True
    config_dias_avencer: int = 45
    config_permitir_saida_vencido: bool = False

class EmpresaCreate(EmpresaBase):
    pass

class Empresa(EmpresaBase):
    id: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ProdutoBase(BaseModel):
    codigo: str
    nome: str
    tipo: TipoProduto
    unidade: UnidadeMedida
    estoque_minimo: float
    ativo: bool = True
    controlado_por_lote: bool = True

class ProdutoCreate(ProdutoBase):
    pass

class Produto(ProdutoBase):
    id: str
    empresa_id: str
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
    empresa_id: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ClienteBase(BaseModel):
    nome: str
    cnpj_cpf: Optional[str] = None
    endereco: Optional[str] = None
    cidade: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    contato_responsavel: Optional[str] = None
    ativo: bool = True

class ClienteCreate(ClienteBase):
    pass

class Cliente(ClienteBase):
    id: str
    empresa_id: str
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
    status_operacional: StatusOperacional = StatusOperacional.ATIVO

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
    empresa_id: str
    created_at: datetime
    updated_at: datetime
    produto: Optional[Produto] = None
    fornecedor: Optional[Fornecedor] = None
    status_validade: Optional[StatusValidade] = None # Calculated

    model_config = ConfigDict(from_attributes=True)

class MovimentacaoBase(BaseModel):
    produto_id: str
    lote_id: Optional[str] = None
    tipo: TipoMovimentacao
    origem: OrigemMovimentacao
    quantidade: float
    observacao: Optional[str] = None
    cliente_id: Optional[str] = None
    motorista_id: Optional[str] = None
    carreta_id: Optional[str] = None
    entrega_id: Optional[str] = None
    fornecedor_id: Optional[str] = None

class MovimentacaoCreate(MovimentacaoBase):
    pass

class Movimentacao(MovimentacaoBase):
    id: str
    empresa_id: str
    usuario_id: Optional[str] = None
    created_at: datetime
    produto: Optional[Produto] = None
    lote: Optional[Lote] = None
    # usuario_nome is not in DB model, usually populated manually or via join if needed.
    # We can add a User schema for nesting or just ignore for now.
    
    model_config = ConfigDict(from_attributes=True)

class MovimentacaoView(Movimentacao):
    usuario_nome: Optional[str] = None
    cliente: Optional[Cliente] = None

class MotoristaBase(BaseModel):
    nome: str
    cpf: Optional[str] = None
    telefone: Optional[str] = None
    ativo: bool = True

class MotoristaCreate(MotoristaBase):
    pass

class Motorista(MotoristaBase):
    id: str
    empresa_id: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CarretaBase(BaseModel):
    placa: str
    capacidade_kg: float = 0.0
    tipo: Optional[str] = None
    ativo: bool = True

class CarretaCreate(CarretaBase):
    pass

class Carreta(CarretaBase):
    id: str
    empresa_id: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class EntregaBase(BaseModel):
    cliente_id: str
    motorista_id: Optional[str] = None
    carreta_id: Optional[str] = None
    data_saida: datetime
    data_prevista_entrega: datetime
    data_entrega: Optional[datetime] = None
    status: StatusEntrega = StatusEntrega.AGENDADA
    observacoes: Optional[str] = None

class EntregaCreate(BaseModel):
    cliente_id: str
    motorista_id: Optional[str] = None
    carreta_id: Optional[str] = None
    data_saida: datetime
    data_prevista_entrega: datetime
    observacoes: Optional[str] = None

class Entrega(EntregaBase):
    id: str
    empresa_id: str
    created_at: datetime
    updated_at: datetime
    cliente: Optional[Cliente] = None
    motorista: Optional[Motorista] = None
    carreta: Optional[Carreta] = None
    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    email: str
    nome: str
    perfil: PerfilUsuario
    ativo: bool = True

class UserCreate(UserBase):
    empresa_ids: List[str]
    password: str

class UserPublic(UserBase):
    id: str
    empresa_ids: List[str] = [] # Calculated
    ultimo_acesso: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class User(UserPublic):
    # Internal user model with password hash if needed, but usually we return UserPublic
    pass

class LoginCredentials(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserPublic # Frontend expects user object in login response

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
    entregas_atrasadas: int = 0
    entregas_hoje: int = 0

class Aviso(BaseModel):
    id: str
    empresa_id: str
    tipo: str
    titulo: str
    descricao: Optional[str] = None
    refs: Optional[str] = None # JSON string
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

T = TypeVar('T')

class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    total: int
    page: int
    per_page: int
    total_pages: int
