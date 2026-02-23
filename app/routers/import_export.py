import csv
import io
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response
from sqlalchemy.orm import Session
from .. import crud, models, schemas, database
from .auth import get_current_user, get_current_tenant, require_roles
from datetime import datetime

router = APIRouter(prefix="/imports-exports", tags=["import-export"])

@router.get("/export/{entity}")
def export_csv(
    entity: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    output = io.StringIO()
    writer = csv.writer(output)
    
    if entity == "produtos":
        items = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id).all()
        writer.writerow(["codigo", "nome", "tipo", "unidade", "estoque_minimo", "ativo", "controlado_por_lote"])
        for i in items:
            writer.writerow([i.codigo, i.nome, i.tipo, i.unidade, i.estoque_minimo, i.ativo, i.controlado_por_lote])
            
    elif entity == "fornecedores":
        items = db.query(models.Fornecedor).filter(models.Fornecedor.empresa_id == empresa_id).all()
        writer.writerow(["nome", "cnpj", "endereco", "contato", "email", "ativo"])
        for i in items:
            writer.writerow([i.nome, i.cnpj, i.endereco, i.contato, i.email, i.ativo])
            
    elif entity == "clientes":
        items = db.query(models.Cliente).filter(models.Cliente.empresa_id == empresa_id).all()
        writer.writerow(["nome", "cnpj_cpf", "endereco", "cidade", "telefone", "email", "contato_responsavel", "ativo"])
        for i in items:
            writer.writerow([i.nome, i.cnpj_cpf, i.endereco, i.cidade, i.telefone, i.email, i.contato_responsavel, i.ativo])

    elif entity == "lotes":
        items = db.query(models.Lote).filter(models.Lote.empresa_id == empresa_id).all()
        writer.writerow(["numero_lote", "produto_id", "fornecedor_id", "saldo", "data_validade", "status_operacional"])
        for i in items:
            writer.writerow([i.numero_lote, i.produto_id, i.fornecedor_id, i.saldo, i.data_validade, i.status_operacional])

    elif entity == "movimentacoes":
        items = db.query(models.Movimentacao).filter(models.Movimentacao.empresa_id == empresa_id).all()
        writer.writerow(["data", "tipo", "origem", "produto_id", "quantidade", "usuario_id"])
        for i in items:
            writer.writerow([i.created_at, i.tipo, i.origem, i.produto_id, i.quantidade, i.usuario_id])

    else:
        raise HTTPException(status_code=400, detail="Entity not supported for export")
        
    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename={entity}.csv"
    return response

@router.post("/import/{entity}/preview")
async def import_preview(
    entity: str,
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))
    
    rows = list(reader)
    preview_data = []
    errors = []
    
    for idx, row in enumerate(rows):
        row_errors = []
        # Basic validation
        if entity == "produtos":
            if not row.get("codigo"): row_errors.append("Código obrigatório")
            if not row.get("nome"): row_errors.append("Nome obrigatório")
            # Check if exists
            existing = db.query(models.Produto).filter(models.Produto.empresa_id == empresa_id, models.Produto.codigo == row.get("codigo")).first()
            if existing: row_errors.append(f"Código {row.get('codigo')} já existe")
            
        elif entity == "clientes":
            if not row.get("nome"): row_errors.append("Nome obrigatório")
            
        if row_errors:
            errors.append({"line": idx + 1, "errors": row_errors})
            
        preview_data.append({"line": idx + 1, "data": row, "errors": row_errors})
        
    return {"entity": entity, "preview": preview_data, "total": len(rows), "errors_count": len(errors)}

@router.post("/import/{entity}/commit")
async def import_commit(
    entity: str,
    items: List[dict], # Frontend sends back the data it wants to commit
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_roles(["FINANCEIRO"])),
    empresa_id: str = Depends(get_current_tenant)
):
    imported = 0
    failed = 0
    results = []
    
    for item in items:
        data = item.get("data")
        try:
            if entity == "produtos":
                # Convert types
                data["estoque_minimo"] = float(data.get("estoque_minimo", 0))
                data["ativo"] = str(data.get("ativo", "True")).lower() == "true"
                data["controlado_por_lote"] = str(data.get("controlado_por_lote", "True")).lower() == "true"
                crud.create_produto(db, schemas.ProdutoCreate(**data), empresa_id=empresa_id)
                
            elif entity == "clientes":
                data["ativo"] = str(data.get("ativo", "True")).lower() == "true"
                crud.create_cliente(db, schemas.ClienteCreate(**data), empresa_id=empresa_id)
                
            elif entity == "fornecedores":
                data["ativo"] = str(data.get("ativo", "True")).lower() == "true"
                crud.create_fornecedor(db, schemas.FornecedorCreate(**data), empresa_id=empresa_id)
                
            imported += 1
            results.append({"status": "success"})
        except Exception as e:
            failed += 1
            results.append({"status": "error", "message": str(e)})
            
    return {"entity": entity, "imported": imported, "failed": failed, "results": results}
