"""
API эндпоинты для работы со складами и остатками.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db import SessionLocal
from models import Warehouse, Stock, Product
from schemas import WarehouseCreate, WarehouseOut, StockCreate, StockOut

router = APIRouter(prefix="/stocks", tags=["stocks"])


def get_db():
    """Зависимость для получения сессии БД."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/warehouses", response_model=WarehouseOut, status_code=status.HTTP_201_CREATED)
def create_warehouse(warehouse: WarehouseCreate, db: Session = Depends(get_db)):
    """Создать новый склад."""
    db_warehouse = Warehouse(name=warehouse.name)
    db.add(db_warehouse)
    db.commit()
    db.refresh(db_warehouse)
    return db_warehouse


@router.post("", response_model=StockOut, status_code=status.HTTP_201_CREATED)
def create_or_update_stock(stock: StockCreate, db: Session = Depends(get_db)):
    """
    Создать или обновить остаток товара на складе.
    
    Логика: если запись для пары (product_id, warehouse_id) уже существует,
    обновляем количество. Иначе создаём новую запись.
    """
    product = db.query(Product).filter(Product.id == stock.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Товар с id={stock.product_id} не найден"
        )
    
    warehouse = db.query(Warehouse).filter(Warehouse.id == stock.warehouse_id).first()
    if not warehouse:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Склад с id={stock.warehouse_id} не найден"
        )
    
    existing_stock = db.query(Stock).filter(
        Stock.product_id == stock.product_id,
        Stock.warehouse_id == stock.warehouse_id
    ).first()
    
    if existing_stock:
        existing_stock.quantity = stock.quantity
        db.commit()
        db.refresh(existing_stock)
        db.refresh(existing_stock, ["product", "warehouse"])
        return existing_stock
    else:
        db_stock = Stock(
            product_id=stock.product_id,
            warehouse_id=stock.warehouse_id,
            quantity=stock.quantity
        )
        db.add(db_stock)
        db.commit()
        db.refresh(db_stock)
        db.refresh(db_stock, ["product", "warehouse"])
        return db_stock


@router.get("", response_model=List[StockOut])
def get_stocks(db: Session = Depends(get_db)):
    """
    Получить список всех остатков с информацией о товарах и складах.
    """
    stocks = db.query(Stock).all()
    return stocks
