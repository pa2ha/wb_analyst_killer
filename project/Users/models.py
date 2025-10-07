from sqlalchemy import ForeignKey, String, BigInteger, Integer, Float, Boolean, Date, DateTime, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase
from typing import Optional
from datetime import date, datetime


class Base(DeclarativeBase):
    pass


class Users(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str]
    apikey: Mapped[str] = mapped_column(unique=True)
    is_active: Mapped[bool] = mapped_column(default=False)

    realization_reports: Mapped[list["RealizationReport"]] = relationship(back_populates="user")
    wb_orders: Mapped[list["WildberriesOrder"]] = relationship(back_populates="user")
    wb_sales: Mapped[list["WildberriesSales"]] = relationship(back_populates="user")

    def __repr__(self):
        return f"<User(username={self.username})>"


class RealizationReport(Base):
    __tablename__ = 'realization_report'

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=False)
    user: Mapped[Optional["Users"]] = relationship(back_populates="realization_reports")

    realizationreport_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_from: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    date_to: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    create_dt: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    currency_name: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    suppliercontract_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    rrd_id: Mapped[Optional[int]] = mapped_column(BigInteger, unique=True, nullable=True)
    gi_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    dlv_prc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fix_tariff_date_from: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    fix_tariff_date_to: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    subject_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    nm_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    sa_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    ts_name: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    barcode: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    doc_type_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    quantity: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    retail_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    retail_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sale_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    commission_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    office_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    supplier_oper_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    order_dt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    sale_dt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    rr_dt: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    shk_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    retail_price_withdisc_rub: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    delivery_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    return_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    delivery_rub: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    gi_box_type_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    product_discount_for_report: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    supplier_promo: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rid: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    ppvz_spp_prc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_kvw_prc_base: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_kvw_prc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sup_rating_prc_up: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_kgvp_v2: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ppvz_sales_commission: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_for_pay: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_reward: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    acquiring_fee: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    acquiring_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    payment_processing: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    acquiring_bank: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ppvz_vw: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_vw_nds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ppvz_office_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ppvz_office_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    ppvz_supplier_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    ppvz_supplier_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ppvz_inn: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    declaration_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    bonus_type_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    sticker_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    site_country: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    srv_dbs: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    penalty: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    additional_payment: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rebill_logistic_cost: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rebill_logistic_org: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    storage_fee: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    deduction: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    acceptance: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    assembly_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    kiz: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    srid: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    report_type: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    is_legal_entity: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    trbx_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    installment_cofinancing_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    wibes_wb_discount_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self):
        return f"<RealizationReport(realizationreport_id={self.realizationreport_id}, date_from={self.date_from}, date_to={self.date_to}, rrd_id={self.rrd_id})>"


class WildberriesOrder(Base):
    __tablename__ = 'wildberries_orders'

    id: Mapped[int] = mapped_column(primary_key=True)
    srid: Mapped[Optional[str]] = mapped_column(String(100), nullable=False, unique=True)

    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=False)
    user: Mapped[Optional["Users"]] = relationship(back_populates="wb_orders")

    date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    lastChangeDate: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    cancelDate: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    warehouseName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    warehouseType: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    countryName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    oblastOkrugName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    regionName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    supplierArticle: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    nmId: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    barcode: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    subject: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    brand: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    techSize: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    totalPrice: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    discountPercent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    finishedPrice: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    priceWithDisc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    isSupply: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)
    isRealization: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)
    isCancel: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)

    incomeID: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    sticker: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    gNumber: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self):
        return f"<WBOrder(srid={self.srid}, nmId={self.nmId}, date={self.date})>"


class WildberriesSales(Base):
    __tablename__ = 'wildberries_sales'

    id: Mapped[int] = mapped_column(primary_key=True)
    srid: Mapped[Optional[str]] = mapped_column(String(100), nullable=False, unique=True)

    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=False)
    user: Mapped[Optional["Users"]] = relationship(back_populates="wb_sales")

    date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    lastChangeDate: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    warehouseName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    warehouseType: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    countryName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    oblastOkrugName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    regionName: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    supplierArticle: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    nmId: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    barcode: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    subject: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    brand: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    techSize: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    incomeID: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    isSupply: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)
    isRealization: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)

    totalPrice: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    discountPercent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    paymentSaleAmount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    forPay: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    finishedPrice: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    priceWithDisc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    saleID: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sticker: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    gNumber: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    def __repr__(self):
        return f"<WBSale(srid={self.srid}, nmId={self.nmId}, date={self.date})>"
