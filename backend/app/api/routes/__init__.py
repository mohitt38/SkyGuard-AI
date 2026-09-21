from fastapi import APIRouter

from app.api.routes import anomalies, evaluation, health, model, observations, replay, sensors, stream, weather

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(observations.router)
api_router.include_router(anomalies.router)
api_router.include_router(sensors.router)
api_router.include_router(replay.router)
api_router.include_router(stream.router)
api_router.include_router(evaluation.router)
api_router.include_router(model.router)
api_router.include_router(weather.router)
