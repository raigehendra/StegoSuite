from configuration import users_collection
from database.models import UserSignup, UserLogin
import re
import bcrypt


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(password: str, stored_password: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored_password.encode("utf-8"))
    except (ValueError, TypeError):
        return False


async def register_user(user: UserSignup):
    user_data = user.model_dump()
    user_data["email"] = user_data["email"].strip().lower()

    existing = users_collection.find_one({"email": user_data["email"]})
    if existing is not None:
        return {"message": "An account with this email already exists"}

    user_data["password"] = _hash_password(user_data["password"])
    users_collection.insert_one(user_data)
    return {"message": "User registered successfully"}


async def login_user(user: UserLogin):
    normalized_email = user.email.strip().lower()
    db_user = users_collection.find_one({
        "email": {"$regex": f"^{re.escape(normalized_email)}$", "$options": "i"}
    })
    if db_user is None:
        return {"message": "User not found"}

    stored_password = db_user.get("password", "")
    valid = _verify_password(user.password, stored_password)

    # Lazy migration for accounts created by older versions that stored plaintext.
    if not valid and stored_password == user.password:
        users_collection.update_one(
            {"_id": db_user["_id"]},
            {"$set": {"password": _hash_password(user.password), "email": normalized_email}},
        )
        valid = True

    if not valid:
        return {"message": "Incorrect password"}

    return {
        "message": "Login successful",
        "user_id": str(db_user["_id"]),
        "username": db_user.get("username", ""),
        "email": db_user.get("email", normalized_email),
    }
