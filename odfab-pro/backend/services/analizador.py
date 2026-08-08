"""
Servicio de análisis de archivos de planos.

- DXF / DWG  → ezdxf (parser local, sin IA)
- PDF        → pdfplumber para texto + Claude Vision para geometría
- Imágenes   → Claude Vision directamente

Retorna lista de ítems estandarizada para pre-llenar el cotizador.
"""
import os, math, base64, json, tempfile
from pathlib import Path
from typing import Optional
import anthropic

# ezdxf: pip install ezdxf
try:
    import ezdxf
    EZDXF_OK = True
except ImportError:
    EZDXF_OK = False

# pdfplumber: pip install pdfplumber
try:
    import pdfplumber
    PDF_OK = True
except ImportError:
    PDF_OK = False

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

PROMPT_PLANO = """Eres experto en planos metalmecánicos colombianos. Analiza este plano técnico y extrae TODOS los ítems/piezas para una orden de fabricación de corte láser y doblez.

Responde SOLO con JSON válido, sin texto adicional, sin backticks:
{
  "items": [
    {
      "cantidad": 1,
      "ancho_mm": 300,
      "largo_mm": 500,
      "espesor": "2",
      "material": "CR",
      "descripcion": "Descripción de la pieza",
      "proc_corte": true,
      "proc_laser": false,
      "proc_doblez": false,
      "num_dobleces": 0,
      "proc_soldadura": false,
      "proc_pintura": false,
      "perimetro_m": 0
    }
  ],
  "observaciones": "Nota sobre el plano",
  "confianza": "alta"
}

Materiales válidos: CR, HR, A36, INOX 304, INOX 316, ALUMINIO 5052, ALUMINIO 6061, GALVANIZADO, POLICARBONATO
Espesores válidos (mm): 0.5, 0.7, 0.9, 1, 1.2, 1.5, 2, 3, 4, 5, 6, 8, 10, 12
Si no puedes determinar un valor exacto, usa null.
Extrae TODOS los ítems visibles en el plano."""


# ─────────────────────────────────────────────
# DISPATCHER PRINCIPAL
# ─────────────────────────────────────────────
async def analizar_archivo(ruta: str, nombre: str) -> dict:
    """
    Punto de entrada. Detecta tipo y delega al parser correcto.
    Retorna: { items, observaciones, confianza, fuente, error? }
    """
    ext = Path(nombre).suffix.lower().lstrip(".")

    if ext == "dxf":
        return analizar_dxf(ruta)
    elif ext == "dwg":
        return {"items": [], "fuente": "DWG", "observaciones":
                "DWG requiere conversión previa a DXF. Usa AutoCAD → Guardar como DXF R2010.",
                "confianza": "baja", "error": "dwg_no_soportado"}
    elif ext == "pdf":
        return await analizar_pdf(ruta)
    elif ext in ("jpg", "jpeg", "png", "webp"):
        return await analizar_imagen(ruta, ext)
    elif ext in ("step", "stp", "sldprt", "iges", "igs"):
        return {"items": [], "fuente": "3D", "observaciones":
                f"Archivo 3D ({ext.upper()}) detectado. Exporta la vista de corte como DXF o una imagen del plano técnico.",
                "confianza": "baja"}
    else:
        return {"items": [], "fuente": "Desconocido",
                "observaciones": f"Formato .{ext} no soportado.", "confianza": "baja"}


# ─────────────────────────────────────────────
# PARSER DXF — ezdxf (local, sin IA)
# ─────────────────────────────────────────────
def analizar_dxf(ruta: str) -> dict:
    if not EZDXF_OK:
        return {"items": [], "fuente": "DXF", "error": "ezdxf_no_instalado",
                "observaciones": "Instala ezdxf: pip install ezdxf"}
    try:
        doc = ezdxf.readfile(ruta)
        msp = doc.modelspace()

        stats = {
            "lineas": 0, "arcos": 0, "circulos": 0,
            "lwpolylines": 0, "total_len": 0.0,
            "min_x": float("inf"), "max_x": float("-inf"),
            "min_y": float("inf"), "max_y": float("-inf"),
        }

        def update_bbox(x, y):
            stats["min_x"] = min(stats["min_x"], x)
            stats["max_x"] = max(stats["max_x"], x)
            stats["min_y"] = min(stats["min_y"], y)
            stats["max_y"] = max(stats["max_y"], y)

        for ent in msp:
            t = ent.dxftype()

            if t == "LINE":
                s, e = ent.dxf.start, ent.dxf.end
                L = math.hypot(e.x - s.x, e.y - s.y)
                stats["total_len"] += L
                stats["lineas"] += 1
                for p in (s, e):
                    update_bbox(p.x, p.y)

            elif t == "ARC":
                r = ent.dxf.radius
                sa = math.radians(ent.dxf.start_angle)
                ea = math.radians(ent.dxf.end_angle)
                angle = ea - sa if ea > sa else (2 * math.pi - (sa - ea))
                stats["total_len"] += r * abs(angle)
                stats["arcos"] += 1
                cx, cy = ent.dxf.center.x, ent.dxf.center.y
                update_bbox(cx - r, cy - r)
                update_bbox(cx + r, cy + r)

            elif t == "CIRCLE":
                r = ent.dxf.radius
                stats["total_len"] += 2 * math.pi * r
                stats["circulos"] += 1
                cx, cy = ent.dxf.center.x, ent.dxf.center.y
                update_bbox(cx - r, cy - r)
                update_bbox(cx + r, cy + r)

            elif t == "LWPOLYLINE":
                pts = list(ent.get_points())
                for i in range(len(pts) - 1):
                    dx = pts[i + 1][0] - pts[i][0]
                    dy = pts[i + 1][1] - pts[i][1]
                    stats["total_len"] += math.hypot(dx, dy)
                if ent.closed and len(pts) > 1:
                    dx = pts[0][0] - pts[-1][0]
                    dy = pts[0][1] - pts[-1][1]
                    stats["total_len"] += math.hypot(dx, dy)
                stats["lwpolylines"] += 1
                for p in pts:
                    update_bbox(p[0], p[1])

            elif t == "SPLINE":
                # Aproximar spline por sus puntos de control
                try:
                    cpts = list(ent.control_points)
                    for i in range(len(cpts) - 1):
                        dx = cpts[i+1][0] - cpts[i][0]
                        dy = cpts[i+1][1] - cpts[i][1]
                        stats["total_len"] += math.hypot(dx, dy)
                except:
                    pass

        # Calcular bounding box en mm (DXF suele estar en mm)
        largo_mm = round(stats["max_x"] - stats["min_x"]) if stats["max_x"] != float("-inf") else 0
        ancho_mm = round(stats["max_y"] - stats["min_y"]) if stats["max_y"] != float("-inf") else 0
        perim_m  = round(stats["total_len"] / 1000, 4)  # mm → m

        entidades = stats["lineas"] + stats["arcos"] + stats["circulos"] + stats["lwpolylines"]

        item = {
            "cantidad": 1,
            "ancho_mm": ancho_mm,
            "largo_mm": largo_mm,
            "espesor": "2",
            "material": "CR",
            "descripcion": "Pieza extraída de DXF",
            "proc_corte": True,
            "proc_laser": False,
            "proc_doblez": False,
            "num_dobleces": 0,
            "proc_soldadura": False,
            "proc_pintura": False,
            "perimetro_m": perim_m,
        }

        obs = (f"DXF parseado: {entidades} entidades · "
               f"Perímetro real {perim_m} m · "
               f"BBox {largo_mm}×{ancho_mm} mm · "
               f"Confirma espesor y material")

        return {
            "items": [item],
            "observaciones": obs,
            "confianza": "alta",
            "fuente": "DXF Parser (ezdxf)",
            "stats": stats,
        }

    except Exception as ex:
        return {"items": [], "fuente": "DXF", "error": str(ex),
                "observaciones": f"Error leyendo DXF: {ex}"}


# ─────────────────────────────────────────────
# CLAUDE VISION — PDF
# ─────────────────────────────────────────────
async def analizar_pdf(ruta: str) -> dict:
    with open(ruta, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": [
                {"type": "document",
                 "source": {"type": "base64", "media_type": "application/pdf", "data": data}},
                {"type": "text", "text": PROMPT_PLANO},
            ]
        }]
    )

    raw = msg.content[0].text
    parsed = json.loads(raw.replace("```json", "").replace("```", "").strip())
    parsed["fuente"] = "Claude Vision (PDF)"
    return parsed


# ─────────────────────────────────────────────
# CLAUDE VISION — Imagen
# ─────────────────────────────────────────────
async def analizar_imagen(ruta: str, ext: str) -> dict:
    mt_map = {"jpg": "image/jpeg", "jpeg": "image/jpeg",
               "png": "image/png", "webp": "image/webp"}
    mt = mt_map.get(ext, "image/jpeg")

    with open(ruta, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image",
                 "source": {"type": "base64", "media_type": mt, "data": data}},
                {"type": "text", "text": PROMPT_PLANO},
            ]
        }]
    )

    raw = msg.content[0].text
    parsed = json.loads(raw.replace("```json", "").replace("```", "").strip())
    parsed["fuente"] = f"Claude Vision ({ext.upper()})"
    return parsed
