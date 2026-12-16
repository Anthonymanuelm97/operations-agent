from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    price: float = Field(gt=0)
    available: bool = True


class OrderItem(BaseModel):
    product_id: str = Field(min_length=1)
    quantity: int = Field(ge=1)


class Order(BaseModel):
    customer: str = Field(min_length=1, max_length=80)
    items: list[OrderItem] = Field(min_length=1)

class RegisteredOrder(Order):
    total: float = Field(ge=0)