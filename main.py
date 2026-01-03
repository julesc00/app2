import random
from enum import Enum
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, Path, Query
from pydantic import AfterValidator, BaseModel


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

data = {
    "isbn-9781529046137": "The Hitchhiker's Guide to the Galaxy",
    "imdb-tt0371724": "The Hitchhiker's Guide to the Galaxy",
    "isbn-9781439512982": "Isaac Asimov: The Complete Stories, Vol. 2",
}

"""
When you declare other function parameters that are not part of the path parameters, 
they are automatically interpreted as "query" parameters.
"""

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
    item_dict = item.model_dump()
    if item.tax is not None:
        price_with_tax = item.price + item.tax
        item_dict.update({"price_with_tax": price_with_tax})
    return item_dict


@app.post("/items2/")
async def create_items2(item2: Item) -> Item:
    return item2


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item, q: str | None = None) -> dict:
    result = {"item_id": item_id, **item.model_dump()}
    if q:
        result.update({"q": q})
    return result


"""
Query Parameters and String Validations

So, you would use (preferably):

q: Annotated[str, Query()] = "rick"
...or in older code bases you will find:


q: str = Query(default="rick")
"""

@app.get("/items/")
async def read_items(q: Annotated[str | None, Query(max_length=50, min_length=3, pattern="^fixedquery$")] = None) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@app.get("/items/")
async def read_items_old(q: str | None = Query(default=None, max_length=50, min_length=3)) -> dict:
    # FastAPI older syntax for version 0.95.0
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@app.get("/items/")
async def read_items_req_param_w_query(q: Annotated[str, Query(min_length=3)]) -> dict:
    # FastAPI older syntax for version 0.95.0
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@app.get("/items/")
async def read_items_req_is_none(q: Annotated[str | None, Query(min_length=3)] = None) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


"""Query Parameters list / multiple values"""
@app.get("/items/")
async def read_items_list(q: Annotated[list[str] | None, Query()] = None) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


@app.get("/items/")
async def read_items_w_title(q: Annotated[str | None, Query(
    title="Query string",
    description="Query string for the items to search in the database that have a good match",
    min_length=3)] = None) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


"""Alias parameters"""
@app.get("/items/")
async def read_items_alias(
    q: Annotated[
        str | None,
        Query(
            alias="item-query",
            title="Query string",
            description="Query string for the items to search in the database that have a good match",
            min_length=3,
        ),
    ] = None,
) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


"""Deprecated parameters"""
@app.get("/items/")
async def read_items_deprecated(
    q: Annotated[
        str | None,
        Query(
            alias="item-query",
            title="Query string",
            description="Query string for the items to search in the database that have a good match",
            min_length=3,
            pattern="^fixedquery$",
            deprecated=True,
        ),
    ] = None,
) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


"""Exclude parameters from OpenAPI"""
@app.get("/items/")
async def read_items_exclude(
    q: Annotated[
        str | None,
        Query(
            alias="item-query",
            title="Query string",
            description="Query string for the items to search in the database that have a good match",
            min_length=3,
            include_in_schema=False,
        ),
    ] = None,
) -> dict:
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results


"""
Custom Validation¶
There could be cases where you need to do some custom validation that can't be done with the parameters shown above.

In those cases, you can use a custom validator function that is applied after the normal validation (e.g. after validating that the value is a str).

You can achieve that using Pydantic's AfterValidator inside of Annotated.

If you need to do any type of validation that requires communicating with any external component, like a database or 
another API, you should instead use FastAPI Dependencies, you will learn about them later.
These custom validators are for things that can be checked with only the same data provided in the request.
"""

def check_valid_id(id: str) -> str:
    if not id.startswith(("isbn-", "imdb-")):
        raise ValueError("Invalid ID format, it must start with 'isbn-' or 'imdb-'")
    return id


@app.get("/articulos/")
async def read_items_validator(
    id: Annotated[str | None, AfterValidator(check_valid_id)] = None,
) -> dict:
    print("ID: ", id)
    if id:
        item = data.get(id)
    else:
        id, item = random.choice(list(data.items()))
    return {"id": id, "name": item}


"""
Path parameters and numeric validations

A path parameter is always required as it has to be part of the path. Even if you declared it with None or 
set a default value, it would not affect anything, it would still be always required.
"""
# @app.get("/articles/{item_id}")
# async def read_items_path(
#     item_id: Annotated[int, Path(title="The ID of the item to get")],
#     q: Annotated[str | None, Query(alias="item-query")] = None,
# ) -> dict:
#     results = {"item_id": item_id}
#     print(f"Q: {q}")
#     if q:
#         results.update({"q": q})
#     print(results)
#     return results


"""Number validations"""
@app.get("/articles/{item_id}")
async def read_items_path_num_validations(
    item_id: Annotated[
        int,
        Path(
            title="The ID of the item to get",
            ge=1,
            le=1000,
        ),
    ],
    q: Annotated[str | None, Query(alias="item-query")],
    size: Annotated[float, Query(gt=0, lt=10.5)]
) -> dict:
    results = {"item_id": item_id}
    print(f"Q: {q}")
    if q:
        results.update({"q": q})
    if size:
        results.update({"size": size})
    print(results)
    return results

