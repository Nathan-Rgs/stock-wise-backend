from app import models, crud, database, schemas
from app.database import SessionLocal, engine
from datetime import datetime, timedelta

# Create tables
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

def populate():
    # Check if user exists
    user = crud.get_user_by_email(db, "operador@estoque.com")
    if not user:
        user_create = schemas.UserCreate(email="operador@estoque.com", password="123456", nome="Operador Padrão")
        user = crud.create_user(db, user_create)
        print("User created")
    
    # Check if products exist
    produtos_count = db.query(models.Produto).count()
    if produtos_count == 0:
        # Create products
        p1 = crud.create_produto(db, schemas.ProdutoCreate(
            codigo="PROD-001", nome="Ração Adulto 15kg", tipo="PRODUTO_FINAL", unidade="UN", estoque_minimo=10
        ))
        p2 = crud.create_produto(db, schemas.ProdutoCreate(
            codigo="INS-001", nome="Milho Moído", tipo="INSUMO", unidade="KG", estoque_minimo=500
        ))
        print("Products created")
        
        # Create Supplier
        f1 = crud.create_fornecedor(db, schemas.FornecedorCreate(
            nome="Fornecedor A", cnpj="12345678000199", email="contato@fornecedora.com"
        ))
        print("Supplier created")

        # Create Lotes
        l1 = crud.create_lote(db, schemas.LoteCreate(
            produto_id=p1.id, fornecedor_id=f1.id, numero_lote="L001", 
            data_validade=datetime.utcnow() + timedelta(days=100),
            quantidade_inicial=50
        ), user_id=user.id)
        
        l2 = crud.create_lote(db, schemas.LoteCreate(
            produto_id=p2.id, fornecedor_id=f1.id, numero_lote="L002", 
            data_validade=datetime.utcnow() + timedelta(days=30), # A vencer
            quantidade_inicial=1000
        ), user_id=user.id)
        print("Lotes created")

    else:
        print("Data already exists")

    db.close()

if __name__ == "__main__":
    populate()
