
import pytest

from src.services.user_services import add_user
from database.models.user_model import User


def test_add_user_success(db_session):
    user = add_user(db_session, "Ishita")

    assert user.user_id is not None
    assert user.name == "Ishita"


def test_add_user_removes_extra_spaces(db_session):
    user = add_user(db_session, "  Ishita  ")

    assert user.name == "Ishita"


def test_add_user_empty_name(db_session):
    with pytest.raises(ValueError):
        add_user(db_session, "")


def test_add_user_whitespace_name(db_session):
    with pytest.raises(ValueError):
        add_user(db_session, "   ")


def test_add_user_is_saved_in_database(db_session):
    user = add_user(db_session, "Ishita")

    saved_user = db_session.get(User, user.user_id)

    assert saved_user is not None
    assert saved_user.name == "Ishita"
