from enum import Enum
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel


class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


app = FastAPI()

@app.get("/")
async def root() -> dict:
    return {"message": "Hello, World!"}


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}

# @app.get("/items/{item_id}")
# async def read_item() -> dict:
#     item_id = uuid4()
#     return {"item_id": item_id}


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName) -> dict:
    if model_name == ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}

    return {"model_name": model_name, "message": "Have some residuals"}


# Path parameters, path convertor
@app.get("/files/{file_path:path}")
async def read_file(file_path: str) -> dict:
    return {"file_path": file_path}


# Query parameters
fake_items_db = [{"item_name": "Foo"}, {"item_name": "Bar"}, {"item_name": "Baz"}]

@app.get("/items/")
async def read_item(skip: int = 0, limit: int = 10):
    return fake_items_db[skip : skip + limit]


# Optional parameters
@app.get("/items/{item_id}")
async def read_item(item_id: str, q: str | None = None) -> dict:
    # In this case, the function parameter q will be optional, and will be None by default.
    if q:
        return {"item_id": item_id, "q": q}
    return {"item_id": item_id}


# Query parameter type conversion
@app.get("/items/{item_id}")
async def read_item2(item_id: str, q: str | None = None, short: bool = False):
    item = {"item_id": item_id}
    if q:
        item.update({"q": q})
    if not short:
        item.update(
            {"description": "This is an amazing item that has a long description"}
        )
    return item


# Multiple path and query parameters
@app.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int, item_id: str, q: str | None = None, short: bool = False
) -> dict:
    item = {"item_id": item_id, "owner_id": user_id}
    if q:
        item.update({"q": q})
    if not short:
        item.update(
            {"description": "This is an amazing item that has a long description"}
        )
    return item


# Required query parameters, to make a query parameter required, you can simply remove the default value
@app.get("/items/{item_id}")
async def read_item3(item_id: str, needy: str) -> dict:
    item = {"item_id": item_id, "needy": needy}
    return item


"""
Request Body
"""

@app.post("/items/")
async def create_item(item: Item) -> dict:
    return item.to_dict()