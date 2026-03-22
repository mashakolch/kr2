
# задание 3.2
from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from pydantic import BaseModel

class Product(BaseModel):
    product_id: int
    name: str
    categorie: str
    price: int

fake_db = [
    Product(product_id=123, name="Чайник", categorie="Техника", price=1000),
    Product(product_id=100, name="Коврик", categorie="Для дома", price=1000)
]

app = FastAPI()

@app.get("/product/{product_id}")
def product_info(product_id: int):
    for p in fake_db:
        if p.product_id == product_id:
            return p
    
    
    raise HTTPException(
        status_code=404,
        detail=f"Product with id {product_id} not found"
    )

@app.get("/products/search")
def product_search(
    keyword: str = Query(..., min_length=1),
    categorie: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=100)
):
    results = []
    keyword_lower = keyword.lower()
    
    for p in fake_db:
        name_match = keyword_lower in p.name.lower()

        categorie_match = True
        if categorie:
            categorie_match = categorie.lower() == p.categorie.lower()
        
        if name_match and categorie_match:
            results.append(p)
    
    return results[:limit]
    
