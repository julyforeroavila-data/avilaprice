"""
ODFAB Pro — Backend FastAPI
Empresa: Avila & Avila Ingenieros Eléctricos SAS
NIT: 900.095.273-6
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from routers import clientes, cotizaciones, archivos, ordenes

app = FastAPI(
    title="ODFAB Pro API",
    description="Sistema de cotización y órdenes de fabricación — Avila & Avila",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # En producción: tu dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(clientes.router,     prefix="/api/clientes",     tags=["Clientes"])
app.include_router(cotizaciones.router, prefix="/api/cotizaciones",  tags=["Cotizaciones"])
app.include_router(archivos.router,     prefix="/api/archivos",      tags=["Archivos"])
app.include_router(ordenes.router,      prefix="/api/ordenes",       tags=["Órdenes de Fabricación"])

@app.get("/")
def root():
    return {"status": "ok", "sistema": "ODFAB Pro", "version": "1.0.0"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
