from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Any
from models.database import get_db, Cotizacion, ItemCotizacion, Cliente
from services.cotizador import calcular_cotizacion

router = APIRouter()


class ItemIn(BaseModel):
    numero: int = 1
    cantidad: int = 1
    ancho_mm: float = 0
    largo_mm: float = 0
    espesor: str = "2"
    material: str = "CR"
    descripcion: Optional[str] = ""
    proc_corte: bool = True
    proc_laser: bool = False
    proc_doblez: bool = False
    num_dobleces: int = 0
    proc_soldadura: bool = False
    proc_pintura: bool = False
    proc_punzonado: bool = False
    perimetro_m: float = 0.0
    fuente_ia: bool = False


class CotizacionIn(BaseModel):
    cliente_codigo: int
    solicitante: Optional[str] = ""
    proyecto: Optional[str] = ""
    responsable: Optional[str] = "MAIRA FORERO"
    fecha_inicio: Optional[str] = ""
    margen: float = 35.0
    iva: bool = False
    items: List[ItemIn] = []
    notas_ia: Optional[str] = ""


@router.post("/calcular")
def calcular(data: CotizacionIn):
    """Calcula precios sin guardar — para vista previa en tiempo real."""
    items_dict = [it.dict() for it in data.items]
    resultado = calcular_cotizacion(items_dict, data.margen, data.iva)
    return resultado


@router.post("/", status_code=201)
def crear(data: CotizacionIn, estado: str = "BORRADOR", db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.codigo == data.cliente_codigo).first()
    if not cliente:
        raise HTTPException(404, f"Cliente {data.cliente_codigo} no encontrado")

    items_dict = [it.dict() for it in data.items]
    calc = calcular_cotizacion(items_dict, data.margen, data.iva)

    cot = Cotizacion(
        cliente_id=cliente.id,
        solicitante=data.solicitante,
        proyecto=data.proyecto,
        responsable=data.responsable,
        fecha_inicio=data.fecha_inicio,
        margen=data.margen,
        iva=data.iva,
        subtotal_mat=sum(it.get("_calc", {}).get("costo_material", 0) for it in calc["items"]),
        subtotal_proc=sum(it.get("_calc", {}).get("costo_corte", 0) + it.get("_calc", {}).get("costo_doblez", 0) for it in calc["items"]),
        total_costo=calc["subtotal_costo"],
        total_precio=calc["total"],
        estado=estado,
        notas_ia=data.notas_ia,
    )
    db.add(cot); db.flush()

    for it_dict in calc["items"]:
        c = it_dict.get("_calc", {})
        item = ItemCotizacion(
            cotizacion_id=cot.id,
            numero=it_dict.get("numero", 1),
            cantidad=it_dict.get("cantidad", 1),
            ancho_mm=it_dict.get("ancho_mm", 0),
            largo_mm=it_dict.get("largo_mm", 0),
            espesor=str(it_dict.get("espesor", "2")),
            material=it_dict.get("material", "CR"),
            descripcion=it_dict.get("descripcion", ""),
            proc_corte=it_dict.get("proc_corte", True),
            proc_laser=it_dict.get("proc_laser", False),
            proc_doblez=it_dict.get("proc_doblez", False),
            num_dobleces=it_dict.get("num_dobleces", 0),
            proc_soldadura=it_dict.get("proc_soldadura", False),
            proc_pintura=it_dict.get("proc_pintura", False),
            proc_punzonado=it_dict.get("proc_punzonado", False),
            peso_kg=c.get("peso_kg", 0),
            costo_material=c.get("costo_material", 0),
            costo_proceso=c.get("costo_corte", 0) + c.get("costo_doblez", 0),
            precio_unitario=c.get("precio_unitario", 0),
            precio_total=c.get("precio_total", 0),
            perimetro_m=it_dict.get("perimetro_m", 0),
            fuente_ia=it_dict.get("fuente_ia", False),
        )
        db.add(item)

    db.commit(); db.refresh(cot)
    return {"id": cot.id, "estado": cot.estado, "total": cot.total_precio}


@router.get("/")
def listar(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Cotizacion).order_by(Cotizacion.creado_en.desc()).offset(skip).limit(limit).all()


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db)):
    c = db.query(Cotizacion).filter(Cotizacion.id == id).first()
    if not c:
        raise HTTPException(404, "Cotización no encontrada")
    return c


@router.patch("/{id}/aprobar")
def aprobar(id: int, db: Session = Depends(get_db)):
    c = db.query(Cotizacion).filter(Cotizacion.id == id).first()
    if not c:
        raise HTTPException(404, "Cotización no encontrada")
    c.estado = "APROBADA"
    db.commit()
    return {"ok": True, "cotizacion_id": id}
