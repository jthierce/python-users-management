import getpass

from .user import Region, Role, User
from .utils import Util


class Display:
    @staticmethod
    def display_welcome():
        print("=" * 40)
        print(" Welcome to American Hospital ")
        print("=" * 40)
        print()

    @staticmethod
    def ask_login():
        return input("Login:\n").lower().strip()

    @staticmethod
    def welcome_user(firstname):
        print(f"\nWelcome {firstname.title()} \n")

    @staticmethod
    def display_menu():
        print("\n--- SUPER ADMIN MENU ---")
        print("1. List users")
        print("2. Find user")
        print("3. Create user")
        print("4. Exit")

    @staticmethod
    # Display users as an aligned table, like an SQL query result
    def users_correct_display(users: list[dict], with_index: bool = False):
        if not users:
            print("\n--- USERS LIST ---")
            print("No users found.\n")
            return

        headers = ["Firstname", "LastName", "Username", "Email", "Region", "Role"]

        if with_index:
            headers = ["#"] + headers

        print("\n--- USERS LIST ---")

        rows = []
        for idx, u in enumerate(users, start=1):
            row = [
                u["firstname"].title(),
                u["last_name"].title(),
                u["username"],
                u["email"],
                Region(u["region"]).name.title(),
                Role(u["role"]).name.title(),
            ]

            if with_index:
                row = [idx] + row

            rows.append(row)

        col_widths = [
            max(len(str(row[i])) for row in ([headers] + rows))
            for i in range(len(headers))
        ]

        header_line = " | ".join(
            str(headers[i]).ljust(col_widths[i]) for i in range(len(headers))
        )
        print(header_line)
        print("-" * len(header_line))

        for row in rows:
            print(" | ".join(str(row[i]).ljust(col_widths[i]) for i in range(len(row))))

    @staticmethod
    # Paginate the display
    def display_users(users, page: int, total_pages: int):
        Display.users_correct_display(users, with_index=True)
        print(f"\nPage {page + 1} / {total_pages}")

    @staticmethod
    # Display options to update user
    def display_user(user: User):
        Display.users_correct_display([user.__dict__])
        print("Choose an option :")
        print("1)Update\n2)Delete\n3)Exit")

    @staticmethod
    # Display a menu for the update function
    def diplay_update_user(user):
        fields = list(User.UPDATABLE_FIELD)
        if user.role != Role.SUPER_ADMIN:
            fields.remove("role")
            fields.remove("region")
        text_to_display = ""
        for i, value in enumerate(fields):
            text_to_display += f"{i + 1}) {value}\n"
        print(text_to_display + "0) exit/save")

    @staticmethod
    # Display role for users
    def display_role_user():
        for i, role in enumerate([r for r in Role if r != Role.SUPER_ADMIN], start=1):
            print(f"{i}) {role.name.title()}")
        print("0) Exit")

    @staticmethod
    # Display the list of regions
    def display_select_region():
        for i, role in enumerate([r for r in Region], start=1):
            print(f"{i}) {role.name.title()}")

    @staticmethod
    # Admin choose a region for the user
    def ask_select_region():
        Display.display_select_region()
        valid_inputs = list(range(1, len(Region) + 1))
        user_input = None

        while not user_input in valid_inputs:
            if not user_input is valid_inputs and user_input != None:
                print("Invalid input")
            user_input = Util.to_int(input(f"[1-{len(Role) + 1}] ").strip())
        return user_input

    @staticmethod
    def ask_firstname():
        while True:
            firstname = input("Firstname: ").strip().lower()
            if firstname:
                return firstname
            print("Firstname cannot be empty.")

    @staticmethod
    def ask_lastname():
        while True:
            lastname = input("Last name: ").strip().lower()
            if lastname:
                return lastname
            print("Last name cannot be empty.")

    @staticmethod
    # Create a user
    def ask_create_user(user: User):
        print("\n--- CREATE USER ---")
        return {
            "firstname": Display.ask_firstname(),
            "last_name": Display.ask_lastname(),
            "region": Display.ask_select_region()
            if user.role == Role.SUPER_ADMIN
            else user.region,
            "password": getpass.getpass(
                "Password (leave empty to generate a random one): ", echo_char="*"
            ),
        }

    @staticmethod
    def user_created():
        print("User created successfully\n")

    @staticmethod
    # Generic function to display choice for the user using the program
    def ask_main_menu(number_of_choice: int):
        valid_inputs = list(range(1, number_of_choice + 1))
        print("Choose an option:")
        user_input = None
        while not user_input in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = Util.to_int(input(f"[1-{number_of_choice}] ").strip())
        return user_input

    @staticmethod
    # Display users for selection
    def ask_select_users(users_number: int, is_last_page: bool = True):
        valid_inputs = list(map(str, range(users_number + 1)))
        text = f"Choose users in list [1-{users_number}]. Press 0 to Exit"
        if not is_last_page:
            text += ", (N) Next page"
            valid_inputs += ["n"]
        print(text)
        user_input = None
        while not user_input in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = input().strip().lower()
        return user_input

    @staticmethod
    # Check user's input
    def ask_options_user():
        valid_inputs = list(range(1, 4))
        user_input = None
        while user_input is False or user_input not in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = Util.to_int(input("[1-3] ").strip())
        return user_input

    @staticmethod
    # Check user's input
    def ask_update_user(user: User):
        fields = list(User.UPDATABLE_FIELD)
        if user.role != Role.SUPER_ADMIN:
            fields.remove("role")
            fields.remove("region")
        valid_inputs = list(range(len(fields) + 1))
        user_input = None
        while user_input is False or user_input not in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = Util.to_int(input(f"[0-{len(fields)}] ").strip())
        return user_input

    @staticmethod
    # Check user's input
    def ask_role_user():
        valid_inputs = list(range(len(Role)))
        user_input = None
        while user_input is False or user_input not in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = Util.to_int(input(f"[0-{len(Role) - 1}] ").strip())
        return user_input - 1

    @staticmethod
    # Check user's input with the filters in search mode
    def ask_enum_choice(user: User):
        valid_inputs = []
        fields = {
            key: value
            for key, value in User.SEARCHABLE_FIELD.items()
            if not (user.role == Role.ADMIN and value == "region")
        }
        for key, value in fields.items():
            print(f"{key}: {value}")
            valid_inputs.append(key)
        print("0: Exit")
        valid_inputs.append(0)
        user_input = None
        while user_input is False or user_input not in valid_inputs:
            if not user_input is None:
                print("Invalid input")
            user_input = Util.to_int(
                input(f"Choose an option:\n[0-{len(fields)}] ").strip()
            )
        return user_input
