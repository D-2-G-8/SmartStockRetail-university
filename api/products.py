"""
API эндпоинты для работы с товарами.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db import SessionLocal
from models import Product
from schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["products"])


def get_db():
    """Зависимость для получения сессии БД."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """
    Создать новый товар.
    
    Проверяет уникальность SKU. При дубликате возвращает 400.
    """
    existing_product = db.query(Product).filter(Product.sku == product.sku).first()
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Товар с SKU '{product.sku}' уже существует"
        )
    
    db_product = Product(sku=product.sku, name=product.name)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.get("", response_model=List[ProductOut])
def get_products(db: Session = Depends(get_db)):
    """Получить список всех товаров."""
    products = db.query(Product).all()
    return products
