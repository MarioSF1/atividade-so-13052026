from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:adminpassword@localhost:5432/restaurante")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ClienteModel(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    telefone = Column(String)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Clientes")

class ClienteCreate(BaseModel):
    nome: str
    email: str
    telefone: str

class ClienteResponse(ClienteCreate):
    id: int
    class Config:
        from_attributes = True

@app.post("/clientes", response_model=ClienteResponse)
def criar_cliente(cliente: ClienteCreate):
    db = SessionLocal()
    db_cliente = ClienteModel(**cliente.model_dump())
    db.add(db_cliente)
    try:
        db.commit()
        db.refresh(db_cliente)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail="Erro ao criar cliente. Verifique se o email já existe.")
    finally:
        db.close()
    return db_cliente

@app.get("/clientes", response_model=list[ClienteResponse])
def listar_clientes():
    db = SessionLocal()
    clientes = db.query(ClienteModel).all()
    db.close()
    return clientes

@app.get("/clientes/{cliente_id}", response_model=ClienteResponse)
def obter_cliente(cliente_id: int):
    db = SessionLocal()
    cliente = db.query(ClienteModel).filter(ClienteModel.id == cliente_id).first()
    db.close()
    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return cliente

@app.put("/clientes/{cliente_id}", response_model=ClienteResponse)
def atualizar_cliente(cliente_id: int, cliente: ClienteCreate):
    db = SessionLocal()
    db_cliente = db.query(ClienteModel).filter(ClienteModel.id == cliente_id).first()
    if db_cliente is None:
        db.close()
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    
    db_cliente.nome = cliente.nome
    db_cliente.email = cliente.email
    db_cliente.telefone = cliente.telefone
    db.commit()
    db.refresh(db_cliente)
    db.close()
    return db_cliente

@app.delete("/clientes/{cliente_id}")
def remover_cliente(cliente_id: int):
    db = SessionLocal()
    db_cliente = db.query(ClienteModel).filter(ClienteModel.id == cliente_id).first()
    if db_cliente is None:
        db.close()
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    db.delete(db_cliente)
    db.commit()
    db.close()
    return {"message": "Cliente removido com sucesso"}
