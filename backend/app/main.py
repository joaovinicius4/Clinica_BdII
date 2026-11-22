from fastapi import Depends, FastAPI
from app.core.sessoes import usuario_atual
from app.routers.autenticacao import router as autenticacao_router
from app.routers.usuarios import router as usuarios_router
from app.routers.pacientes import router as pacientes_router
from app.routers.profissionais import router as profissionais_router
from app.routers.especialidades import router as especialidades_router
from app.routers.profissional_especialidade import router as profissional_especialidade_router
from app.routers.consultorios import router as consultorios_router
from app.routers.disponibilidade import router as disponibilidade_router
from app.routers.bloqueios_profissionais import router as bloqueios_profissionais_router
from app.routers.agendamentos import router as agendamentos_router

app = FastAPI()
app.include_router(autenticacao_router)
app.include_router(usuarios_router, dependencies=[Depends(usuario_atual)])
app.include_router(pacientes_router, dependencies=[Depends(usuario_atual)])
app.include_router(profissionais_router, dependencies=[Depends(usuario_atual)])
app.include_router(especialidades_router, dependencies=[Depends(usuario_atual)])
app.include_router(profissional_especialidade_router, dependencies=[Depends(usuario_atual)])
app.include_router(consultorios_router, dependencies=[Depends(usuario_atual)])
app.include_router(disponibilidade_router, dependencies=[Depends(usuario_atual)])
app.include_router(bloqueios_profissionais_router, dependencies=[Depends(usuario_atual)])
app.include_router(agendamentos_router, dependencies=[Depends(usuario_atual)])
@app.get("/")
def inicio():
    return {"mensagem": "API da clínica funcionando"}
