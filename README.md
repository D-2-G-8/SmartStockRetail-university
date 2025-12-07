# SmartStockRetail

Учебное интегрированное бизнес-приложение для розничной сети магазинов электроники с собственным складом и интернет-магазином.

## Структура проекта

```
SmartStockRetail-university/
├── main.py              # Точка входа FastAPI приложения
├── db.py                # Инициализация подключения к БД и сессий
├── models.py            # SQLAlchemy-модели (Product, Warehouse, Stock, Order, OrderItem)
├── schemas.py           # Pydantic-схемы для валидации данных
├── requirements.txt     # Зависимости проекта
├── api/
│   ├── __init__.py
│   ├── products.py      # API эндпоинты для работы с товарами
│   ├── stocks.py        # API эндпоинты для складов и остатков
│   └── orders.py        # API эндпоинты для заказов и резервирования
└── smartstock.db        # SQLite база данных (создаётся автоматически)
```

## Технологический стек

- Python 3.11+
- FastAPI (веб-фреймворк)
- SQLAlchemy (ORM)
- SQLite (база данных)
- Pydantic (валидация данных)
- Uvicorn (ASGI сервер)

## Установка и запуск

### 1. Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate  # Для macOS/Linux
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

Или установка вручную:

```bash
pip install fastapi "uvicorn[standard]" sqlalchemy pydantic
```

### 3. Запуск приложения

**Важно:** Убедитесь, что виртуальное окружение активировано (в терминале должно быть видно `(venv)` перед командной строкой).

```bash
source venv/bin/activate  # Для macOS/Linux

uvicorn main:app --reload
```

Приложение будет доступно по адресу: `http://127.0.0.1:8000`

**Если возникает ошибка `ModuleNotFoundError: No module named 'sqlalchemy'`:**
- Убедитесь, что виртуальное окружение активировано
- Проверьте установку зависимостей: `pip install -r requirements.txt`

### 4. Документация API

После запуска откройте в браузере:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Эндпоинты

### Товары (Products)

- `POST /products` - Создать товар
- `GET /products` - Получить список всех товаров

### Склады и остатки (Stocks)

- `POST /stocks/warehouses` - Создать склад
- `POST /stocks` - Создать/обновить остаток товара на складе
- `GET /stocks` - Получить список всех остатков

### Заказы (Orders)

- `POST /orders` - Создать заказ
- `GET /orders` - Получить список всех заказов
- `POST /orders/{order_id}/reserve` - Зарезервировать заказ (уменьшить остатки)

## Приёмочные сценарии

### T-1: Регистрация товара и начального остатка

1. Создать товар через `POST /products` (например, `{"sku": "LAPTOP-001", "name": "Ноутбук"}`)
2. Создать склад через `POST /stocks/warehouses` (например, `{"name": "Основной склад"}`)
3. Добавить остаток через `POST /stocks` (например, `{"product_id": 1, "warehouse_id": 1, "quantity": 10}`)
4. Проверить через `GET /stocks`, что остаток соответствует ожидаемому

### T-2: Создание заказа и успешное резервирование

1. Создать заказ `POST /orders` с позициями (например, `{"items": [{"product_id": 1, "quantity": 2}]}`)
2. Вызвать `POST /orders/{id}/reserve`
3. Проверить:
   - Статус заказа стал "reserved" (через `GET /orders`)
   - Остатки уменьшились на величину заказа (через `GET /stocks`)

### T-3: Попытка резервирования при недостаточном остатке

1. Создать заказ на количество, превышающее доступный остаток
2. Вызвать `POST /orders/{id}/reserve`
3. Ожидание:
   - Вернётся 400 с понятным текстом
   - Остатки не изменятся
   - Статус заказа останется "new"

### T-4: Повторное резервирование уже зарезервированного заказа

1. Для заказа в статусе "reserved" повторно вызвать `/orders/{id}/reserve`
2. Ожидание: 400, "Резервировать можно только заказы в статусе new"

## Модель данных

- **Product** - товар (id, sku, name)
- **Warehouse** - склад (id, name)
- **Stock** - остаток товара на складе (id, product_id, warehouse_id, quantity)
- **Order** - заказ (id, status, created_at)
- **OrderItem** - позиция в заказе (id, order_id, product_id, quantity)

## Примечания

- База данных SQLite создаётся автоматически при первом запуске
- Модель данных пригодна для переноса на PostgreSQL (достаточно изменить DATABASE_URL в `db.py`)
- Для production рекомендуется использовать Alembic для миграций вместо `Base.metadata.create_all()`
