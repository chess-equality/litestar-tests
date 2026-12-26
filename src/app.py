"""Default main app entry point.

To run:

# With Litestar CLI
litestar --app app:create_app run --reload

# With Uvicorn
uvicorn app:create_app --factory --reload
"""

from collections.abc import Callable, Mapping, Sequence
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass
from typing import Any

from litestar import Litestar, get
from litestar.di import Provide
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import RedocRenderPlugin, SwaggerRenderPlugin, ScalarRenderPlugin
from litestar.params import FromQuery

# Define a clean type alias matching Litestar's exact expectation
LifespanType = (
    Callable[[Litestar], AbstractAsyncContextManager[Any]] | AbstractAsyncContextManager[Any]
)


@dataclass
class TodoItem:
    title: str
    done: bool


TODO_LIST: list[TodoItem] = [
    TodoItem(title="Start writing TODO list", done=True),
    TodoItem(title="???", done=False),
    TodoItem(title="Profit", done=False),
]


@get("/")
async def index() -> str:
    return "Hello from Litestar Framework!"


@get("/books/{book_id:int}")
async def get_book(book_id: int) -> dict[str, int]:
    return {"book_id": book_id}


@get("/list")
async def get_list(done: FromQuery[bool | None] = None) -> list[TodoItem]:
    if done is None:
        return TODO_LIST
    return [item for item in TODO_LIST if item.done == done]


def create_app(
    *,
    dependencies: Mapping[str, Provide | Any] | None = None,
    lifespan: Sequence[LifespanType] | None = None,
) -> Litestar:
    """
    The Application Factory pattern means wrapping Litestar(...) inside a regular
    Python function—create_app() here—instead of creating a single global app instance
    at the top level of your file.

    :param dependencies:
    :param lifespan:
    :return:
    """
    # 1. Define default production dependencies here
    app_dependencies: dict[str, Provide | Any] = {
        # "db": Provide(provide_prod_db),
    }
    # 2. Allow tests to override or add dependencies
    if dependencies:
        app_dependencies.update(dependencies)

    return Litestar(
        route_handlers=[index, get_book, get_list],
        openapi_config=OpenAPIConfig(
            title="litestar-tests API",
            version="1.0.0",
            render_plugins=[
                RedocRenderPlugin(version="v2.5.4"),  # Pin to v2.x instead of "latest"
                SwaggerRenderPlugin(),
                ScalarRenderPlugin(),
            ],
        ),
        dependencies=app_dependencies,
        lifespan=lifespan if lifespan is not None else [],
    )
