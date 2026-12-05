import getpass
import os
import sqlite3

# CLeaner to use sys.exit than exit
import sys

from models.display import Display
from models.user import Role
from models.utils import Util

# Constant
DB_PATH = "db/Patient-First.db"

if sys.version_info < (3, 14):
    raise SystemExit(
        "Version de python trop faible, nécessite python 3.14 ou au dessus"
    )

os.makedirs("db", exist_ok=True)

# Check if database already exist
if os.path.isfile(DB_PATH):
    print("The db already exist pls delete if you want to restart the process")
    sys.exit(0)
con = sqlite3.connect(DB_PATH)

try:
    con.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        last_name TEXT NOT NULL,
        firstname TEXT NOT NULL,
        username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE,
        region INTEGER NOT NULL,
        password TEXT NOT NULL,
        blocked_at NUMERIC,
        role INTEGER NOT NULL DEFAULT 0
    )
    """)

    firstname = Display.ask_firstname()
    last_name = Display.ask_lastname()

    attemp_password = 0
    password = ""
    while attemp_password < 3:
        password = getpass.getpass("Insert password:\n", echo_char="*").strip()
        confirm_password = getpass.getpass(
            "Confirm the password:\n", echo_char="*"
        ).strip()
        if password == confirm_password and len(password) >= 8:
            break
        else:
            attemp_password += 1
            print("Incorrect same password, or length too short")

    # Error management with the super admin password
    if attemp_password == 3:
        print("Attemp to create password expired, script failed relaunch it\n")
        con.close()
        os.remove(DB_PATH)
        sys.exit(0)

    # Add the user to the database
    username = (
        Util.remove_accents(firstname[0]) + Util.remove_accents(last_name)
    ).replace(" ", "")

    con.execute(
        """
                INSERT INTO users
                (last_name, firstname, username, email, region, password, role)
                VALUES (?,?,?,?,?,?,?)
    """,
        (
            last_name.strip(),
            firstname.strip(),
            username,
            username + "@american-hosptial.intranet",
            1,
            Util.encrypt_password(password),
            int(Role.SUPER_ADMIN),
        ),
    )
except Exception as e:
    print("Error in db:\n" + str(e))
    con.close()
    os.remove(DB_PATH)
    sys.exit(0)
print(f"User created with username: {username}")
con.commit()
con.close()
