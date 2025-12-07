"""
Pydantic-схемы для валидации входных и выходных данных API.
"""
from pydantic import BaseModel, Field, conint
from typing import List, Optional
from datetime import datetime


# ========== Product схемы ==========

class ProductCreate(BaseModel):
    """Схема для создания товара."""
    sku: str = Field(..., description="Уникальный артикул товара")
    name: str = Field(..., description="Наименование товара")


class ProductOut(BaseModel):
    """Схема для вывода товара."""
    id: int
    sku: str
    name: str
    
    class Config:
        from_attributes = True


# ========== Warehouse схемы ==========

class WarehouseCreate(BaseModel):
    """Схема для создания склада."""
    name: str = Field(..., description="Название склада")


class WarehouseOut(BaseModel):
    """Схема для вывода склада."""
    id: int
    name: str
    
    class Config:
        from_attributes = True


# ========== Stock схемы ==========

class StockCreate(BaseModel):
    """Схема для создания/обновления остатка."""
    product_id: int = Field(..., description="ID товара")
    warehouse_id: int = Field(..., description="ID склада")
    quantity: conint(ge=0) = Field(..., description="Количество (>= 0)")


class StockOut(BaseModel):
    """Схема для вывода остатка с вложенными объектами."""
    id: int
    product_id: int
    warehouse_id: int
    quantity: int
    product: ProductOut
    warehouse: WarehouseOut
    
    class Config:
        from_attributes = True


# ========== Order схемы ==========

class OrderItemCreate(BaseModel):
    """Схема для создания позиции заказа."""
    product_id: int = Field(..., description="ID товара")
    quantity: conint(gt=0) = Field(..., description="Количество (должно быть > 0)")


class OrderCreate(BaseModel):
    """Схема для создания заказа."""
    items: List[OrderItemCreate] = Field(..., min_length=1, description="Список позиций заказа")


class OrderItemOut(BaseModel):
    """Схема для вывода позиции заказа."""
    id: int
    order_id: int
    product_id: int
    quantity: int
    product: ProductOut
    
    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    """Схема для вывода заказа с вложенными позициями."""
    id: int
    status: str
    created_at: datetime
    items: List[OrderItemOut]
    
    class Config:
        from_attributes = True
