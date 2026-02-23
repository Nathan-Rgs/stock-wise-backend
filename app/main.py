from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth, produtos, fornecedores, lotes, movimentacoes, estoque, dashboard, clientes, logistica, avisos, admin, import_export
from .seed import seed_db

# Create tables
Base.metadata.create_all(bind=engine)
seed_db()

app = FastAPI(title="VidaRações Management API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api")
app.include_router(produtos.router, prefix="/api")
app.include_router(fornecedores.router, prefix="/api")
app.include_router(clientes.router, prefix="/api")
app.include_router(lotes.router, prefix="/api")
app.include_router(movimentacoes.router, prefix="/api")
app.include_router(estoque.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(logistica.router, prefix="/api")
app.include_router(avisos.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(import_export.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "VidaRações API is running"}
