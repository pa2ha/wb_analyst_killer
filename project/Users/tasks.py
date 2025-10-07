from celery_app.celery_app import celery_app
from sqlalchemy.future import select
from .models import RealizationReport, WildberriesOrder
import httpx
import asyncio
from sqlalchemy.dialects.postgresql import insert as pg_insert
from fastapi import HTTPException
from database import session_factory
import time
import requests
from datetime import datetime, timedelta
from Users.models import Users, WildberriesSales
from sqlalchemy import select, func
from Users.encryption import encryption_service
import logging
import traceback


logger_report = logging.getLogger('reports')
logger_order = logging.getLogger('orders')
logger_sales = logging.getLogger('sales')


@celery_app.task(name='pereodic_import_reports_task')
def pereodic_import_reports_task():
    with session_factory() as session:
        result = session.execute(
            select(Users)
            .order_by(Users.id)
            .offset(1))
        users = result.scalars().all()
        today = datetime.now().date()
        two_weeks_ago = today - timedelta(days=15)
        today_str = today.strftime("%Y-%m-%d")
        two_weeks_ago_str = two_weeks_ago.strftime("%Y-%m-%d")

        for user in users:
            result = session.execute(select(func.max(RealizationReport.rrd_id)).where(RealizationReport.user_id == user.id))
            last_rrd_id = result.scalar() or 0

            stored_apikey = encryption_service.decrypt_apikey(user.apikey)
            request_data = {
                "apikey": stored_apikey,
                "date_from": two_weeks_ago_str,
                "date_to": today_str,
                "username": user.username}

            logger_report.info('Запускаем с переодической таски')
            import_reports_task.delay(request_data, user.id, last_rrd_id)
            time.sleep(250)


@celery_app.task(name='pereodic_import_orders_task')
def pereodic_import_orders_task():
    with session_factory() as session:
        result = session.execute(
            select(Users)
            .order_by(Users.id)
            .offset(1))
        users = result.scalars().all()

        for user in users:
            result = session.execute(
                select(func.max(WildberriesOrder.lastChangeDate))
                .where(WildberriesOrder.user_id == user.id))
            
            latest_date = result.scalar()

            if latest_date is None:
                latest_date = datetime(2019, 6, 20)

            sync_date = latest_date - timedelta(days=1)

            stored_apikey = encryption_service.decrypt_apikey(user.apikey)
            request_data = {
                "apikey": stored_apikey,
                "date_from": sync_date,
                "username": user.username}

            logger_order.info('Запускаем с переодической таски')
            import_orders_task.delay(request_data, user.id)
            time.sleep(250)


@celery_app.task(name='pereodic_import_sales_task')
def pereodic_import_sales_task():
    with session_factory() as session:
        result = session.execute(
            select(Users)
            .order_by(Users.id)
            .offset(1))
        users = result.scalars().all()

        for user in users:
            result = session.execute(
                select(func.max(WildberriesSales.lastChangeDate))
                .where(WildberriesSales.user_id == user.id))

            latest_date = result.scalar()

            if latest_date is None:
                latest_date = datetime(2019, 6, 20)

            sync_date = latest_date - timedelta(days=1)

            stored_apikey = encryption_service.decrypt_apikey(user.apikey)
            request_data = {
                "apikey": stored_apikey,
                "date_from": sync_date,
                "username": user.username}

            logger_sales.info('Запускаем с переодической таски')
            import_sales_task.delay(request_data, user.id)
            time.sleep(250)


@celery_app.task(name='import_reports')
def import_reports_task(request, user_id, last_rrd_id):
    base_url = "https://statistics-api.wildberries.ru/api/v5/supplier/reportDetailByPeriod"
    all_reports = []

    try:
        headers = {
            'Authorization': request.get('apikey'),
            'Content-Type': 'application/json'
        }

        with session_factory() as session:
            with requests.Session() as client:
                i = 0
                j = 1
                while True:
                    url = f"{base_url}?dateFrom={request.get('date_from')}&dateTo={request.get('date_to')}&limit=99999&rrdid={last_rrd_id}"

                    logger_report.info(f"начинаем делать запрос к апихе для юзера {request.get('username')}, всего {j} запросов")
                    response = client.get(url, headers=headers, timeout=30.0)
                    j += 1
                    response.raise_for_status()

                    data = response.json()
                    logger_report.info('получили ответ от апихи')

                    if not data:
                        break

                    for report_data in data:
                        processed_data = process_report_data(report_data, user_id)
                        if processed_data and processed_data['supplier_oper_name'] != 'Возмещение издержек по перевозке/по складским операциям с товаром':
                            all_reports.append(processed_data)

                        if len(all_reports) >= 300:
                            stmt = pg_insert(RealizationReport).values(all_reports)
                            stmt = stmt.on_conflict_do_nothing(index_elements=['rrd_id'])
                            session.execute(stmt)
                            session.commit()
                            all_reports.clear()
                            logger_report.info(f'всего вставили {i} строчек')
                            i += 300

                    if data:
                        last_rrd_id = data[-1].get('rrd_id', last_rrd_id)

                    if len(data) < 100000:
                        break

                    time.sleep(100)

                if all_reports:
                    stmt = pg_insert(RealizationReport).values(all_reports)
                    i += int(len(all_reports))
                    logger_report.info(f'всего вставили {i} строчек')
                    stmt = stmt.on_conflict_do_nothing(index_elements=['rrd_id'])
                    session.execute(stmt)
                    session.commit()

                logger_report.info("Импорт завершен, всего вставили " + str(i) + ' строчек')
                logger_report.info('=====' * 20)
                return {"success": True, "message": "Импорт завершен, всего вставили " + str(i) + ' строчек'}

    except Exception as e:
        session.rollback()
        tb_str = traceback.format_exc()
        logger_report.error(f"Ошибка: {str(e)}\n{tb_str}")
        raise HTTPException(status_code=500, detail=f"Ошибка: {str(e)}")


@celery_app.task(name='import_orders')
def import_orders_task(request, user_id):
    base_url = "https://statistics-api.wildberries.ru/api/v1/supplier/orders"
    all_orders = []

    try:
        headers = {
            'Authorization': request.get('apikey'),
            'Content-Type': 'application/json'
        }

        with session_factory() as session:
            with requests.Session() as client:
                i = 0
                j = 1
                date = request.get('date_from')
                while True:
                    url = f"{base_url}?dateFrom={date}&flag=0"

                    logger_order.info(f"начинаем делать запрос к апихе для юзера {request.get('username')}, всего {j} запросов")
                    response = client.get(url, headers=headers, timeout=30.0)
                    j += 1
                    response.raise_for_status()

                    data = response.json()
                    logger_order.info('получили ответ от апихи')

                    if not data:
                        break

                    for report_data in data:
                        processed_data = process_wb_order_data(report_data, user_id)
                        all_orders.append(processed_data)

                        if len(all_orders) >= 300:
                            stmt = pg_insert(WildberriesOrder).values(all_orders)
                            stmt = stmt.on_conflict_do_nothing(index_elements=['srid'])
                            session.execute(stmt)
                            session.commit()
                            all_orders.clear()
                            logger_order.info(f'всего вставили {i} строчек')
                            i += 300

                    if data:
                        date = data[-1].get('lastChangeDate', '2019-06-20')

                    if len(data) < 80000:
                        break

                    time.sleep(100)

                if all_orders:
                    stmt = pg_insert(WildberriesOrder).values(all_orders)
                    i += int(len(all_orders))
                    logger_order.info(f'всего вставили {i} строчек')
                    stmt = stmt.on_conflict_do_nothing(index_elements=['srid'])
                    session.execute(stmt)
                    session.commit()

                logger_order.info("Импорт завершен, всего вставили " + str(i) + ' строчек')
                logger_order.info('=====' * 20)
                return {"success": True, "message": "Импорт завершен, всего вставили " + str(i) + ' строчек'}

    except Exception as e:
        session.rollback()
        tb_str = traceback.format_exc()
        logger_order.error(f"Ошибка: {str(e)}\n{tb_str}")
        raise HTTPException(status_code=500, detail=f"Ошибка: {str(e)}")


@celery_app.task(name='import_sales')
def import_sales_task(request, user_id):
    base_url = "https://statistics-api.wildberries.ru/api/v1/supplier/sales"
    all_sales = []

    try:
        headers = {
            'Authorization': request.get('apikey'),
            'Content-Type': 'application/json'
        }

        with session_factory() as session:
            with requests.Session() as client:
                i = 0
                j = 1
                date = request.get('date_from')
                while True:
                    url = f"{base_url}?dateFrom={date}&flag=0"

                    logger_sales.info(f"начинаем делать запрос к апихе для юзера {request.get('username')}, всего {j} запросов")
                    response = client.get(url, headers=headers, timeout=30.0)
                    j += 1
                    response.raise_for_status()

                    data = response.json()
                    logger_sales.info('получили ответ от апихи')

                    if not data:
                        break

                    for report_data in data:
                        processed_data = process_sales_data(report_data, user_id)
                        all_sales.append(processed_data)

                        if len(all_sales) >= 300:
                            stmt = pg_insert(WildberriesSales).values(all_sales)
                            stmt = stmt.on_conflict_do_nothing(index_elements=['srid'])
                            session.execute(stmt)
                            session.commit()
                            all_sales.clear()
                            logger_sales.info(f'всего вставили {i} строчек')
                            i += 300

                    if data:
                        date = data[-1].get('lastChangeDate', '2019-06-20')

                    if len(data) < 80000:
                        break

                    time.sleep(100)

                if all_sales:
                    stmt = pg_insert(WildberriesSales).values(all_sales)
                    i += int(len(all_sales))
                    logger_sales.info(f'всего вставили {i} строчек')
                    stmt = stmt.on_conflict_do_nothing(index_elements=['srid'])
                    session.execute(stmt)
                    session.commit()

                logger_sales.info("Импорт завершен, всего вставили " + str(i) + ' строчек')
                logger_sales.info('=====' * 20)
                return {"success": True, "message": "Импорт завершен, всего вставили " + str(i) + ' строчек'}

    except Exception as e:
        session.rollback()
        tb_str = traceback.format_exc()
        logger_sales.error(f"Ошибка: {str(e)}\n{tb_str}")
        raise HTTPException(status_code=500, detail=f"Ошибка: {str(e)}")


def process_sales_data(report_data: dict, user_id: int) -> dict:
    """Обработка данных продаж"""
    def get_value(key, default=None):
        return report_data.get(key, default)

    processed = {
        'srid': get_value('srid'),
        'user_id': user_id,
        'date': parse_datetime(get_value('date')),
        'lastChangeDate': parse_datetime(get_value('lastChangeDate')),
        'warehouseName': get_value('warehouseName'),
        'warehouseType': get_value('warehouseType'),
        'countryName': get_value('countryName'),
        'oblastOkrugName': get_value('oblastOkrugName'),
        'regionName': get_value('regionName'),
        'supplierArticle': get_value('supplierArticle'),
        'nmId': get_value('nmId'),
        'barcode': get_value('barcode'),
        'category': get_value('category'),
        'subject': get_value('subject'),
        'brand': get_value('brand'),
        'techSize': get_value('techSize'),
        'incomeID': get_value('incomeID'),
        'isSupply': get_value('isSupply'),
        'isRealization': get_value('isRealization'),
        'totalPrice': get_value('totalPrice'),
        'discountPercent': get_value('discountPercent'),
        'spp': get_value('spp'),
        'paymentSaleAmount': get_value('paymentSaleAmount'),
        'forPay': get_value('forPay'),
        'finishedPrice': get_value('finishedPrice'),
        'priceWithDisc': get_value('priceWithDisc'),
        'saleID': get_value('saleID'),
        'sticker': get_value('sticker'),
        'gNumber': get_value('gNumber')
    }

    processed_keys = set(processed.keys()) - {'user_id'}
    raw_data = {k: v for k, v in report_data.items() if k not in processed_keys}

    processed['raw_data'] = raw_data
    return processed


def process_report_data(report_data: dict, user_id: int) -> dict:
    """Обработка данных отчета"""
    def get_value(key, default=None):
        return report_data.get(key, default)

    processed = {
        'user_id': user_id,
        'realizationreport_id': get_value('realizationreport_id'),
        'date_from': parse_date(get_value('date_from')),
        'date_to': parse_date(get_value('date_to')),
        'create_dt': parse_date(get_value('create_dt')),
        'currency_name': get_value('currency_name'),
        'suppliercontract_code': get_value('suppliercontract_code'),
        'rrd_id': get_value('rrd_id'),
        'gi_id': get_value('gi_id'),
        'dlv_prc': get_value('dlv_prc'),
        'fix_tariff_date_from': parse_date(get_value('fix_tariff_date_from')),
        'fix_tariff_date_to': parse_date(get_value('fix_tariff_date_to')),
        'subject_name': get_value('subject_name'),
        'nm_id': get_value('nm_id'),
        'brand_name': get_value('brand_name'),
        'sa_name': get_value('sa_name'),
        'ts_name': get_value('ts_name'),
        'barcode': get_value('barcode'),
        'doc_type_name': get_value('doc_type_name'),
        'quantity': get_value('quantity'),
        'retail_price': get_value('retail_price'),
        'retail_amount': get_value('retail_amount'),
        'sale_percent': get_value('sale_percent'),
        'commission_percent': get_value('commission_percent'),
        'office_name': get_value('office_name'),
        'supplier_oper_name': get_value('supplier_oper_name'),
        'order_dt': parse_datetime(get_value('order_dt')),
        'sale_dt': parse_datetime(get_value('sale_dt')),
        'rr_dt': parse_date(get_value('rr_dt')),
        'shk_id': get_value('shk_id'),
        'retail_price_withdisc_rub': get_value('retail_price_withdisc_rub'),
        'delivery_amount': get_value('delivery_amount'),
        'return_amount': get_value('return_amount'),
        'delivery_rub': get_value('delivery_rub'),
        'gi_box_type_name': get_value('gi_box_type_name'),
        'product_discount_for_report': get_value('product_discount_for_report'),
        'supplier_promo': get_value('supplier_promo'),
        'rid': get_value('rid'),
        'ppvz_spp_prc': get_value('ppvz_spp_prc'),
        'ppvz_kvw_prc_base': get_value('ppvz_kvw_prc_base'),
        'ppvz_kvw_prc': get_value('ppvz_kvw_prc'),
        'sup_rating_prc_up': get_value('sup_rating_prc_up'),
        'is_kgvp_v2': get_value('is_kgvp_v2'),
        'ppvz_sales_commission': get_value('ppvz_sales_commission'),
        'ppvz_for_pay': get_value('ppvz_for_pay'),
        'ppvz_reward': get_value('ppvz_reward'),
        'acquiring_fee': get_value('acquiring_fee'),
        'acquiring_percent': get_value('acquiring_percent'),
        'payment_processing': get_value('payment_processing'),
        'acquiring_bank': get_value('acquiring_bank'),
        'ppvz_vw': get_value('ppvz_vw'),
        'ppvz_vw_nds': get_value('ppvz_vw_nds'),
        'ppvz_office_name': get_value('ppvz_office_name'),
        'ppvz_office_id': get_value('ppvz_office_id'),
        'ppvz_supplier_id': get_value('ppvz_supplier_id'),
        'ppvz_supplier_name': get_value('ppvz_supplier_name'),
        'ppvz_inn': get_value('ppvz_inn'),
        'declaration_number': get_value('declaration_number'),
        'bonus_type_name': get_value('bonus_type_name'),
        'sticker_id': get_value('sticker_id'),
        'site_country': get_value('site_country'),
        'srv_dbs': get_value('srv_dbs'),
        'penalty': get_value('penalty'),
        'additional_payment': get_value('additional_payment'),
        'rebill_logistic_cost': get_value('rebill_logistic_cost'),
        'rebill_logistic_org': get_value('rebill_logistic_org'),
        'storage_fee': get_value('storage_fee'),
        'deduction': get_value('deduction'),
        'acceptance': get_value('acceptance'),
        'assembly_id': get_value('assembly_id'),
        'kiz': get_value('kiz'),
        'srid': get_value('srid'),
        'report_type': get_value('report_type'),
        'is_legal_entity': get_value('is_legal_entity'),
        'trbx_id': get_value('trbx_id'),
        'installment_cofinancing_amount': get_value('installment_cofinancing_amount'),
        'wibes_wb_discount_percent': get_value('wibes_wb_discount_percent')
    }

    processed_keys = set(processed.keys()) - {'user_id'}
    raw_data = {k: v for k, v in report_data.items() if k not in processed_keys}

    processed['raw_data'] = raw_data
    return processed


def process_wb_order_data(order_data: dict, user_id: int) -> dict:
    """Обработка данных заказа Wildberries"""
    def get_value(key, default=None):
        return order_data.get(key, default)

    processed = {
        'srid': get_value('srid'),
        'user_id': user_id,
        'date': parse_datetime(get_value('date')),
        'lastChangeDate': parse_datetime(get_value('lastChangeDate')),
        'cancelDate': parse_datetime(get_value('cancelDate')),
        'warehouseName': get_value('warehouseName'),
        'warehouseType': get_value('warehouseType'),
        'countryName': get_value('countryName'),
        'oblastOkrugName': get_value('oblastOkrugName'),
        'regionName': get_value('regionName'),
        'supplierArticle': get_value('supplierArticle'),
        'nmId': get_value('nmId'),
        'barcode': get_value('barcode'),
        'category': get_value('category'),
        'subject': get_value('subject'),
        'brand': get_value('brand'),
        'techSize': get_value('techSize'),
        'totalPrice': get_value('totalPrice'),
        'discountPercent': get_value('discountPercent'),
        'spp': get_value('spp'),
        'finishedPrice': get_value('finishedPrice'),
        'priceWithDisc': get_value('priceWithDisc'),
        'isSupply': get_value('isSupply'),
        'isRealization': get_value('isRealization'),
        'isCancel': get_value('isCancel'),
        'incomeID': get_value('incomeID'),
        'sticker': get_value('sticker'),
        'gNumber': get_value('gNumber')
    }

    processed_keys = set(processed.keys()) - {'user_id'}
    raw_data = {k: v for k, v in order_data.items() if k not in processed_keys}

    processed['raw_data'] = raw_data
    return processed


def parse_date(date_str):
    """Парсит строку в date, возвращает None если не удалось"""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date()
    except:
        return None


def parse_datetime(datetime_str):
    """Парсит строку в datetime (без часового пояса), возвращает None если не удалось"""
    if not datetime_str:
        return None
    try:

        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))

        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        return dt
    except:
        return None
