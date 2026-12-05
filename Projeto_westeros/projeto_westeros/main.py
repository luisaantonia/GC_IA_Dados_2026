from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Field, Session, SQLModel, create_engine, select

BASE = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE))
engine = create_engine(
    "sqlite:///westeros_v2.db", connect_args={"check_same_thread": False}
)


class Casa(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    lema: str
    regiao: str


class Personagem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    casa_id: int = Field(foreign_key="casa.id")
    titulo: str = ""
    idade: int
    vivo: bool = True


class CasaCreate(SQLModel):
    nome: str = Field(min_length=1)
    lema: str = Field(min_length=1)
    regiao: str = Field(min_length=1)


class PersonagemCreate(SQLModel):
    nome: str = Field(min_length=1)
    casa_id: int
    titulo: str = ""
    idade: int = Field(ge=0)
    vivo: bool = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(title="Registro de Westeros", lifespan=lifespan)


def conectar():
    with Session(engine) as db:
        yield db


def checar_casa(db: Session, casa_id: int):
    if not db.get(Casa, casa_id):
        raise HTTPException(404, "Casa não encontrada")


@app.get("/", include_in_schema=False)
def inicio(request: Request, db: Session = Depends(conectar)):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "casas": db.exec(select(Casa)).all(),
            "personagens": db.exec(select(Personagem)).all(),
        },
    )


@app.post("/casas/site", include_in_schema=False)
def criar_casa_site(
    nome: str = Form(..., min_length=1),
    lema: str = Form(..., min_length=1),
    regiao: str = Form(..., min_length=1),
    db: Session = Depends(conectar),
):
    db.add(Casa(nome=nome, lema=lema, regiao=regiao))
    db.commit()
    return RedirectResponse("/", status_code=303)


@app.post("/personagens/site", include_in_schema=False)
def criar_site(
    nome: str = Form(..., min_length=1),
    casa_id: int = Form(...),
    titulo: str = Form(""),
    idade: int = Form(..., ge=0),
    vivo: bool = Form(False),
    db: Session = Depends(conectar),
):
    checar_casa(db, casa_id)
    db.add(
        Personagem(nome=nome, casa_id=casa_id, titulo=titulo, idade=idade, vivo=vivo)
    )
    db.commit()
    return RedirectResponse("/", status_code=303)


@app.post("/personagens/site/excluir/{id}", include_in_schema=False)
def excluir_site(id: int, db: Session = Depends(conectar)):
    p = db.get(Personagem, id)
    if p:
        db.delete(p)
        db.commit()
    return RedirectResponse("/", status_code=303)


# ---------- API: Casas ----------
@app.get("/casas", response_model=list[Casa])
def listar_casas(db: Session = Depends(conectar)):
    return db.exec(select(Casa)).all()


@app.post("/casas", response_model=Casa, status_code=201)
def cadastrar_casa(dados: CasaCreate, db: Session = Depends(conectar)):
    casa = Casa.model_validate(dados)
    db.add(casa)
    db.commit()
    db.refresh(casa)
    return casa


@app.get("/personagens", response_model=list[Personagem])
def listar(offset: int = 0, limit: int = 10, db: Session = Depends(conectar)):
    return db.exec(select(Personagem).offset(offset).limit(limit)).all()


@app.get("/personagens/{id}", response_model=Personagem)
def consultar(id: int, db: Session = Depends(conectar)):
    p = db.get(Personagem, id)
    if not p:
        raise HTTPException(404, "Não encontrado")
    return p


@app.post("/personagens", response_model=Personagem, status_code=201)
def cadastrar(dados: PersonagemCreate, db: Session = Depends(conectar)):
    checar_casa(db, dados.casa_id)
    p = Personagem.model_validate(dados)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@app.put("/personagens/{id}", response_model=Personagem)
def atualizar(id: int, dados: PersonagemCreate, db: Session = Depends(conectar)):
    p = db.get(Personagem, id)
    if not p:
        raise HTTPException(404, "Não encontrado")
    checar_casa(db, dados.casa_id)
    for campo, valor in dados.model_dump().items():
        setattr(p, campo, valor)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@app.delete("/personagens/{id}")
def excluir(id: int, db: Session = Depends(conectar)):
    p = db.get(Personagem, id)
    if not p:
        raise HTTPException(404, "Não encontrado")
    db.delete(p)
    db.commit()
    return {"mensagem": "Excluído"}