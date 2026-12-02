

import json
import os

from werkzeug.security import generate_password_hash

# Intentionally published, lab-only credentials. Several are weak on purpose.
ACCOUNTS = [
    ("admin", "Adm!n-7Qx#92vL", "admin"),
    ("alice", "Summer2024", "user"),
    ("bob", "bob12345", "user"),
    ("carol", "Tr0ub4dor&3", "user"),
    ("dave", "qwerty", "user"),
    ("eve", "P@ssw0rd!", "user"),
    ("frank", "correct-horse-battery", "user"),
    ("grace", "G7r#kP2$mWz9", "user"),
]

users = {
    name: {"hash": generate_password_hash(pw, method="pbkdf2:sha256"),
           "role": role}
    for name, pw, role in ACCOUNTS
}

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(users, f, indent=2)

print(f"Wrote {len(users)} users to users.json")