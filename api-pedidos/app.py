from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import requests

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:adminpassword@localhost:5432/restaurante")
API_CLIENTES_URL = os.getenv("API_CLIENTES_URL", "http://localhost:8001")
API_PRODUTOS_URL = os.getenv("API_PRODUTOS_URL", "http://localhost:8002")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class PedidoModel(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, index=True)
    produto_id = Column(String)
    quantidade = Column(Integer)
    status = Column(String, default="Pendente")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Pedidos")

class PedidoCreate(BaseModel):
    cliente_id: int
    produto_id: str
    quantidade: int

class PedidoResponse(PedidoCreate):
    id: int
    status: str
    class Config:
        from_attributes = True

class PedidoUpdate(BaseModel):
    status: str

@app.post("/pedidos", response_model=PedidoResponse)
def criar_pedido(pedido: PedidoCreate):
    # Validar cliente
    try:
        res_cliente = requests.get(f"{API_CLIENTES_URL}/clientes/{pedido.cliente_id}")
        if res_cliente.status_code != 200:
            raise HTTPException(status_code=400, detail="Cliente inválido ou não encontrado")
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=500, detail="Erro ao comunicar com API de Clientes")

    # Validar produto
    try:
        res_produto = requests.get(f"{API_PRODUTOS_URL}/produtos/{pedido.produto_id}")
        if res_produto.status_code != 200:
            raise HTTPException(status_code=400, detail="Produto inválido ou não encontrado")
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=500, detail="Erro ao comunicar com API de Produtos")

    db = SessionLocal()
    db_pedido = PedidoModel(**pedido.model_dump())
    db.add(db_pedido)
    db.commit()
    db.refresh(db_pedido)
    db.close()
    return db_pedido

@app.get("/pedidos", response_model=list[PedidoResponse])
def listar_pedidos():
    db = SessionLocal()
    pedidos = db.query(PedidoModel).all()
    db.close()
    return pedidos

@app.get("/pedidos/{pedido_id}", response_model=PedidoResponse)
def obter_pedido(pedido_id: int):
    db = SessionLocal()
    pedido = db.query(PedidoModel).filter(PedidoModel.id == pedido_id).first()
    db.close()
    if pedido is None:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return pedido

@app.put("/pedidos/{pedido_id}", response_model=PedidoResponse)
def atualizar_status_pedido(pedido_id: int, status_update: PedidoUpdate):
    db = SessionLocal()
    db_pedido = db.query(PedidoModel).filter(PedidoModel.id == pedido_id).first()
    if db_pedido is None:
        db.close()
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    
    db_pedido.status = status_update.status
    db.commit()
    db.refresh(db_pedido)
    db.close()
    return db_pedido

@app.delete("/pedidos/{pedido_id}")
def remover_pedido(pedido_id: int):
    db = SessionLocal()
    db_pedido = db.query(PedidoModel).filter(PedidoModel.id == pedido_id).first()
    if db_pedido is None:
        db.close()
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    db.delete(db_pedido)
    db.commit()
    db.close()
    return {"message": "Pedido removido com sucesso"}
