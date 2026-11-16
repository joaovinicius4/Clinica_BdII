from fastapi import APIRouter, HTTPException, status
from app.services.profissionais import  consultar_profissionais

router = APIRouter(prefix="/profissionais", tags=["Profissionais"])

@router.get("")
def listar():
    return consultar_profissionais()