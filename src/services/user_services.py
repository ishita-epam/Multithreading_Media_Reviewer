from database.models.user_model import User


def add_user(session, name: str) -> User:
    name = name.strip()
    if not name:
        raise ValueError("User name is required.")

    user = User(name=name)
    session.add(user)
    session.flush()
    return user


