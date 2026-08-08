from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from models.database import get_db, OrdenFabricacion, Cotizacion, Cliente

router = APIRouter()


class OrdenIn(BaseModel):
    cotizacion_id: Optional[int] = None
    cliente_codigo: int
    solicitante: Optional[str] = ""
    proyecto: Optional[str] = ""
    responsable: Optional[str] = "MAIRA FORERO"
    fecha_inicio: Optional[str] = ""
    fecha_fin: Optional[str] = ""
    notas: Optional[str] = ""


def _next_of(db: Session) -> int:
    last = db.query(OrdenFabricacion).order_by(OrdenFabricacion.numero_of.desc()).first()
    return (last.numero_of + 1) if last else 4290


@router.post("/", status_code=201)
def crear_desde_cotizacion(cotizacion_id: int, db: Session = Depends(get_db)):
    """Genera OF directamente desde una cotización aprobada."""
    cot = db.query(Cotizacion).filter(Cotizacion.id == cotizacion_id).first()
    if not cot:
        raise HTTPException(404, "Cotización no encontrada")
    if cot.orden:
        raise HTTPException(400, f"Ya existe OF-{cot.orden.numero_of} para esta cotización")

    numero = _next_of(db)
    of = OrdenFabricacion(
        numero_of=numero,
        cotizacion_id=cot.id,
        cliente_id=cot.cliente_id,
        solicitante=cot.solicitante,
        proyecto=cot.proyecto,
        responsable=cot.responsable,
        fecha_inicio=cot.fecha_inicio,
        total=cot.total_precio,
        estado="ABIERTA",
    )
    cot.estado = "APROBADA"
    db.add(of); db.commit(); db.refresh(of)
    return {"numero_of": of.numero_of, "id": of.id, "estado": of.estado}


@router.get("/")
def listar(skip: int = 0, limit: int = 50, estado: str = "", db: Session = Depends(get_db)):
    q = db.query(OrdenFabricacion).order_by(OrdenFabricacion.numero_of.desc())
    if estado:
        q = q.filter(OrdenFabricacion.estado == estado)
    return q.offset(skip).limit(limit).all()


@router.get("/{numero_of}")
def obtener(numero_of: int, db: Session = Depends(get_db)):
    of = db.query(OrdenFabricacion).filter(OrdenFabricacion.numero_of == numero_of).first()
    if not of:
        raise HTTPException(404, f"OF-{numero_of} no encontrada")
    return of


@router.patch("/{numero_of}/estado")
def cambiar_estado(numero_of: int, estado: str, db: Session = Depends(get_db)):
    ESTADOS = ["ABIERTA", "EN_PROCESO", "ENTREGADA", "CANCELADA"]
    if estado not in ESTADOS:
        raise HTTPException(400, f"Estado inválido. Válidos: {ESTADOS}")
    of = db.query(OrdenFabricacion).filter(OrdenFabricacion.numero_of == numero_of).first()
    if not of:
        raise HTTPException(404, f"OF-{numero_of} no encontrada")
    of.estado = estado
    db.commit()
    return {"ok": True, "numero_of": numero_of, "estado": estado}
