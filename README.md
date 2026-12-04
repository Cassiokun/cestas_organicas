# API de Cestas Orgânicas por Assinatura

Prova final de POO (FATEC Mogi das Cruzes). Backend em FastAPI, arquitetura em camadas, dados em JSON.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

## Testes

```bash
pytest -v
```

## Estrutura

```
app/
  data/          repositorio.py (Repositorio abstrato + RepositorioJson) e os .json
  models/        plano.py, assinante.py, assinatura.py, excecoes.py
  controllers/   regras de aplicação (chamam models e repositório)
  routes/        FastAPI: schemas, rotas e tradução de erros em HTTP
tests/           pytest
main.py
```

## Rotas (10)

| Método | Caminho | Códigos |
|---|---|---|
| GET | /assinantes | 200 |
| GET | /assinantes/{id} | 200, 404 |
| POST | /assinantes | 201, 409, 422 |
| GET | /assinaturas?plano=&status= | 200 |
| GET | /assinaturas/{id} | 200, 404 |
| POST | /assinaturas | 201, 404, 422 |
| PUT | /assinaturas/{id} (troca o plano) | 200, 404, 409, 422 |
| PATCH | /assinaturas/{id}/status (ativa, pausada, cancelada) | 200, 404, 409, 422 |
| DELETE | /assinaturas/{id} | 204, 404 |
| GET | /assinantes/{id}/proximas-entregas?quantidade=3 | 200, 404, 409 |

## Roteiro da demonstração no Swagger

1. `POST /assinantes` com `{"nome": "Maria Silva", "email": "maria@email.com"}` → 201
2. `POST /assinaturas` com `{"assinante_id": 1, "plano": "quinzenal"}` → 201 (valor_mensal 90.0)
3. `GET /assinaturas/999` → **404**
4. `PATCH /assinaturas/1/status` com `{"status": "pausada"}`, depois `{"status": "ativa"}`, e repetir; a terceira pausa → **409**
5. `GET /assinantes/1/proximas-entregas?quantidade=3` → datas das próximas entregas
6. Parar o servidor (Ctrl+C), subir de novo e fazer `GET /assinaturas/1`: os dados continuam lá

Para zerar os dados antes da apresentação, deixe `app/data/assinantes.json` e `app/data/assinaturas.json` contendo apenas `[]`.
