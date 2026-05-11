# Sistema de Pedidos para Restaurantes

Este projeto é uma aplicação distribuída simulando um ambiente real de microsserviços. O projeto utiliza Docker, Docker Compose, Python (FastAPI) e dois bancos de dados diferentes (PostgreSQL e MongoDB).

## Arquitetura

O sistema é composto por 5 containers, comunicando-se através de uma rede Docker interna (`restaurante-net`):

1.  **api-clientes:** Gerencia clientes. Desenvolvida em Python com FastAPI. (Porta `8001`)
2.  **api-produtos:** Gerencia produtos do cardápio. Desenvolvida em Python com FastAPI. (Porta `8002`)
3.  **api-pedidos:** Gerencia os pedidos. Comunica-se com as APIs de Clientes e Produtos para validações antes de registrar o pedido. Desenvolvida em Python com FastAPI. (Porta `8003`)
4.  **postgres-db:** Banco de Dados PostgreSQL 15, armazenando dados de clientes e pedidos.
5.  **mongo-db:** Banco de Dados MongoDB 6, armazenando dados dos produtos.

## Requisitos do PDF atendidos
- [x] Criação de containers (5 no total)
- [x] Comunicação entre containers
- [x] Uso de bancos de dados (2: Postgres e MongoDB)
- [x] APIs em Python (3: clientes, produtos, pedidos)
- [x] Docker Compose (1 arquivo `docker-compose.yml`)
- [x] Redes Docker (1 rede `restaurante-net`)
- [x] Persistência de dados (volumes `postgres_data` e `mongo_data`)

## Como rodar o projeto

1. Tenha o Docker e Docker Compose instalados na sua máquina.
2. Na raiz do projeto, execute o comando:
```bash
docker-compose up --build
```
3. Acesse as APIs via Swagger UI para testar:
   - API de Clientes: `http://localhost:8001/docs`
   - API de Produtos: `http://localhost:8002/docs`
   - API de Pedidos: `http://localhost:8003/docs`

## Tecnologias utilizadas
- Python 3.11
- FastAPI
- SQLAlchemy
- PyMongo
- Docker & Docker Compose
- PostgreSQL
- MongoDB
