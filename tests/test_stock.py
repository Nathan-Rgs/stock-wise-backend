import pytest
from app import crud, schemas, models
from datetime import datetime, timedelta

def test_negative_stock_prevention(db):
    # Setup
    emp = crud.create_empresa(db, schemas.EmpresaCreate(
        nome_fantasia="Test", razao_social="Test", cnpj="123", tipo_operacao="OLEO"
    ))
    user = crud.create_user(db, schemas.UserCreate(
        email="test@test.com", nome="Test", perfil="ESTOQUE", empresa_ids=[emp.id], password="password", ativo=True
    ))
    prod = crud.create_produto(db, schemas.ProdutoCreate(
        codigo="P1", nome="P1", tipo="INSUMO", unidade="KG", estoque_minimo=0, ativo=True, controlado_por_lote=True
    ), empresa_id=emp.id)
    
    lote = crud.create_lote(db, schemas.LoteCreate(
        produto_id=prod.id, numero_lote="L1", quantidade_inicial=10, data_validade=datetime.utcnow() + timedelta(days=10)
    ), empresa_id=emp.id, user_id=user.id)
    
    # Try to move 15 (more than 10)
    with pytest.raises(ValueError, match="Saldo insuficiente"):
        crud.create_movimentacao(db, schemas.MovimentacaoCreate(
            produto_id=prod.id, lote_id=lote.id, tipo="SAIDA", origem="VENDA", quantidade=15
        ), empresa_id=emp.id, user_id=user.id)

def test_expired_lote_block(db):
    # Setup
    emp = crud.create_empresa(db, schemas.EmpresaCreate(
        nome_fantasia="Test", razao_social="Test", cnpj="1234", tipo_operacao="OLEO", config_permitir_saida_vencido=False
    ))
    user = crud.create_user(db, schemas.UserCreate(
        email="test2@test.com", nome="Test", perfil="ESTOQUE", empresa_ids=[emp.id], password="password", ativo=True
    ))
    prod = crud.create_produto(db, schemas.ProdutoCreate(
        codigo="P2", nome="P2", tipo="INSUMO", unidade="KG", estoque_minimo=0, ativo=True, controlado_por_lote=True
    ), empresa_id=emp.id)
    
    # Expired lote
    lote = crud.create_lote(db, schemas.LoteCreate(
        produto_id=prod.id, numero_lote="L2", quantidade_inicial=10, data_validade=datetime.utcnow() - timedelta(days=1)
    ), empresa_id=emp.id, user_id=user.id)
    
    # Try to move
    with pytest.raises(ValueError, match="Lote vencido"):
        crud.create_movimentacao(db, schemas.MovimentacaoCreate(
            produto_id=prod.id, lote_id=lote.id, tipo="SAIDA", origem="VENDA", quantidade=5
        ), empresa_id=emp.id, user_id=user.id)
        
    # Allow if config is true
    emp.config_permitir_saida_vencido = True
    db.add(emp)
    db.commit()
    
    mov = crud.create_movimentacao(db, schemas.MovimentacaoCreate(
        produto_id=prod.id, lote_id=lote.id, tipo="SAIDA", origem="VENDA", quantidade=5
    ), empresa_id=emp.id, user_id=user.id)
    assert mov.id is not None
    db.refresh(lote)
    assert lote.saldo == 5
