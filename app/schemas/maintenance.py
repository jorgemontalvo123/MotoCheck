import datetime
from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional


class MaintenanceBase(BaseModel):
    service_type: str
    date: datetime.date
    km: int
    description: Optional[str] = None

    @field_validator("service_type")
    @classmethod
    def validate_service_type(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("El tipo de servicio no puede estar vacío")
        return v.strip()

    @field_validator("date")
    @classmethod
    def validate_date_not_future(cls, v: datetime.date) -> datetime.date:
        today = datetime.date.today()
        if v > today:
            raise ValueError(f"La fecha del mantenimiento no puede ser posterior a la fecha actual. Hoy es {today}")
        return v

    @field_validator("km")
    @classmethod
    def validate_km_positive(cls, v: int) -> int:
        if v < 0:
            raise ValueError("El kilometraje no puede ser negativo")
        return v


class MaintenanceCreate(MaintenanceBase):
    motorcycle_id: int


class MaintenanceUpdate(BaseModel):
    service_type: str | None = None
    date: datetime.date | None = None
    km: int | None = None
    description: Optional[str] = None

    @field_validator("service_type")
    @classmethod
    def validate_service_type(cls, v: str | None) -> str | None:
        if v is not None and (not v or not v.strip()):
            raise ValueError("El tipo de servicio no puede estar vacío")
        return v.strip() if v else v

    @field_validator("date")
    @classmethod
    def validate_date_not_future(cls, v: datetime.date | None) -> datetime.date | None:
        if v is not None:
            today = datetime.date.today()
            if v > today:
                raise ValueError(f"La fecha del mantenimiento no puede ser posterior a la fecha actual. Hoy es {today}")
        return v

    @field_validator("km")
    @classmethod
    def validate_km_positive(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("El kilometraje no puede ser negativo")
        return v


class MaintenanceResponse(MaintenanceBase):
    id: int
    motorcycle_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)