import datetime
from pydantic import BaseModel, ConfigDict, field_validator


class MotorcycleBase(BaseModel):
    brand: str
    model: str
    year: int
    license_plate: str
    initial_km: int = 0

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: int) -> int:
        current_year = datetime.date.today().year
        if v < 1900 or v > current_year + 1:
            raise ValueError(f"El año debe estar entre 1900 y {current_year + 1}")
        return v

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("La placa no puede estar vacía")
        return v.strip().upper()

    @field_validator("initial_km")
    @classmethod
    def validate_initial_km(cls, v: int) -> int:
        if v < 0:
            raise ValueError("El kilometraje inicial no puede ser negativo")
        return v


class MotorcycleCreate(MotorcycleBase):
    pass


class MotorcycleUpdate(BaseModel):
    brand: str | None = None
    model: str | None = None
    year: int | None = None
    license_plate: str | None = None
    initial_km: int | None = None

    @field_validator("year")
    @classmethod
    def validate_year(cls, v: int | None) -> int | None:
        if v is not None:
            current_year = datetime.date.today().year
            if v < 1900 or v > current_year + 1:
                raise ValueError(f"El año debe estar entre 1900 y {current_year + 1}")
        return v

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, v: str | None) -> str | None:
        if v is not None:
            if not v.strip():
                raise ValueError("La placa no puede estar vacía")
            return v.strip().upper()
        return v

    @field_validator("initial_km")
    @classmethod
    def validate_initial_km(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("El kilometraje inicial no puede ser negativo")
        return v


class MotorcycleResponse(MotorcycleBase):
    id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)