"""
Точка входа приложения SmartStockRetail.
FastAPI приложение для управления товарами, остатками и заказами.
"""
from fastapi import FastAPI
from db import engine, Base
from api import products, stocks, orders

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartStockRetail API",
    description="Учебное бизнес-приложение для розничной сети магазинов электроники",
    version="1.0.0"
)

app.include_router(products.router)
app.include_router(stocks.router)
app.include_router(orders.router)


@app.get("/")
def root():
    """Корневой эндпоинт с информацией о приложении."""
    return {
        "message": "SmartStockRetail API",
        "docs": "/docs",
        "version": "1.0.0"
    }
