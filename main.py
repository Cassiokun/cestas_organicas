from fastapi import FastAPI

from app.routes import assinantes, assinaturas
from app.routes.erros import registrar_tratadores

app = FastAPI(
    title="API de Cestas Orgânicas por Assinatura",
    description="Prova final de POO: classe abstrata, composição, exceções próprias e JSON.",
)

app.include_router(assinantes.router)
app.include_router(assinaturas.router)
registrar_tratadores(app)
