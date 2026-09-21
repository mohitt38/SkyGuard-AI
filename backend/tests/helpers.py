from datetime import datetime

from app.schemas.observation import ObservationCreate


def make_obs(ts: datetime, t=25.9, p=1011.6, h=70.8, station="AWS_001") -> ObservationCreate:
    return ObservationCreate(
        station_id=station,
        timestamp=ts,
        temperature_c=t,
        pressure_hpa=p,
        humidity_pct=h,
    )
