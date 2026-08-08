"""
Base de datos SQLite con SQLAlchemy
En producción: cambiar DATABASE_URL a PostgreSQL
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./odfab.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Cliente(Base):
    __tablename__ = "clientes"
    id          = Column(Integer, primary_key=True, index=True)
    codigo      = Column(Integer, unique=True, index=True)
    nombre      = Column(String(200), nullable=False)
    atencion    = Column(String(150))
    telefono    = Column(String(60))
    direccion   = Column(String(250))
    ciudad      = Column(String(80))
    responsable = Column(String(100))
    material    = Column(String(60))
    calibre     = Column(String(20))
    estado_mat  = Column(String(40))
    procedencia = Column(String(40))
    notas       = Column(Text)
    activo      = Column(Boolean, default=True)
    es_nuevo    = Column(Boolean, default=False)
    creado_en   = Column(DateTime, default=datetime.utcnow)
    ordenes     = relationship("OrdenFabricacion", back_populates="cliente_rel")
    cotizaciones= relationship("Cotizacion", back_populates="cliente_rel")


class Cotizacion(Base):
    __tablename__ = "cotizaciones"
    id           = Column(Integer, primary_key=True, index=True)
    cliente_id   = Column(Integer, ForeignKey("clientes.id"))
    solicitante  = Column(String(150))
    proyecto     = Column(String(80))
    responsable  = Column(String(100))
    fecha_inicio = Column(String(20))
    margen       = Column(Float, default=35.0)
    iva          = Column(Boolean, default=False)
    subtotal_mat = Column(Float, default=0)
    subtotal_proc= Column(Float, default=0)
    total_costo  = Column(Float, default=0)
    total_precio = Column(Float, default=0)
    estado       = Column(String(30), default="BORRADOR")  # BORRADOR, GUARDADA, APROBADA
    archivo_plano= Column(String(300))
    notas_ia     = Column(Text)
    creado_en    = Column(DateTime, default=datetime.utcnow)
    cliente_rel  = relationship("Cliente", back_populates="cotizaciones")
    items        = relationship("ItemCotizacion", back_populates="cotizacion", cascade="all, delete-orphan")
    orden        = relationship("OrdenFabricacion", back_populates="cotizacion", uselist=False)


class ItemCotizacion(Base):
    __tablename__ = "items_cotizacion"
    id             = Column(Integer, primary_key=True, index=True)
    cotizacion_id  = Column(Integer, ForeignKey("cotizaciones.id"))
    numero         = Column(Integer)
    cantidad       = Column(Integer, default=1)
    ancho_mm       = Column(Float, default=0)
    largo_mm       = Column(Float, default=0)
    espesor        = Column(String(10), default="2")
    material       = Column(String(60), default="CR")
    descripcion    = Column(String(300))
    # Procesos
    proc_corte     = Column(Boolean, default=True)
    proc_laser     = Column(Boolean, default=False)
    proc_doblez    = Column(Boolean, default=False)
    num_dobleces   = Column(Integer, default=0)
    proc_soldadura = Column(Boolean, default=False)
    proc_pintura   = Column(Boolean, default=False)
    proc_punzonado = Column(Boolean, default=False)
    # Costos calculados
    peso_kg        = Column(Float, default=0)
    costo_material = Column(Float, default=0)
    costo_proceso  = Column(Float, default=0)
    precio_unitario= Column(Float, default=0)
    precio_total   = Column(Float, default=0)
    perimetro_m    = Column(Float, default=0)  # Calculado del DXF
    fuente_ia      = Column(Boolean, default=False)
    cotizacion     = relationship("Cotizacion", back_populates="items")


class OrdenFabricacion(Base):
    __tablename__ = "ordenes_fabricacion"
    id           = Column(Integer, primary_key=True, index=True)
    numero_of    = Column(Integer, unique=True, index=True)
    cotizacion_id= Column(Integer, ForeignKey("cotizaciones.id"), nullable=True)
    cliente_id   = Column(Integer, ForeignKey("clientes.id"))
    solicitante  = Column(String(150))
    proyecto     = Column(String(80))
    responsable  = Column(String(100))
    fecha_inicio = Column(String(20))
    fecha_fin    = Column(String(20))
    estado       = Column(String(30), default="ABIERTA")  # ABIERTA, EN_PROCESO, ENTREGADA
    total        = Column(Float, default=0)
    notas        = Column(Text)
    creado_en    = Column(DateTime, default=datetime.utcnow)
    cliente_rel  = relationship("Cliente", back_populates="ordenes")
    cotizacion   = relationship("Cotizacion", back_populates="orden")
    remisiones   = relationship("Remision", back_populates="orden")


class Remision(Base):
    __tablename__ = "remisiones"
    id         = Column(Integer, primary_key=True, index=True)
    numero     = Column(String(20), unique=True)
    orden_id   = Column(Integer, ForeignKey("ordenes_fabricacion.id"))
    tipo       = Column(String(20), default="TOTAL")  # TOTAL, PARCIAL
    fecha      = Column(String(20))
    creado_en  = Column(DateTime, default=datetime.utcnow)
    orden      = relationship("OrdenFabricacion", back_populates="remisiones")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
