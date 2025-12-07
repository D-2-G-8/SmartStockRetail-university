"""
API эндпоинты для работы с заказами и резервированием.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db import SessionLocal
from models import Order, OrderItem, Product, Stock, Warehouse
from schemas import OrderCreate, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


def get_db():
    """Зависимость для получения сессии БД."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    """
    Создать новый заказ.
    
    Проверяет, что список позиций не пустой и все товары существуют.
    """
    if not order.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Заказ должен содержать хотя бы одну позицию"
        )
    
    product_ids = {item.product_id for item in order.items}
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    found_product_ids = {p.id for p in products}
    
    missing_ids = product_ids - found_product_ids
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Товары с id={missing_ids} не найдены"
        )
    
    db_order = Order(status="new")
    db.add(db_order)
    db.flush()

    for item in order.items:
        db_item = OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(db_item)
    
    db.commit()
    db.refresh(db_order)
    return db_order


@router.get("", response_model=List[OrderOut])
def get_orders(db: Session = Depends(get_db)):
    """Получить список всех заказов с позициями."""
    orders = db.query(Order).all()
    return orders


@router.post("/{order_id}/reserve", response_model=OrderOut)
def reserve_order(order_id: int, db: Session = Depends(get_db)):
    """
    Зарезервировать заказ (уменьшить остатки на складе).
    
    Логика резервирования:
    1. Проверяет существование заказа
    2. Разрешает резервирование только для заказов в статусе "new"
    3. Для каждой позиции проверяет достаточность остатка на складе
    4. Если всё в порядке - уменьшает остатки и переводит заказ в статус "reserved"
    5. При недостатке остатка возвращает 400, остатки не изменяются
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Заказ с id={order_id} не найден"
        )
    
    if order.status != "new":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Резервировать можно только заказы в статусе 'new'. Текущий статус: '{order.status}'"
        )
    
    first_warehouse = db.query(Warehouse).first()
    if not first_warehouse:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="В системе нет складов"
        )
    warehouse_id = first_warehouse.id
    
    for item in order.items:
        stock = db.query(Stock).filter(
            Stock.product_id == item.product_id,
            Stock.warehouse_id == warehouse_id
        ).first()
        
        if not stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Недостаточно товара id={item.product_id} для резервирования (остаток отсутствует)"
            )
        
        if stock.quantity < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Недостаточно товара id={item.product_id} для резервирования (доступно: {stock.quantity}, требуется: {item.quantity})"
            )
    
    for item in order.items:
        stock = db.query(Stock).filter(
            Stock.product_id == item.product_id,
            Stock.warehouse_id == warehouse_id
        ).first()
        stock.quantity -= item.quantity
    
    order.status = "reserved"
    db.commit()
    db.refresh(order)
    
    return order
