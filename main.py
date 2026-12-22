from admin_login import admin_login
from user_login import user_login


def main_menu():

    while True:

        print("\n================================")
        print("       WELCOME TO ATM SYSTEM")
        print("================================")
        print("1. ADMIN LOGIN")
        print("2. USER LOGIN")
        print("3. EXIT")
        print("================================")

        choice = input("Enter Your Choice: ")

        if choice == "1":
            admin_login()

        elif choice == "2":
            user_login()

        elif choice == "3":
            print("Thank You For Using ATM!")
            break

        else:
            print("Invalid Choice!")


if __name__ == "__main__":
    main_menu()