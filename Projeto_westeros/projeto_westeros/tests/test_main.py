from fastapi.testclient import TestClient
from main import app

cliente = TestClient(app)

def test_listar():
    resposta = cliente.get("/personagens")
    assert resposta.status_code == 200

def test_cadastrar_com_idade_negativa():
    resposta = cliente.post("/personagens", json={
        "nome": "Arya Stark",
        "casa": "Stark",
        "titulo": "Ninguém",
        "idade": -5,
        "vivo": True
    })

    assert resposta.status_code == 422

def test_nome_obrigatorio():
    resposta = cliente.post("/personagens", json={
        "casa": "Stark",
        "idade": 18,
        "vivo": True
    })

    assert resposta.status_code == 422