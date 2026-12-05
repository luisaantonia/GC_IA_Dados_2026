# Cadastro de Personagens de Westeros

API feita com Python e FastAPI para cadastrar, consultar, atualizar e remover personagens de Westeros. Os dados ficam salvos em um banco SQLite.

## Tecnologias

- Python
- FastAPI
- SQLModel
- SQLite

## Como instalar

```bash
py -m pip install -r requirements.txt
```

## Como rodar

```bash
py -m uvicorn main:app --reload
```

Depois é só abrir no navegador:

- Site: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/docs

## Endpoints

| Método | Rota | O que faz |
|---|---|---|
| POST | /personagens | Cadastra um personagem |
| GET | /personagens | Lista os personagens |
| GET | /personagens/{id} | Consulta um personagem |
| PUT | /personagens/{id} | Atualiza um personagem |
| DELETE | /personagens/{id} | Remove um personagem |
| POST | /casas | Cadastra uma casa |
| GET | /casas | Lista as casas |

## Exemplo de personagem

```json
{
  "nome": "Arya Stark",
  "casa_id": 1,
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```

Obs.: cadastre uma casa antes, para ter um `casa_id` válido.

## Validações

- Nome e casa são obrigatórios
- A idade não pode ser negativa

Se algum dado estiver errado, a API responde com erro 422.

## Prints do Swagger

![Rotas no Swagger](prints/01-rotas.png)

![Cadastro de personagem](prints/02-post-personagem.png)

![Listagem de personagens](prints/03-get-lista.png)

![Erro 422](prints/04-erro-422.png)