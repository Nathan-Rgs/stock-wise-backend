from . import crud, models, schemas
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from datetime import datetime, timedelta

def seed_db():
    # Create tables first
    models.Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(models.Empresa).first():
            print("Database already has data. Skipping seed.")
            return

        print("Seeding database...")

        # 1. Create Tenants
        oleo = crud.create_empresa(db, schemas.EmpresaCreate(
            nome_fantasia="Vida Rações",
            razao_social="Vida Rações Ltda",
            cnpj="11.111.111/0001-11",
            endereco="Rua do Oleo, 100",
            tipo_operacao="OLEO",
            ativo=True
        ))

        farinha = crud.create_empresa(db, schemas.EmpresaCreate(
            nome_fantasia="Naturavis",
            razao_social="Naturavis Farinhas",
            cnpj="22.222.222/0001-22",
            endereco="Av. da Farinha, 200",
            tipo_operacao="FARINHA",
            ativo=True
        ))

        graxaria = crud.create_empresa(db, schemas.EmpresaCreate(
            nome_fantasia="PoloRações",
            razao_social="PoloRações Graxaria",
            cnpj="33.333.333/0001-33",
            endereco="Rodovia da Graxa, km 5",
            tipo_operacao="GRAXARIA",
            ativo=True
        ))

        # 2. Create Users
        admin = crud.create_user(db, schemas.UserCreate(
            email="admin@vidaracoes.com.br",
            nome="Administrador Geral",
            perfil="ADMIN",
            empresa_ids=[oleo.id, farinha.id, graxaria.id],
            password="admin123",
            ativo=True
        ))

        operador_oleo = crud.create_user(db, schemas.UserCreate(
            email="estoque.oleo@vidaracoes.com.br",
            nome="Operador Oleo",
            perfil="ESTOQUE",
            empresa_ids=[oleo.id],
            password="user123",
            ativo=True
        ))

        # 3. Create initial data for OLEO
        # Products
        prod1 = crud.create_produto(db, schemas.ProdutoCreate(
            codigo="OL-001",
            nome="Óleo de Soja Bruto",
            tipo="INSUMO",
            unidade="TON",
            estoque_minimo=10.0,
            ativo=True,
            controlado_por_lote=True
        ), empresa_id=oleo.id)

        # Fornecedor
        forn1 = crud.create_fornecedor(db, schemas.FornecedorCreate(
            nome="Fornecedor de Grãos S/A",
            cnpj="44.444.444/0001-44",
            ativo=True
        ), empresa_id=oleo.id)

        # Client
        cli1 = crud.create_cliente(db, schemas.ClienteCreate(
            nome="Fábrica de Ração Sul",
            cnpj_cpf="55.555.555/0001-55",
            cidade="Curitiba",
            ativo=True
        ), empresa_id=oleo.id)

        # Lote
        lote1 = crud.create_lote(db, schemas.LoteCreate(
            produto_id=prod1.id,
            fornecedor_id=forn1.id,
            numero_lote="LOT-2024-001",
            quantidade_inicial=25.0,
            data_validade=datetime.utcnow() + timedelta(days=60)
        ), empresa_id=oleo.id, user_id=admin.id)

        # 4. Logistics for OLEO
        motorista = crud.create_motorista(db, schemas.MotoristaCreate(
            nome="João Motorista",
            cpf="111.111.111-11",
            ativo=True
        ), empresa_id=oleo.id)

        carreta = crud.create_carreta(db, schemas.CarretaCreate(
            placa="ABC-1234",
            capacidade_kg=30000,
            ativo=True
        ), empresa_id=oleo.id)

        # Entrega
        entrega = crud.create_entrega(db, schemas.EntregaCreate(
            cliente_id=cli1.id,
            motorista_id=motorista.id,
            carreta_id=carreta.id,
            data_saida=datetime.utcnow(),
            data_prevista_entrega=datetime.utcnow() + timedelta(days=2),
            observacoes="Carga prioritária"
        ), empresa_id=oleo.id)

        print("Seed completed successfully!")

    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
