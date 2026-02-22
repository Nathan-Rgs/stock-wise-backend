from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth, produtos, fornecedores, lotes, movimentacoes, estoque, dashboard

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock Management API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(produtos.router)
app.include_router(fornecedores.router)
app.include_router(lotes.router)
app.include_router(movimentacoes.router)
app.include_router(estoque.router)
app.include_router(dashboard.router)

@app.get("/")
def read_root():
    return {"message": "API is running"}
