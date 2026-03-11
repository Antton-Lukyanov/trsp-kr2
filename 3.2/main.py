from fastapi import FastAPI, Query, HTTPException
from typing import Optional

app = FastAPI()

# База данных продуктов (для примера)
sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99},
]

# Словарь для быстрого доступа по ID
products_dict = {p["product_id"]: p for p in sample_products}

@app.get("/product/{product_id}")
async def get_product(product_id: int):
    """
    Возвращает продукт по его ID.
    """
    product = products_dict.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/products/search")
async def search_products(
    keyword: str = Query(..., description="Ключевое слово для поиска (обязательно)"),
    category: Optional[str] = Query(None, description="Категория для фильтрации"),
    limit: int = Query(10, ge=1, description="Максимальное количество результатов")
):
    """
    Ищет продукты по ключевому слову в названии (регистронезависимо).
    Опционально фильтрует по категории.
    """
    results = []
    keyword_lower = keyword.lower()

    for product in sample_products:
        # Проверка наличия ключевого слова в названии
        if keyword_lower in product["name"].lower():
            # Фильтрация по категории, если она указана
            if category and product["category"].lower() != category.lower():
                continue
            results.append(product)

    # Ограничение количества результатов
    return results[:limit]