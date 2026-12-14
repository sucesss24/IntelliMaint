
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.prediction import router as prediction_router
from app.routes.assets import router as assets_router
from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.alerts import router as alerts_router
from app.routes.work_order import router as work_orders_router
from app.routes.sensor_reading import router as sensor_reading_router
from app.routes.simulator import router as simulator_router
from app.routes.websocket import router as websocket_router


app = FastAPI(
    title="IntelliMaint API",
    description="AI-powered asset health prediction system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to IntelliMaint API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(assets_router)
app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(alerts_router)
app.include_router(work_orders_router)
app.include_router(sensor_reading_router)
app.include_router(prediction_router)
app.include_router(simulator_router)
app.include_router(websocket_router)
