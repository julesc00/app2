from enum import Enum
from uuid import uuid4

from fastapi import FastAPI


class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


app = FastAPI()

@app.get("/")
async def root() -> dict:
    return {"message": "Hello, World!"}


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}

@app.get("/items/{item_id}")
async def read_item() -> dict:
    item_id = uuid4()
    return {"item_id": item_id}


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName) -> dict:
    if model_name == ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}

    return {"model_name": model_name, "message": "Have some residuals"}
