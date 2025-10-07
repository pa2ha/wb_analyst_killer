from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional


class UsersToken(BaseModel):
    username: str
    password: str


class UsersAdd(BaseModel):
    username: str
    password: str
    apikey: str


class UsersGet(BaseModel):
    id: int
    username: str


class UserEdit(BaseModel):
    username: str
    new_username: Optional[str] = None
    is_active: bool


class RealizationReportBase(BaseModel):
    realizationreport_id: Optional[int] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    create_dt: Optional[date] = None
    currency_name: Optional[str] = None
    suppliercontract_code: Optional[str] = None
    rrd_id: Optional[int] = None
    gi_id: Optional[int] = None
    dlv_prc: Optional[float] = None
    fix_tariff_date_from: Optional[date] = None
    fix_tariff_date_to: Optional[date] = None
    subject_name: Optional[str] = None
    nm_id: Optional[int] = None
    brand_name: Optional[str] = None
    sa_name: Optional[str] = None
    ts_name: Optional[str] = None
    barcode: Optional[str] = None
    doc_type_name: Optional[str] = None
    quantity: Optional[int] = None
    retail_price: Optional[float] = None
    retail_amount: Optional[float] = None
    sale_percent: Optional[float] = None
    commission_percent: Optional[float] = None
    office_name: Optional[str] = None
    supplier_oper_name: Optional[str] = None
    order_dt: Optional[datetime] = None
    sale_dt: Optional[datetime] = None
    rr_dt: Optional[date] = None
    shk_id: Optional[int] = None
    retail_price_withdisc_rub: Optional[float] = None
    delivery_amount: Optional[float] = None
    return_amount: Optional[float] = None
    delivery_rub: Optional[float] = None
    gi_box_type_name: Optional[str] = None
    product_discount_for_report: Optional[float] = None
    supplier_promo: Optional[float] = None
    rid: Optional[int] = None
    ppvz_spp_prc: Optional[float] = None
    ppvz_kvw_prc_base: Optional[float] = None
    ppvz_kvw_prc: Optional[float] = None
    sup_rating_prc_up: Optional[float] = None
    is_kgvp_v2: Optional[int] = None
    ppvz_sales_commission: Optional[float] = None
    ppvz_for_pay: Optional[float] = None
    ppvz_reward: Optional[float] = None
    acquiring_fee: Optional[float] = None
    acquiring_percent: Optional[float] = None
    payment_processing: Optional[str] = None
    acquiring_bank: Optional[str] = None
    ppvz_vw: Optional[float] = None
    ppvz_vw_nds: Optional[float] = None
    ppvz_office_name: Optional[str] = None
    ppvz_office_id: Optional[int] = None
    ppvz_supplier_id: Optional[int] = None
    ppvz_supplier_name: Optional[str] = None
    ppvz_inn: Optional[str] = None
    declaration_number: Optional[str] = None
    bonus_type_name: Optional[str] = None
    sticker_id: Optional[str] = None
    site_country: Optional[str] = None
    srv_dbs: Optional[bool] = None
    penalty: Optional[float] = None
    additional_payment: Optional[float] = None
    rebill_logistic_cost: Optional[float] = None
    rebill_logistic_org: Optional[str] = None
    storage_fee: Optional[float] = None
    deduction: Optional[float] = None
    acceptance: Optional[float] = None
    assembly_id: Optional[int] = None
    kiz: Optional[str] = None
    srid: Optional[str] = None
    report_type: Optional[int] = None
    is_legal_entity: Optional[bool] = None
    trbx_id: Optional[str] = None
    installment_cofinancing_amount: Optional[float] = None
    wibes_wb_discount_percent: Optional[float] = None
    raw_data: Optional[dict] = None

    class Config:
        from_attributes = True


class RealizationReportResponse(RealizationReportBase):
    id: int
    user_id: Optional[int] = None

    class Config:
        from_attributes = True


class ReportRequest(BaseModel):
    username: str
    apikey: str

    date_from: Optional[date] = None
    date_to: Optional[date] = None


class ImportReportsRequest(BaseModel):
    apikey: str
    username: str
    date_from: date
    date_to: date


class WildberriesOrderBase(BaseModel):
    srid: Optional[str] = None
    date: Optional[datetime] = None
    lastChangeDate: Optional[datetime] = None
    warehouseName: Optional[str] = None
    warehouseType: Optional[str] = None
    countryName: Optional[str] = None
    oblastOkrugName: Optional[str] = None
    regionName: Optional[str] = None
    supplierArticle: Optional[str] = None
    nmId: Optional[int] = None
    barcode: Optional[str] = None
    category: Optional[str] = None
    subject: Optional[str] = None
    brand: Optional[str] = None
    techSize: Optional[str] = None
    incomeID: Optional[int] = None
    isSupply: Optional[bool] = None
    isRealization: Optional[bool] = None
    totalPrice: Optional[float] = None
    discountPercent: Optional[float] = None
    spp: Optional[float] = None
    finishedPrice: Optional[float] = None
    priceWithDisc: Optional[float] = None
    isCancel: Optional[bool] = None
    cancelDate: Optional[datetime] = None
    sticker: Optional[str] = None
    gNumber: Optional[str] = None

    class Config:
        from_attributes = True


class WildberriesOrderResponse(WildberriesOrderBase):
    id: int
    user_id: Optional[int] = None

    class Config:
        from_attributes = True


class WildberriesOrderRequest(BaseModel):
    username: str
    apikey: str

    date_from: Optional[date] = None
    date_to: Optional[date] = None


class ImportOrderRequest(BaseModel):
    apikey: str
    username: str
    date_from: date


class WildberriesSaleBase(BaseModel):
    srid: Optional[str] = None
    date: Optional[datetime] = None
    lastChangeDate: Optional[datetime] = None
    warehouseName: Optional[str] = None
    warehouseType: Optional[str] = None
    countryName: Optional[str] = None
    oblastOkrugName: Optional[str] = None
    regionName: Optional[str] = None
    supplierArticle: Optional[str] = None
    nmId: Optional[int] = None
    barcode: Optional[str] = None
    category: Optional[str] = None
    subject: Optional[str] = None
    brand: Optional[str] = None
    techSize: Optional[str] = None
    incomeID: Optional[int] = None
    isSupply: Optional[bool] = None
    isRealization: Optional[bool] = None
    totalPrice: Optional[float] = None
    discountPercent: Optional[float] = None
    spp: Optional[float] = None
    paymentSaleAmount: Optional[float] = None
    forPay: Optional[float] = None
    finishedPrice: Optional[float] = None
    priceWithDisc: Optional[float] = None
    saleID: Optional[str] = None
    sticker: Optional[str] = None
    gNumber: Optional[str] = None

    class Config:
        from_attributes = True


class RealizationSalesResponse(WildberriesSaleBase):
    id: int
    user_id: Optional[int] = None

    class Config:
        from_attributes = True
