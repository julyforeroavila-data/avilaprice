"""
Router para subida y análisis de archivos de planos.
POST /api/archivos/analizar  → recibe archivo, retorna ítems
"""
import os, shutil, uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from services.analizador import analizar_archivo

router = APIRouter()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

EXTENSIONES_PERMITIDAS = {
    "dxf", "dwg", "pdf", "jpg", "jpeg", "png", "webp",
    "step", "stp", "sldprt", "iges", "igs"
}
MAX_MB = 20


@router.post("/analizar")
async def analizar_plano(archivo: UploadFile = File(...)):
    """
    Recibe un archivo de plano y retorna ítems detectados.
    - DXF/DWG → parser local ezdxf (sin IA, 100% preciso en geometría)
    - PDF/imagen → Claude Vision API
    - STEP/SolidWorks → mensaje con instrucciones
    """
    ext = Path(archivo.filename).suffix.lower().lstrip(".")
    if ext not in EXTENSIONES_PERMITIDAS:
        raise HTTPException(400, f"Formato .{ext} no soportado")

    # Validar tamaño
    contenido = await archivo.read()
    mb = len(contenido) / (1024 * 1024)
    if mb > MAX_MB:
        raise HTTPException(413, f"Archivo muy grande ({mb:.1f} MB, máx {MAX_MB} MB)")

    # Guardar temporalmente
    nombre_temp = f"{uuid.uuid4().hex}.{ext}"
    ruta_temp = UPLOAD_DIR / nombre_temp
    with open(ruta_temp, "wb") as f:
        f.write(contenido)

    try:
        resultado = await analizar_archivo(str(ruta_temp), archivo.filename)
    except Exception as e:
        raise HTTPException(500, f"Error analizando archivo: {e}")
    finally:
        # Borrar archivo temporal
        if ruta_temp.exists():
            ruta_temp.unlink()

    return {
        "archivo": archivo.filename,
        "extension": ext,
        "tamano_mb": round(mb, 2),
        **resultado
    }


@router.get("/extensiones")
def extensiones_soportadas():
    return {
        "soportadas": list(EXTENSIONES_PERMITIDAS),
        "recomendadas": ["dxf", "pdf", "jpg", "png"],
        "notas": {
            "dxf": "Mejor opción — perímetro exacto sin IA",
            "pdf": "Claude Vision extrae todas las cotas",
            "dwg": "Exportar como DXF primero desde AutoCAD",
            "step": "Exportar vista de corte como DXF o PDF"
        }
    }
