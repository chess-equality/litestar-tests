"""Default main app entry point.

To run:

# With Litestar CLI
litestar --app app:create_app run

# With Uvicorn
uvicorn app:create_app --factory --reload
"""

from collections.abc import Callable, Mapping, Sequence
from contextlib import AbstractAsyncContextManager
from typing import Any

from litestar import Litestar, get
from litestar.di import Provide

# Define a clean type alias matching Litestar's exact expectation
LifespanType = (
    Callable[[Litestar], AbstractAsyncContextManager[Any]] | AbstractAsyncContextManager[Any]
)


@get("/")
async def index() -> str:
    return "Hello from Litestar Framework!"


@get("/books/{book_id:int}")
async def get_book(book_id: int) -> dict[str, int]:
    return {"book_id": book_id}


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
        route_handlers=[index, get_book],
        dependencies=app_dependencies,
        lifespan=lifespan if lifespan is not None else [],
    )
