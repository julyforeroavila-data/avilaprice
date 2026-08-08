"""
Motor de cotización — precios mercado colombiano 2025 (COP)
Referencia: Diaco, Ferrasa, Corpacero, Aceros y Aluminios
"""
from dataclasses import dataclass, field
from typing import Optional

# ─────────────────────────────────────────────
# TABLAS DE PRECIOS
# ─────────────────────────────────────────────
MATERIALES = {
    "CR":          {"nombre": "Acero CR (Lam. Frío)",      "densidad": 7.85, "fc": 1.05, "fd": 1.05, "precio_kg": 4600},
    "HR":          {"nombre": "Acero HR (Lam. Caliente)",  "densidad": 7.85, "fc": 1.0,  "fd": 1.0,  "precio_kg": 3900},
    "A36":         {"nombre": "Acero A36",                 "densidad": 7.85, "fc": 1.0,  "fd": 1.0,  "precio_kg": 4200},
    "INOX 304":    {"nombre": "Inoxidable 304",            "densidad": 7.93, "fc": 1.8,  "fd": 1.4,  "precio_kg": 15500},
    "INOX 316":    {"nombre": "Inoxidable 316",            "densidad": 8.00, "fc": 2.0,  "fd": 1.5,  "precio_kg": 21500},
    "ALUMINIO 5052":{"nombre": "Aluminio 5052",            "densidad": 2.68, "fc": 0.9,  "fd": 1.1,  "precio_kg": 13200},
    "ALUMINIO 6061":{"nombre": "Aluminio 6061-T6",         "densidad": 2.70, "fc": 0.95, "fd": 1.15, "precio_kg": 14800},
    "GALVANIZADO": {"nombre": "Acero Galvanizado",         "densidad": 7.85, "fc": 1.1,  "fd": 1.05, "precio_kg": 5200},
    "POLICARBONATO":{"nombre": "Policarbonato",            "densidad": 1.20, "fc": 0.7,  "fd": 0.0,  "precio_kg": 8000},
}

# COP / metro lineal de corte (por espesor en mm)
TARIFA_LASER = {
    0.5: 320, 0.7: 360, 0.9: 440, 1.0: 480, 1.2: 560,
    1.5: 640, 2.0: 800, 3.0: 1120, 4.0: 1440, 5.0: 1800,
    6.0: 2200, 8.0: 2900, 10.0: 3800, 12.0: 4800,
}

# COP / doblez (por espesor en mm)
TARIFA_DOBLEZ = {
    0.5: 1000, 0.7: 1100, 0.9: 1300, 1.0: 1400, 1.2: 1600,
    1.5: 1900, 2.0: 2400, 3.0: 3400, 4.0: 4400, 5.0: 5600,
    6.0: 7200, 8.0: 10000, 10.0: 13000, 12.0: 16000,
}

SETUP_LASER  = 60_000   # COP por trabajo
SETUP_DOBLEZ = 32_000   # COP por setup doblez
POSICIONAMIENTO = 2_000  # COP por pieza

DESCUENTOS_VOLUMEN = [
    (1, 4, 0), (5, 9, 5), (10, 24, 8),
    (25, 49, 12), (50, 99, 15), (100, 9999, 20),
]

IVA = 0.19


# ─────────────────────────────────────────────
# CÁLCULO POR ÍTEM
# ─────────────────────────────────────────────
@dataclass
class ResultadoItem:
    peso_kg:         float = 0.0
    perim_m:         float = 0.0
    costo_material:  float = 0.0
    costo_corte:     float = 0.0
    costo_doblez:    float = 0.0
    costo_soldadura: float = 0.0
    costo_pintura:   float = 0.0
    costo_total_unit:float = 0.0
    precio_unitario: float = 0.0
    precio_total:    float = 0.0


def calcular_item(
    cantidad: int,
    ancho_mm: float,
    largo_mm: float,
    espesor: str,
    material: str,
    proc_corte: bool = True,
    proc_laser: bool = False,
    proc_doblez: bool = False,
    num_dobleces: int = 0,
    proc_soldadura: bool = False,
    proc_pintura: bool = False,
    perim_dxf: float = 0.0,   # Si viene del DXF, usa este
    margen_pct: float = 35.0,
    con_iva: bool = False,
) -> ResultadoItem:

    mat = MATERIALES.get(material, MATERIALES["CR"])
    esp = _parsear_espesor(espesor)
    r = ResultadoItem()

    # ── Peso ──────────────────────────────────
    r.peso_kg = ((ancho_mm / 10) * (largo_mm / 10) * (esp / 10) * mat["densidad"]) / 1000

    # ── Material ─────────────────────────────
    r.costo_material = r.peso_kg * mat["precio_kg"]

    # ── Perímetro ────────────────────────────
    r.perim_m = perim_dxf if perim_dxf > 0 else (2 * (ancho_mm + largo_mm)) / 1000

    # ── Corte / Láser ────────────────────────
    if proc_corte or proc_laser:
        tarifa = _tarifa_laser(esp) * mat["fc"]
        r.costo_corte = r.perim_m * tarifa

    # ── Doblez ───────────────────────────────
    if proc_doblez and num_dobleces > 0:
        tarifa_d = _tarifa_doblez(esp) * mat["fd"]
        r.costo_doblez = num_dobleces * tarifa_d

    # ── Soldadura (~15% del material) ────────
    if proc_soldadura:
        r.costo_soldadura = r.costo_material * 0.15

    # ── Pintura (~16% del material) ──────────
    if proc_pintura:
        r.costo_pintura = r.costo_material * 0.16

    # ── Totales ──────────────────────────────
    r.costo_total_unit = (r.costo_material + r.costo_corte +
                          r.costo_doblez + r.costo_soldadura + r.costo_pintura)
    sin_iva = r.costo_total_unit * (1 + margen_pct / 100)
    r.precio_unitario = sin_iva * (1 + IVA) if con_iva else sin_iva
    r.precio_total = r.precio_unitario * cantidad
    return r


def calcular_cotizacion(items: list, margen_pct: float, con_iva: bool) -> dict:
    """Recalcula todos los ítems y devuelve totales."""
    subtotal_costo = 0.0
    subtotal_precio = 0.0

    for it in items:
        res = calcular_item(
            cantidad=it.get("cantidad", 1),
            ancho_mm=it.get("ancho_mm", 0),
            largo_mm=it.get("largo_mm", 0),
            espesor=str(it.get("espesor", "2")),
            material=it.get("material", "CR"),
            proc_corte=it.get("proc_corte", True),
            proc_laser=it.get("proc_laser", False),
            proc_doblez=it.get("proc_doblez", False),
            num_dobleces=it.get("num_dobleces", 0),
            proc_soldadura=it.get("proc_soldadura", False),
            proc_pintura=it.get("proc_pintura", False),
            perim_dxf=it.get("perim_dxf", 0.0),
            margen_pct=margen_pct,
            con_iva=con_iva,
        )
        it["_calc"] = {
            "peso_kg": round(res.peso_kg, 4),
            "perim_m": round(res.perim_m, 4),
            "costo_material": round(res.costo_material),
            "costo_corte": round(res.costo_corte),
            "costo_doblez": round(res.costo_doblez),
            "costo_soldadura": round(res.costo_soldadura),
            "costo_pintura": round(res.costo_pintura),
            "costo_total_unit": round(res.costo_total_unit),
            "precio_unitario": round(res.precio_unitario),
            "precio_total": round(res.precio_total),
        }
        subtotal_costo  += res.costo_total_unit * it.get("cantidad", 1)
        subtotal_precio += res.precio_total

    ganancia = subtotal_precio - subtotal_costo
    iva_monto = subtotal_precio * IVA if con_iva else 0

    return {
        "items": items,
        "subtotal_costo": round(subtotal_costo),
        "ganancia": round(ganancia),
        "iva_monto": round(iva_monto),
        "total": round(subtotal_precio + iva_monto),
        "total_usd": round((subtotal_precio + iva_monto) / 4100, 2),
    }


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def _parsear_espesor(espesor: str) -> float:
    FRACCIONES = {'1/8"': 3.175, '3/16"': 4.762, '1/4"': 6.35,
                  '3/8"': 9.525, '1/2"': 12.7}
    if espesor in FRACCIONES:
        return FRACCIONES[espesor]
    try:
        return float(espesor)
    except:
        return 2.0


def _tarifa_laser(esp: float) -> float:
    claves = sorted(TARIFA_LASER.keys())
    for k in claves:
        if esp <= k:
            return TARIFA_LASER[k]
    return TARIFA_LASER[max(claves)]


def _tarifa_doblez(esp: float) -> float:
    claves = sorted(TARIFA_DOBLEZ.keys())
    for k in claves:
        if esp <= k:
            return TARIFA_DOBLEZ[k]
    return TARIFA_DOBLEZ[max(claves)]
