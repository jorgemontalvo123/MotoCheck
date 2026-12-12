from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from jinja2 import Undefined
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.schemas.motorcycle import MotorcycleCreate, MotorcycleUpdate
from app.schemas.maintenance import MaintenanceCreate, MaintenanceUpdate
from app.services.motorcycle_service import MotorcycleService
from app.services.maintenance_service import MaintenanceService
from app.core.exceptions import MotoCheckError

router = APIRouter(prefix="", tags=["web"])
templates = Jinja2Templates(directory="app/templates")

def format_number(value) -> str:
    if value is None or isinstance(value, Undefined):
        return ""
    return f"{value:,}"

templates.env.filters["format_number"] = format_number


def get_flash_messages(request: Request):
    messages = request.session.get("flash_messages", [])
    if messages:
        request.session["flash_messages"] = []
    return messages


def set_flash_message(request: Request, message: str, category: str = "success"):
    if "flash_messages" not in request.session:
        request.session["flash_messages"] = []
    request.session["flash_messages"].append((category, message))


@router.get("/", response_class=HTMLResponse, name="index")
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "flash_messages": get_flash_messages(request), "now": datetime.now}
    )


@router.get("/motos", response_class=HTMLResponse, name="motorcycles_list")
async def motorcycles_list(request: Request, db: Annotated[AsyncSession, Depends(get_db_session)]):
    service = MotorcycleService(db)
    motorcycles = await service.get_all()
    return templates.TemplateResponse(
        "motorcycles/list.html",
        {"request": request, "motorcycles": motorcycles, "flash_messages": get_flash_messages(request)}
    )


@router.get("/motos/nueva", response_class=HTMLResponse, name="motorcycle_create")
async def motorcycle_create_form(request: Request):
    return templates.TemplateResponse(
        "motorcycles/form.html",
        {"request": request, "motorcycle": None, "flash_messages": get_flash_messages(request), "now": datetime.now}
    )


@router.post("/motos/nueva", name="motorcycle_create_post")
async def motorcycle_create_post(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    brand: Annotated[str, Form()],
    model: Annotated[str, Form()],
    year: Annotated[int, Form()],
    license_plate: Annotated[str, Form()],
    initial_km: Annotated[int, Form()],
):
    service = MotorcycleService(db)
    data = MotorcycleCreate(
        brand=brand,
        model=model,
        year=year,
        license_plate=license_plate.upper(),
        initial_km=initial_km,
    )
    try:
        await service.create(data)
        set_flash_message(request, "Motocicleta registrada exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
        return templates.TemplateResponse(
            "motorcycles/form.html",
            {"request": request, "motorcycle": None, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )
    return RedirectResponse(url=router.url_path_for("motorcycles_list"), status_code=status.HTTP_303_SEE_OTHER)


@router.get("/motos/{motorcycle_id}", response_class=HTMLResponse, name="motorcycle_detail")
async def motorcycle_detail(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    motorcycle_service = MotorcycleService(db)
    maintenance_service = MaintenanceService(db)
    motorcycle = await motorcycle_service.get_by_id(motorcycle_id)
    if not motorcycle:
        raise HTTPException(status_code=404, detail="Motocicleta no encontrada")
    maintenances = await maintenance_service.get_by_motorcycle(motorcycle_id)
    return templates.TemplateResponse(
        "motorcycles/detail.html",
        {
            "request": request,
            "motorcycle": motorcycle,
            "maintenances": maintenances,
            "flash_messages": get_flash_messages(request),
        }
    )


@router.get("/motos/{motorcycle_id}/editar", response_class=HTMLResponse, name="motorcycle_edit")
async def motorcycle_edit_form(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    service = MotorcycleService(db)
    motorcycle = await service.get_by_id(motorcycle_id)
    if not motorcycle:
        raise HTTPException(status_code=404, detail="Motocicleta no encontrada")
    return templates.TemplateResponse(
        "motorcycles/form.html",
        {"request": request, "motorcycle": motorcycle, "flash_messages": get_flash_messages(request), "now": datetime.now}
    )


@router.post("/motos/{motorcycle_id}/editar", name="motorcycle_edit_post")
async def motorcycle_edit_post(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    brand: Annotated[str, Form()],
    model: Annotated[str, Form()],
    year: Annotated[int, Form()],
    license_plate: Annotated[str, Form()],
    initial_km: Annotated[int, Form()],
):
    service = MotorcycleService(db)
    data = MotorcycleUpdate(
        brand=brand,
        model=model,
        year=year,
        license_plate=license_plate.upper(),
        initial_km=initial_km,
    )
    try:
        await service.update(motorcycle_id, data)
        set_flash_message(request, "Motocicleta actualizada exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
        motorcycle = await service.get_by_id(motorcycle_id)
        return templates.TemplateResponse(
            "motorcycles/form.html",
            {"request": request, "motorcycle": motorcycle, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )
    return RedirectResponse(url=router.url_path_for("motorcycle_detail", motorcycle_id=motorcycle_id), status_code=status.HTTP_303_SEE_OTHER)


@router.post("/motos/{motorcycle_id}/eliminar", name="motorcycle_delete")
async def motorcycle_delete(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    service = MotorcycleService(db)
    try:
        await service.delete(motorcycle_id)
        set_flash_message(request, "Motocicleta eliminada exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
    return RedirectResponse(url=router.url_path_for("motorcycles_list"), status_code=status.HTTP_303_SEE_OTHER)


@router.get("/motos/{motorcycle_id}/mantenimientos/nuevo", response_class=HTMLResponse, name="maintenance_create")
async def maintenance_create_form(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    service = MotorcycleService(db)
    motorcycle = await service.get_by_id(motorcycle_id)
    if not motorcycle:
        raise HTTPException(status_code=404, detail="Motocicleta no encontrada")
    return templates.TemplateResponse(
        "maintenances/form.html",
        {"request": request, "motorcycle": motorcycle, "maintenance": None, "flash_messages": get_flash_messages(request), "now": datetime.now}
    )


@router.post("/motos/{motorcycle_id}/mantenimientos/nuevo", name="maintenance_create_post")
async def maintenance_create_post(
    request: Request,
    motorcycle_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    service_type: Annotated[str, Form()],
    date: Annotated[str, Form()],
    km: Annotated[int, Form()],
    description: Annotated[str, Form()] = "",
):
    motorcycle_service = MotorcycleService(db)
    maintenance_service = MaintenanceService(db)
    motorcycle = await motorcycle_service.get_by_id(motorcycle_id)
    if not motorcycle:
        raise HTTPException(status_code=404, detail="Motocicleta no encontrada")

    try:
        maintenance_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        set_flash_message(request, "Formato de fecha inválido", "error")
        return templates.TemplateResponse(
            "maintenances/form.html",
            {"request": request, "motorcycle": motorcycle, "maintenance": None, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )

    data = MaintenanceCreate(
        motorcycle_id=motorcycle_id,
        service_type=service_type,
        date=maintenance_date,
        km=km,
        description=description or None,
    )
    try:
        await maintenance_service.create(data)
        set_flash_message(request, "Mantenimiento registrado exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
        return templates.TemplateResponse(
            "maintenances/form.html",
            {"request": request, "motorcycle": motorcycle, "maintenance": None, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )
    return RedirectResponse(url=router.url_path_for("motorcycle_detail", motorcycle_id=motorcycle_id), status_code=status.HTTP_303_SEE_OTHER)


@router.get("/mantenimientos/{maintenance_id}/editar", response_class=HTMLResponse, name="maintenance_edit")
async def maintenance_edit_form(
    request: Request,
    maintenance_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    maintenance_service = MaintenanceService(db)
    maintenance = await maintenance_service.get_by_id(maintenance_id)
    if not maintenance:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    motorcycle_service = MotorcycleService(db)
    motorcycle = await motorcycle_service.get_by_id(maintenance.motorcycle_id)
    return templates.TemplateResponse(
        "maintenances/form.html",
        {"request": request, "motorcycle": motorcycle, "maintenance": maintenance, "flash_messages": get_flash_messages(request), "now": datetime.now}
    )


@router.post("/mantenimientos/{maintenance_id}/editar", name="maintenance_edit_post")
async def maintenance_edit_post(
    request: Request,
    maintenance_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
    service_type: Annotated[str, Form()],
    date: Annotated[str, Form()],
    km: Annotated[int, Form()],
    description: Annotated[str, Form()] = "",
):
    maintenance_service = MaintenanceService(db)
    maintenance = await maintenance_service.get_by_id(maintenance_id)
    if not maintenance:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")

    motorcycle_service = MotorcycleService(db)
    motorcycle = await motorcycle_service.get_by_id(maintenance.motorcycle_id)

    try:
        maintenance_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        set_flash_message(request, "Formato de fecha inválido", "error")
        return templates.TemplateResponse(
            "maintenances/form.html",
            {"request": request, "motorcycle": motorcycle, "maintenance": maintenance, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )

    data = MaintenanceUpdate(
        service_type=service_type,
        date=maintenance_date,
        km=km,
        description=description or None,
    )
    try:
        await maintenance_service.update(maintenance_id, data)
        set_flash_message(request, "Mantenimiento actualizado exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
        return templates.TemplateResponse(
            "maintenances/form.html",
            {"request": request, "motorcycle": motorcycle, "maintenance": maintenance, "flash_messages": get_flash_messages(request), "now": datetime.now},
            status_code=400,
        )
    return RedirectResponse(url=router.url_path_for("motorcycle_detail", motorcycle_id=maintenance.motorcycle_id), status_code=status.HTTP_303_SEE_OTHER)


@router.post("/mantenimientos/{maintenance_id}/eliminar", name="maintenance_delete")
async def maintenance_delete(
    request: Request,
    maintenance_id: int,
    db: Annotated[AsyncSession, Depends(get_db_session)],
):
    maintenance_service = MaintenanceService(db)
    maintenance = await maintenance_service.get_by_id(maintenance_id)
    if not maintenance:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    motorcycle_id = maintenance.motorcycle_id
    try:
        await maintenance_service.delete(maintenance_id)
        set_flash_message(request, "Mantenimiento eliminado exitosamente", "success")
    except MotoCheckError as e:
        set_flash_message(request, e.message, "error")
    return RedirectResponse(url=router.url_path_for("motorcycle_detail", motorcycle_id=motorcycle_id), status_code=status.HTTP_303_SEE_OTHER)