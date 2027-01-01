from pathlib import Path

import pytest

from fastapi_builder.utils import new_app_inject_into_project

API = Path("api/routes/api.py")
BASE = Path("db/base.py")


@pytest.fixture(autouse=True)
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    API.parent.mkdir(parents=True)
    BASE.parent.mkdir()


def test_utils_reexports_injection() -> None:
    from fastapi_builder import app_injection

    assert new_app_inject_into_project is app_injection.new_app_inject_into_project


@pytest.mark.parametrize(
    ("exports", "expected_exports"),
    [
        (
            "\n__all__ = ['Base', \"User\"]\n",
            '\n__all__ = ["Base", "User", "ComputerBook"]\n',
        ),
        ("", ""),
    ],
    ids=["mixed-quotes", "missing-all"],
)
def test_inject_after_last_matches(exports: str, expected_exports: str) -> None:
    API.write_text(
        "from apps.app_user.api import router as user_router\n"
        "from apps.app_shop.api import router as shop_router\n"
        "\nrouter = APIRouter()\n"
        "router.include_router(user_router)\n"
        "router.include_router(shop_router)\n"
        "# end\n",
        encoding="utf8",
    )
    BASE.write_text(
        "from models.base import Base\n"
        "from apps.app_user.model import User\n" + exports,
        encoding="utf8",
    )

    new_app_inject_into_project(
        folder_name="computer-book",
        pascal_name="ComputerBook",
        snake_name="computer_book",
    )

    assert API.read_text(encoding="utf8") == (
        "from apps.app_user.api import router as user_router\n"
        "from apps.app_shop.api import router as shop_router\n"
        "from apps.app_computer-book.api import router as computer-book_router\n"
        "\nrouter = APIRouter()\n"
        "router.include_router(user_router)\n"
        "router.include_router(shop_router)\n"
        'router.include_router(computer-book_router, tags=["ComputerBook 类"], '
        'prefix="/computer_books")\n'
        "# end\n"
    )
    assert BASE.read_text(encoding="utf8") == (
        "from models.base import Base\n"
        "from apps.app_user.model import User\n"
        "from apps.app_computer_book.model import ComputerBook\n" + expected_exports
    )


def test_inject_without_matches_or_all() -> None:
    API.write_text("# routes\n", encoding="utf8")
    BASE.write_text("# models\n", encoding="utf8")

    new_app_inject_into_project("book", "Book", "book")

    assert API.read_text(encoding="utf8") == (
        '\nrouter.include_router(book_router, tags=["Book 类"], prefix="/books")'
        "\nfrom apps.app_book.api import router as book_router# routes\n"
    )
    assert BASE.read_text(encoding="utf8") == (
        "\nfrom apps.app_book.model import Book# models\n"
    )


def test_missing_api_leaves_models_untouched() -> None:
    BASE.write_text("__all__ = []\n", encoding="utf8")

    with pytest.raises(FileNotFoundError) as error:
        new_app_inject_into_project("book", "Book", "book")

    assert Path(error.value.filename) == API
    assert BASE.read_text(encoding="utf8") == "__all__ = []\n"


def test_missing_base_raises_after_updating_routes() -> None:
    API.write_text("router.include_router(user_router)\n", encoding="utf8")

    with pytest.raises(FileNotFoundError) as error:
        new_app_inject_into_project("book", "Book", "book")

    assert Path(error.value.filename) == BASE
    assert API.read_text(encoding="utf8") == (
        "\nfrom apps.app_book.api import router as book_router"
        "router.include_router(user_router)\n"
        'router.include_router(book_router, tags=["Book 类"], prefix="/books")\n'
    )
