from fastapi import APIRouter
from app.presentation.api.v1.endpoints.ppr1001 import router as ppr1001_router
from app.presentation.api.v1.endpoints.egresos import router as egresos_router
from app.presentation.api.v1.endpoints.auth import router as auth_router
from app.presentation.api.v1.endpoints.salud_mental import router as salud_mental_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(ppr1001_router)
api_v1_router.include_router(egresos_router)
api_v1_router.include_router(salud_mental_router)
