from fastapi import FastAPI
from app.routers.pacientes import router as pacientes_router
from app.routers.profissionais import router as profissionais_router
from app.routers.especialidades import router as especialidades_router
from app.routers.profissional_especialidade import router as profissional_especialidade_router
from app.routers.consultorios import router as consultorios_router
from app.routers.disponibilidade import router as disponibilidade_router
from app.routers.bloqueios_profissionais import router as bloqueios_profissionais_router

app = FastAPI()
app.include_router(pacientes_router)
app.include_router(profissionais_router)
app.include_router(especialidades_router)
app.include_router(profissional_especialidade_router)
app.include_router(consultorios_router)
app.include_router(disponibilidade_router)
app.include_router(bloqueios_profissionais_router)
@app.get("/")
def inicio():
    return {"mensagem": "API da clínica funcionando"}
