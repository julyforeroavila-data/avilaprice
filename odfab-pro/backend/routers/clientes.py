from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from models.database import get_db, Cliente

router = APIRouter()


class ClienteIn(BaseModel):
    codigo: int
    nombre: str
    atencion: Optional[str] = ""
    telefono: Optional[str] = ""
    direccion: Optional[str] = ""
    ciudad: Optional[str] = "BOGOTÁ"
    responsable: Optional[str] = ""
    material: Optional[str] = ""
    calibre: Optional[str] = ""
    estado_mat: Optional[str] = ""
    procedencia: Optional[str] = ""
    notas: Optional[str] = ""


@router.get("/")
def listar(skip: int = 0, limit: int = 300, q: str = "", db: Session = Depends(get_db)):
    query = db.query(Cliente).filter(Cliente.activo == True)
    if q:
        query = query.filter(
            Cliente.nombre.ilike(f"%{q}%") |
            Cliente.codigo.cast(str).ilike(f"%{q}%") |
            Cliente.atencion.ilike(f"%{q}%")
        )
    return query.offset(skip).limit(limit).all()


@router.get("/{codigo}")
def obtener(codigo: int, db: Session = Depends(get_db)):
    c = db.query(Cliente).filter(Cliente.codigo == codigo).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    return c


@router.post("/", status_code=201)
def crear(data: ClienteIn, db: Session = Depends(get_db)):
    if db.query(Cliente).filter(Cliente.codigo == data.codigo).first():
        raise HTTPException(400, f"Código {data.codigo} ya existe")
    c = Cliente(**data.dict(), es_nuevo=True)
    db.add(c); db.commit(); db.refresh(c)
    return c


@router.put("/{codigo}")
def actualizar(codigo: int, data: ClienteIn, db: Session = Depends(get_db)):
    c = db.query(Cliente).filter(Cliente.codigo == codigo).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    for k, v in data.dict().items():
        setattr(c, k, v)
    db.commit(); db.refresh(c)
    return c


@router.delete("/{codigo}")
def eliminar(codigo: int, db: Session = Depends(get_db)):
    c = db.query(Cliente).filter(Cliente.codigo == codigo).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    if not c.es_nuevo:
        raise HTTPException(403, "Solo se pueden eliminar clientes agregados en el sistema")
    c.activo = False
    db.commit()
    return {"ok": True}


@router.get("/{codigo}/historial")
def historial(codigo: int, db: Session = Depends(get_db)):
    c = db.query(Cliente).filter(Cliente.codigo == codigo).first()
    if not c:
        raise HTTPException(404, "Cliente no encontrado")
    return {
        "cotizaciones": [
            {"id": ct.id, "proyecto": ct.proyecto, "total": ct.total_precio,
             "estado": ct.estado, "fecha": str(ct.creado_en)[:10]}
            for ct in c.cotizaciones
        ],
        "ordenes": [
            {"numero_of": o.numero_of, "proyecto": o.proyecto,
             "estado": o.estado, "fecha": str(o.creado_en)[:10]}
            for o in c.ordenes
        ],
    }
