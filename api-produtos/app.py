from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/restaurante")
client = MongoClient(MONGO_URI)
db = client.get_default_database()
if db.name is None:
    db = client["restaurante"]
produtos_collection = db["produtos"]

app = FastAPI(title="API Produtos")

class ProdutoCreate(BaseModel):
    nome: str
    preco: float
    descricao: str

class ProdutoResponse(ProdutoCreate):
    id: str

@app.post("/produtos", response_model=ProdutoResponse)
def criar_produto(produto: ProdutoCreate):
    produto_dict = produto.model_dump()
    result = produtos_collection.insert_one(produto_dict)
    return {**produto.model_dump(), "id": str(result.inserted_id)}

@app.get("/produtos", response_model=list[ProdutoResponse])
def listar_produtos():
    produtos = []
    for p in produtos_collection.find():
        p["id"] = str(p["_id"])
        produtos.append(p)
    return produtos

@app.get("/produtos/{produto_id}", response_model=ProdutoResponse)
def obter_produto(produto_id: str):
    if not ObjectId.is_valid(produto_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    produto = produtos_collection.find_one({"_id": ObjectId(produto_id)})
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    produto["id"] = str(produto["_id"])
    return produto

@app.put("/produtos/{produto_id}", response_model=ProdutoResponse)
def atualizar_produto(produto_id: str, produto: ProdutoCreate):
    if not ObjectId.is_valid(produto_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    result = produtos_collection.update_one(
        {"_id": ObjectId(produto_id)},
        {"$set": produto.model_dump()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return {**produto.model_dump(), "id": produto_id}

@app.delete("/produtos/{produto_id}")
def remover_produto(produto_id: str):
    if not ObjectId.is_valid(produto_id):
        raise HTTPException(status_code=400, detail="ID inválido")
    result = produtos_collection.delete_one({"_id": ObjectId(produto_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return {"message": "Produto removido com sucesso"}
