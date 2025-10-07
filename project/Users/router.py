# users_router.py
from fastapi import APIRouter, Response, HTTPException, Depends, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .schemas import (UsersAdd, UsersGet, RealizationReportResponse, ReportRequest,
                      ImportReportsRequest, UserEdit, UsersToken,
                      WildberriesOrderResponse, WildberriesOrderRequest, ImportOrderRequest,
                      RealizationReportResponse, RealizationSalesResponse)
from .models import Users, RealizationReport, WildberriesOrder, WildberriesSales
from sqlalchemy import select, func
from database import async_session_factory
import bcrypt
from JWT.router import check_access_token
from fastapi_pagination import Page, add_pagination
from fastapi_pagination.ext.sqlalchemy import paginate as sqlalchemy_paginate
from sqlalchemy.orm import joinedload, selectinload
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
import requests
import time
from datetime import date, datetime
from sqlalchemy.dialects.postgresql import insert as pg_insert
import httpx
import jwt
from config import settings
import asyncio
from Users.tasks import import_reports_task, import_orders_task, import_sales_task
from Users.encryption import encryption_service


http_bearer = HTTPBearer()
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM


async def get_current_user(creds: HTTPAuthorizationCredentials = Depends(http_bearer)):
    token = creds.credentials
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload


async def check_token(creds: HTTPAuthorizationCredentials = Depends(http_bearer)):
    token = creds.credentials
    if not await check_access_token(token):
        raise HTTPException(status_code=403, detail="Invalid or expired token")


router = APIRouter()

router_report = APIRouter()

router_orders = APIRouter()

router_sales = APIRouter()

edit_router = APIRouter(dependencies=[Depends(check_token)])


async def get_session_local():
    async with async_session_factory() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session_local)]


async def get_user(username: str):
    async with async_session_factory() as session:
        stmt = select(Users).where(Users.username == username)
        result = await session.execute(stmt)
        return result.scalars().first()


async def get_user_by_username(usename: str):
    async with async_session_factory() as session:
        stmt = select(Users).where(Users.username == usename)
        result = await session.execute(stmt)
        return result.scalars().first()


async def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password.decode('utf-8')


@router.post("/register", summary='Регистрация пользователя')
async def register_user(user: UsersAdd):

    async with async_session_factory() as session:
        result = await session.execute(select(Users).filter(Users.username == user.username))
        db_user = result.scalar_one_or_none()

    if db_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким именем уже существует")

    hashed_password = await hash_password(user.password)

    hash_apikey = encryption_service.encrypt_apikey(user.apikey)

    new_user = Users(username=user.username, hashed_password=hashed_password, apikey=hash_apikey)

    async with async_session_factory() as session:
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)

    pydant_return = UsersGet.model_validate(new_user, from_attributes=True)

    return pydant_return


@edit_router.post("", summary='Изменение юзера')
async def edit_user(user: UserEdit, current_user: dict = Depends(get_current_user)):

    if current_user['username'] != 'cramer228':
        raise HTTPException(status_code=401, detail="Вы не админ")

    async with async_session_factory() as session:
        result = await session.execute(select(Users).filter(Users.username == user.new_username))
        db_user = result.scalar_one_or_none()

        if db_user:
            raise HTTPException(status_code=400, detail="Пользователь с таким именем уже существует")

        result = await session.execute(select(Users).filter(Users.username == user.username))
        db_user = result.scalar_one_or_none()

        if not db_user:
            raise HTTPException(status_code=401, detail="NOT USER")
        
        if user.new_username:
            db_user.username = user.new_username
        db_user.is_active = user.is_active
        await session.commit()

    return {"success": True, "message": "Успешно поменяли данные"}


# @router.get('/check_all/', summary='посмотреть всё')
# async def check_all(creds: HTTPAuthorizationCredentials = Depends(http_bearer)):
#     await check_access_token(creds.credentials)
#     async with async_session_factory() as session:
#         query = select(Users)
#         result = await session.execute(query)
#         users = result.scalars().all()
#         pydant_return = [UsersGet.model_validate(row, from_attributes=True) for row in users]

#     return pydant_return



@router_report.post("/reports/", summary="Получение отчётов", response_model=Page[RealizationReportResponse])
async def get_reports(
    request: ReportRequest,
    db: SessionDep,
    page: int = Query(1, ge=1, description="Номер страницы"),
    size: int = Query(100, ge=1, le=500, description="Размер страницы")
):

    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")
    # if not bcrypt.checkpw(request.apikey.encode('utf-8'), user.apikey.encode('utf-8')):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Неверный токен")

    query = select(RealizationReport).where(RealizationReport.user_id == user.id).options(joinedload(RealizationReport.user))

    if request.date_from:
        query = query.where(RealizationReport.date_from >= request.date_from)
    if request.date_to:
        query = query.where(RealizationReport.date_to <= request.date_to)

    query = query.order_by(RealizationReport.create_dt.desc())

    return await sqlalchemy_paginate(db, query)


@router_orders.post("/orders/", summary="Получение заказов", response_model=Page[WildberriesOrderResponse])
async def get_orders(
    request: WildberriesOrderRequest,
    db: SessionDep,
    page: int = Query(1, ge=1, description="Номер страницы"),
    size: int = Query(100, ge=1, le=500, description="Размер страницы")
):

    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")
    # if not bcrypt.checkpw(request.apikey.encode('utf-8'), user.apikey.encode('utf-8')):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Неверный токен")

    query = select(WildberriesOrder).where(WildberriesOrder.user_id == user.id).options(joinedload(WildberriesOrder.user))

    if request.date_from:
        query = query.where(WildberriesOrder.date >= request.date_from)
    if request.date_to:
        query = query.where(WildberriesOrder.date <= request.date_to)

    query = query.order_by(WildberriesOrder.date.desc())

    return await sqlalchemy_paginate(db, query)


@router_sales.post("/sales/", summary="Получение продаж", response_model=Page[RealizationSalesResponse])
async def get_sales(
    request: WildberriesOrderRequest,
    db: SessionDep,
    page: int = Query(1, ge=1, description="Номер страницы"),
    size: int = Query(100, ge=1, le=500, description="Размер страницы")
):

    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")
    # if not bcrypt.checkpw(request.apikey.encode('utf-8'), user.apikey.encode('utf-8')):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Неверный токен")

    query = select(WildberriesSales).where(WildberriesSales.user_id == user.id).options(joinedload(WildberriesSales.user))

    if request.date_from:
        query = query.where(WildberriesSales.date >= request.date_from)
    if request.date_to:
        query = query.where(WildberriesSales.date <= request.date_to)

    query = query.order_by(WildberriesSales.date.desc())

    return await sqlalchemy_paginate(db, query)


@router_orders.post("/import-orders/", summary="Импорт заказов")
async def import_orders(
    request: ImportOrderRequest,
    db: SessionDep,
):
    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")

    request_data = {
        "apikey": request.apikey,
        "date_from": request.date_from,
        "username": request.username,
    }

    import_orders_task.delay(request_data, user.id,)

    return {"success": True, "message": "Импорт запустился"}


@router_report.post("/import-reports/", summary="Импорт отчетов")
async def import_reports(
    request: ImportReportsRequest,
    db: SessionDep,
):
    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")

    result = await db.execute(select(func.max(RealizationReport.rrd_id)).where(RealizationReport.user_id == user.id))
    last_rrd_id = result.scalar() or 0

    request_data = {
        "apikey": request.apikey,
        "date_from": request.date_from,
        "date_to": request.date_to,
        "username": request.username,
    }

    import_reports_task.delay(request_data, user.id, last_rrd_id)

    return {"success": True, "message": "Импорт запустился"}


@router_sales.post("/import-sales/", summary="Импорт продаж")
async def import_sales(
    request: ImportOrderRequest,
    db: SessionDep,
):
    user = await get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="User dont active")

    stored_apikey = encryption_service.decrypt_apikey(user.apikey)
    is_valid = request.apikey == stored_apikey

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен")

    request_data = {
        "apikey": request.apikey,
        "date_from": request.date_from,
        "username": request.username,
    }

    import_sales_task.delay(request_data, user.id,)

    return {"success": True, "message": "Импорт запустился"}
