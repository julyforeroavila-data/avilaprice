# ODFAB Pro — Sistema de cotización y OFs
**Avila & Avila Ingenieros Eléctricos SAS · NIT 900.095.273-6**

Stack: FastAPI + PostgreSQL + React + Vite  
Hosting gratuito: Render.com + Supabase + Vercel

---

## 📁 Estructura del repositorio

```
odfab-pro/
├── backend/              ← Python FastAPI
│   ├── main.py
│   ├── requirements.txt
│   ├── seed_clientes.py  ← Carga los 266 clientes
│   ├── models/
│   ├── routers/
│   └── services/
├── frontend/             ← React + Vite
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api/client.js
│   │   └── pages/
│   ├── package.json
│   └── vercel.json
├── render.yaml           ← Config automática Render.com
└── README.md
```

---

## 🚀 DEPLOY PASO A PASO (100% gratuito)

### PASO 1 — Subir a GitHub

```bash
# En tu computador, dentro de la carpeta odfab-pro:
git init
git add .
git commit -m "ODFAB Pro v1.0"
git branch -M main

# Crea un repositorio en github.com (privado recomendado)
git remote add origin https://github.com/TU_USUARIO/odfab-pro.git
git push -u origin main
```

### PASO 2 — Crear base de datos en Supabase (gratis)

1. Ve a **supabase.com** → Create new project
2. Nombre: `odfab-db` · Contraseña: (guárdala)
3. Espera ~2 minutos a que cree
4. Ve a **Settings → Database → Connection string → URI**
5. Copia la URL — se ve así:
   ```
   postgresql://postgres:[PASSWORD]@db.xxxx.supabase.co:5432/postgres
   ```
6. Guarda esta URL — la necesitas en el Paso 3

### PASO 3 — Desplegar backend en Render.com (gratis)

1. Ve a **render.com** → Sign up con GitHub
2. New → **Web Service** → conecta tu repo `odfab-pro`
3. Render detecta el `render.yaml` automáticamente
4. En **Environment Variables**, agrega:
   - `DATABASE_URL` → la URL de Supabase del Paso 2
   - `ANTHROPIC_API_KEY` → tu API key de anthropic.com
5. Click **Deploy** → espera ~5 minutos
6. Render te da una URL: `https://odfab-backend.onrender.com`

### PASO 4 — Cargar los 266 clientes

Una vez el backend esté desplegado:

```bash
# Opción A: desde tu computador local
cd backend
pip install -r requirements.txt
DATABASE_URL="tu-url-de-supabase" python seed_clientes.py

# Opción B: desde el shell de Render
# En Render → tu servicio → Shell → escribe:
python seed_clientes.py
```

### PASO 5 — Desplegar frontend en Vercel (gratis)

1. Ve a **vercel.com** → Sign up con GitHub
2. New Project → importa `odfab-pro`
3. **Root Directory**: `frontend`
4. **Environment Variables**:
   - `VITE_API_URL` → `https://odfab-backend.onrender.com`
5. Click **Deploy**
6. Vercel te da la URL: `https://odfab-pro.vercel.app`

**¡Listo!** El sistema está en la nube, accesible desde cualquier PC o celular.

---

## 📊 Conectar Power BI a PostgreSQL (Supabase)

1. Abre **Power BI Desktop** (Windows, gratis)
2. **Inicio → Obtener datos → Base de datos → PostgreSQL**
3. Si pide instalar driver: sigue el enlace y descarga Npgsql
4. Ingresa:
   - **Servidor**: `db.xxxx.supabase.co:5432`
   - **Base de datos**: `postgres`
5. Modo: **Importar** (para dashboards) o **DirectQuery** (tiempo real)
6. Usuario: `postgres` · Contraseña: la que creaste en Supabase
7. Selecciona las tablas:
   - `clientes` — base de clientes
   - `ordenes_fabricacion` — OFs con estado y total
   - `cotizaciones` — cotizaciones y precios
   - `items_cotizacion` — detalle por ítem/material
8. Construye tus reportes: OFs por semana, materiales más usados, ingresos por cliente

---

## 👥 Roles de usuario

| Rol | Acceso | URL |
|-----|--------|-----|
| Administrador | Todo | odfab-pro.vercel.app |
| Comercial | Cotizador + clientes | odfab-pro.vercel.app |
| Taller | Solo ver OFs | odfab-pro.vercel.app/ordenes |
| Gerencia | Power BI Desktop | Archivo .pbix en la PC |

---

## 💻 Desarrollo local

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env    # Edita con tu DATABASE_URL y ANTHROPIC_API_KEY
python seed_clientes.py    # Carga los 266 clientes (solo 1 vez)
uvicorn main:app --reload  # http://localhost:8000/docs

# Frontend (en otra terminal)
cd frontend
npm install
npm run dev                # http://localhost:5173
```

---

## 💰 Costos mensuales

| Servicio | Uso | Costo |
|----------|-----|-------|
| Render.com | Backend Python | **Gratis** (duerme tras 15 min) |
| Supabase | PostgreSQL 500MB | **Gratis** |
| Vercel | Frontend React | **Gratis** siempre |
| Anthropic API | Análisis PDF/imagen | ~$2–5 USD (según uso) |
| Power BI Desktop | Reportes en PC | **Gratis** |
| **Total** | | **$0–5 USD/mes** |

> Para producción sin "sueño": Render Starter = $7/mes

---

## 🔧 Variables de entorno (.env)

```env
ANTHROPIC_API_KEY=sk-ant-xxxxx    # anthropic.com → API Keys
DATABASE_URL=postgresql://...     # Supabase → Settings → Database → URI
```
