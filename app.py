from fastapi import FastAPI, HTTPException, Depends, Query
from pydantic import BaseModel
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from typing import Literal, List, Optional
import secrets
import os

from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./tarefas.db')
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class TarefaDB(Base):
    __tablename__ = "tarefas"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, unique=True, index=True)
    descricao = Column(String)
    concluida = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

class TarefaSchema(BaseModel):
    nome: str
    descricao: str
    concluida: bool = False

    class Config:
        from_attributes = True

MEU_USUARIO = os.getenv('MEU_USUARIO')
MINHA_SENHA = os.getenv('MINHA_SENHA')
security = HTTPBasic()

def autenticar_user(credentials: HTTPBasicCredentials = Depends(security)):
    is_username_correct = secrets.compare_digest(credentials.username, MEU_USUARIO)
    is_password_correct = secrets.compare_digest(credentials.password, MINHA_SENHA)
    if not (is_username_correct and is_password_correct):
        raise HTTPException(
            status_code=401,
            detail='Usuário ou senha incorretos!',
            headers={'WWW-Authenticate': 'Basic'}
        )
    return credentials.username

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title='API Lista de Tarefas', dependencies=[Depends(autenticar_user)])

@app.post('/adiciona')
def post_tarefas(tarefa: TarefaSchema, db: Session = Depends(get_db)):
    db_tarefa = db.query(TarefaDB).filter(TarefaDB.nome == tarefa.nome).first()
    if db_tarefa:
        raise HTTPException(status_code=400, detail="Essa tarefa já existe!")
    
    nova_tarefa = TarefaDB(**tarefa.model_dump())
    db.add(nova_tarefa)
    db.commit()
    return {"message": "Tarefa adicionada com sucesso!"}

@app.get('/exibir')
def get_tarefas(
    page: int = Query(1, ge=1), 
    size: int = Query(10, ge=1),
    sort_by: Literal["nome", "descricao"] = "nome",
    db: Session = Depends(get_db)
):
    query = db.query(TarefaDB)
    
    if sort_by == "nome":
        query = query.order_by(TarefaDB.nome)
    else:
        query = query.order_by(TarefaDB.descricao)

    total = query.count()
    tarefas = query.offset((page - 1) * size).limit(size).all()

    if not tarefas:
        raise HTTPException(status_code=404, detail='Nenhuma tarefa encontrada!')

    return {
        'page': page,
        'size': size,
        'total': total,
        'tarefas': tarefas
    }

@app.put('/atualiza')
def put_tarefas(nome: str, db: Session = Depends(get_db)): 
    tarefa = db.query(TarefaDB).filter(TarefaDB.nome == nome).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada!")
    
    tarefa.concluida = True
    db.commit()
    return {"message": "Tarefa concluída!"}

@app.delete('/deletar')
def delete_tarefa(nome: str, db: Session = Depends(get_db)): 
    tarefa = db.query(TarefaDB).filter(TarefaDB.nome == nome).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada!")
    
    db.delete(tarefa)
    db.commit()
    return {'message': 'Tarefa deletada com sucesso!'}