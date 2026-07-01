from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os

from app.api.v1 import auth, medicines, reminders, stats, notifications, cabinets, catalog

app = FastAPI(
    title="ApTechka API",
    description="API для управления домашней аптечкой",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/manifest.json")
async def manifest():
    manifest_path = os.path.join(os.path.dirname(__file__), "../web/manifest.json")
    if os.path.exists(manifest_path):
        return FileResponse(manifest_path, media_type="application/json")
    return {"error": "manifest.json not found"}

@app.get("/sw.js")
async def sw():
    sw_path = os.path.join(os.path.dirname(__file__), "../web/sw.js")
    if os.path.exists(sw_path):
        return FileResponse(sw_path, media_type="application/javascript")
    return {"error": "sw.js not found"}

@app.get("/icon-192.png")
async def icon192():
    icon_path = os.path.join(os.path.dirname(__file__), "../web/icon-192.png")
    if os.path.exists(icon_path):
        return FileResponse(icon_path, media_type="image/png")
    return {"error": "icon not found"}

@app.get("/icon-512.png")
async def icon512():
    icon_path = os.path.join(os.path.dirname(__file__), "../web/icon-512.png")
    if os.path.exists(icon_path):
        return FileResponse(icon_path, media_type="image/png")
    return {"error": "icon not found"}

# Подключаем роутеры API
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(medicines.router, prefix="/api/v1/medicines", tags=["medicines"])
app.include_router(reminders.router, prefix="/api/v1/reminders", tags=["reminders"])
app.include_router(stats.router, prefix="/api/v1/stats", tags=["statistics"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(cabinets.router, prefix="/api/v1/cabinets", tags=["cabinets"])
app.include_router(catalog.router, prefix="/api/v1/catalog", tags=["catalog"])

# Корневой путь — отдаём HTML
@app.get("/")
async def serve_index():
    # Путь к index.html относительно текущего файла
    html_path = os.path.join(os.path.dirname(__file__), "../web/index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path)
    return {"message": "Добро пожаловать в ApTechka API!", "docs": "/docs"}

# Проверка здоровья
@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)