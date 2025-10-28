import hashlib
from mongo_conn import users 

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_credentials(username, password):
    try:
        user = users.find_one({"username": username})
        if user:
            hashed_input_password = hash_password(password)
            return user.get("password_hash") == hashed_input_password
        else:
            return False
    except Exception as e:
        print(f"Eroare la verificarea datelor: {e}")
        return False

def user_exists(username):
    return users.find_one({"username": username}) is not None

def add_user(username, password, role="client", email=None):
    if user_exists(username):
        print("Userul există deja!")
        return None

    user_doc = {
        "username": username,
        "password_hash": hash_password(password),
        "role": role,
        "email": email
    }
    try:
        result = users.insert_one(user_doc)
        return result.inserted_id
    except Exception as e:
        print(f"Eroare la adăugare user: {e}")
        return None

if __name__ == "__main__":
    for user in users.find():
        print(user)