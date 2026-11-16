from fastapi import FastAPI
from app.routers.pacientes import router as pacientes_router

app = FastAPI()
app.include_router(pacientes_router)
@app.get("/")
def inicio():
    return {"mensagem": "API da clínica funcionando"}