import datetime
import getpass
import sqlite3
from collections.abc import Mapping
from dataclasses import dataclass
from enum import IntEnum
from types import MappingProxyType
from typing import Final

from .utils import Util

DB_PATH = "db/Patient-First.db"


# Integer attribution to the region
class Region(IntEnum):
    PARIS = 1
    RENNES = 2
    MARSEILLE = 3
    GRENOBLE = 4


# Integer attribution to the role
class Role(IntEnum):
    USER = 0
    ADMIN = 1
    SUPER_ADMIN = 2


@dataclass
# Definition of the user class
class User:
    id: int | None = None
    firstname: str = ""
    last_name: str = ""
    region: int = 0
    username: str = ""
    email: str = ""
    role: Role = Role.USER
    blocked_at: str | None = None

    UPDATABLE_FIELD: Final[tuple[str, ...]] = (
        "firstname",
        "last_name",
        "region",
        "role",
    )
    SEARCHABLE_FIELD: Final[Mapping[int, str]] = MappingProxyType(
        {
            1: "last_name",
            2: "firstname",
            3: "username",
            4: "email",
            5: "region",
        }
    )

    # List all users by username
    def list(self):
        if self.role < int(Role.ADMIN):
            print("Unhautorized access")
            return []
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        try:
            if self.role == Role.SUPER_ADMIN:
                cur.execute("""
                    SELECT *
                    FROM users
                    ORDER BY username
                """)
            else:
                cur.execute(
                    """
                    SELECT *
                    FROM users
                    WHERE region = ?
                    ORDER BY username
                """,
                    (self.region,),
                )
            row = cur.fetchall()
        finally:
            con.close()
        return row

    # Delete user by selecting his ID
    def delete(self):
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        try:
            cur.execute(
                """
                DELETE FROM users
                WHERE id = ?
            """,
                (self.id,),
            )
            deleted = cur.rowcount == 1
            con.commit()
            return deleted
        finally:
            con.close()

    # Save user to the database
    def save(self):
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        try:
            cur.execute(
                """
                UPDATE users
                SET firstname = ?, last_name = ?, region = ?, username = ?, email = ?, role = ?
                WHERE id = ?
            """,
                (
                    self.firstname,
                    self.last_name,
                    self.region,
                    self.username,
                    self.email,
                    int(self.role),
                    self.id,
                ),
            )
            con.commit()
        finally:
            con.close()

    @staticmethod
    # Admin login with username and password
    def login_admin(username: str, custom_message="Invalid password, retry"):
        limit_time = datetime.datetime.now() - datetime.timedelta(hours=8)
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        try:
            cur.execute(
                """
            SELECT *
            FROM users
            WHERE username = ?
            AND role >= ?
            AND(
                blocked_at IS NULL
                OR blocked_at <= ?
            )
            LIMIT 1
            """,
                (username, int(Role.ADMIN), limit_time),
            )

            row = cur.fetchone()
            if row is None:
                return None
            same_password = None
            for _ in range(3):
                password = getpass.getpass("Password:\n", echo_char="*")
                same_password = Util.check_password(password, row["password"])
                if not same_password:
                    print(custom_message)
                else:
                    break
            if not same_password:
                now = datetime.datetime.now()
                cur.execute(
                    "UPDATE users SET blocked_at = ? WHERE id = ?", (now, row["id"])
                )
                con.commit()
                return -1

            return User.from_row(row)
        finally:
            con.close()

    @classmethod
    # Insert a new user to the database
    def create(
        cls,
        firstname: str,
        last_name: str,
        region: str,
        username: str,
        email: str,
        role: Role,
        password: str,
    ):
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        hashed_password = Util.encrypt_password(password)
        cur.execute(
            """
            INSERT INTO users (firstname, last_name, region, username, email, role, password)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (firstname, last_name, region, username, email, int(role), hashed_password),
        )
        con.commit()
        con.close()

    # Find a user in the database with filters
    def find(self, filters: dict):
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        query = "SELECT * FROM users"
        if self.role < int(Role.SUPER_ADMIN):
            filters["region"] = self.region

        if filters:
            query += " WHERE " + " AND ".join([f"{key} LIKE ?" for key in filters])
        try:
            cur.execute(query, [f"%{value}%" for value in filters.values()])
            row = cur.fetchall()
            return row
        finally:
            con.close()

    @classmethod
    # Create an object User from a line in the table
    def from_row(cls, row):
        return cls(
            row["id"],
            row["firstname"],
            row["last_name"],
            row["region"],
            row["username"],
            row["email"],
            row["role"],
            row["blocked_at"],
        )

    @staticmethod
    # Generate an username with combination of the first letter of the firstname and the last name, if already exists add a number
    def generate_username(firstname, last_name):
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        cur = con.cursor()
        tmp_username = (
            (Util.remove_accents(firstname[0]) + Util.remove_accents(last_name))
            .lower()
            .replace(" ", "")
        )
        username = tmp_username
        username_choosed = False
        i = 0
        try:
            while not username_choosed:
                cur.execute(
                    """
                    SELECT COUNT(*) as count
                    FROM users
                    WHERE username = ?
                """,
                    (username,),
                )
                row = cur.fetchone()
                if row["count"] == 0:
                    username_choosed = True
                else:
                    i += 1
                    username = tmp_username + str(i)
            return username
        finally:
            con.close()
