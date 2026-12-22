from database import get_connection


def admin_dashboard():

    while True:

        print("\n====================================")
        print("          ADMIN DASHBOARD")
        print("====================================")

        print("1. Create New User")
        print("2. View All Users")
        print("3. Create Bank Account")
        print("4. View All Accounts")
        print("5. Block / Unblock Card")
        print("6. View All Transactions")
        print("7. ATM Cash Management")
        print("8. Logout")

        print("====================================")

        choice = input("Enter Your Choice: ")

        # 1. CREATE NEW USER
        if choice == "1":

            print("\n========== CREATE NEW USER ==========")

            name = input("Enter Full Name: ")
            mobile = input("Enter Mobile Number: ")
            email = input("Enter Email: ")
            address = input("Enter Address: ")

            conn = get_connection()

            if conn:
                cursor = conn.cursor()

                try:
                    cursor.execute("""
                        INSERT INTO users
                        (full_name, mobile, email, address)
                        VALUES (%s, %s, %s, %s)
                    """, (name, mobile, email, address))

                    conn.commit()

                    print("\nUser Created Successfully!")
                    print("User ID:", cursor.lastrowid)

                except Exception as e:
                    conn.rollback()
                    print("\nError:", e)

                finally:
                    cursor.close()
                    conn.close()

        # 2. VIEW ALL USERS
        elif choice == "2":

            print("\n========== ALL USERS ==========")

            conn = get_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT user_id, full_name, mobile,
                    email, address
                    FROM users
                """)

                records = cursor.fetchall()

                if records:
                    for user in records:
                        print("\nUser ID:", user[0])
                        print("Name:", user[1])
                        print("Mobile:", user[2])
                        print("Email:", user[3])
                        print("Address:", user[4])
                        print("--------------------------------")

                else:
                    print("No Users Found!")

                cursor.close()
                conn.close()

        # 3. CREATE BANK ACCOUNT
        elif choice == "3":

            print("\n========== CREATE BANK ACCOUNT ==========")

            try:
                user_id = int(input("Enter User ID: "))
                account_number = input("Enter Account Number: ")
                balance = float(input("Enter Opening Balance: "))

                if balance < 0:
                    print("Balance cannot be negative!")

                else:
                    conn = get_connection()

                    if conn:
                        cursor = conn.cursor()

                        try:
                            cursor.execute("""
                                INSERT INTO accounts
                                (user_id, account_number, balance)
                                VALUES (%s, %s, %s)
                            """, (user_id, account_number, balance))

                            conn.commit()

                            print("\nAccount Created Successfully!")
                            print("Account ID:", cursor.lastrowid)

                        except Exception as e:
                            conn.rollback()
                            print("\nError:", e)

                        finally:
                            cursor.close()
                            conn.close()

            except ValueError:
                print("Please Enter Valid Details!")

        # 4. VIEW ALL ACCOUNTS
        elif choice == "4":

            print("\n========== ALL ACCOUNTS ==========")

            conn = get_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT account_id, user_id,
                    account_number, balance, account_status
                    FROM accounts
                """)

                records = cursor.fetchall()

                if records:
                    for account in records:
                        print("\nAccount ID:", account[0])
                        print("User ID:", account[1])
                        print("Account Number:", account[2])
                        print("Balance:", account[3])
                        print("Status:", account[4])
                        print("--------------------------------")

                else:
                    print("No Accounts Found!")

                cursor.close()
                conn.close()

        # 5. BLOCK / UNBLOCK CARD
        elif choice == "5":

            print("\n========== CARD MANAGEMENT ==========")

            card_number = input("Enter ATM Card Number: ")
            status = input("Enter Status (Active/Blocked): ").capitalize()

            if status not in ["Active", "Blocked"]:
                print("Invalid Status!")

            else:
                conn = get_connection()

                if conn:
                    cursor = conn.cursor()

                    cursor.execute("""
                        UPDATE atm_cards
                        SET card_status = %s,
                            failed_attempts = 0
                        WHERE card_number = %s
                    """, (status, card_number))

                    conn.commit()

                    if cursor.rowcount > 0:
                        print("\nCard Status Updated Successfully!")
                    else:
                        print("\nCard Not Found!")

                    cursor.close()
                    conn.close()

        # 6. VIEW ALL TRANSACTIONS
        elif choice == "6":

            print("\n========== ALL TRANSACTIONS ==========")

            conn = get_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT transaction_id, account_id,
                    transaction_type, amount,
                    description, transaction_date
                    FROM transactions
                    ORDER BY transaction_id DESC
                """)

                records = cursor.fetchall()

                if records:
                    for transaction in records:
                        print("\nTransaction ID:", transaction[0])
                        print("Account ID:", transaction[1])
                        print("Type:", transaction[2])
                        print("Amount:", transaction[3])
                        print("Description:", transaction[4])
                        print("Date:", transaction[5])
                        print("--------------------------------")

                else:
                    print("No Transactions Found!")

                cursor.close()
                conn.close()

        # 7. ATM CASH MANAGEMENT
        elif choice == "7":

            print("\n========== ATM CASH MANAGEMENT ==========")

            conn = get_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT atm_id, total_cash
                    FROM atm_cash
                """)

                records = cursor.fetchall()

                if records:
                    for atm in records:
                        print("\nATM ID:", atm[0])
                        print("Available Cash: Rs.", atm[1])

                    print("\n1. Add Cash")
                    print("2. Back")

                    cash_choice = input("Enter Choice: ")

                    if cash_choice == "1":

                        try:
                            amount = float(input("Enter Cash Amount: "))

                            if amount <= 0:
                                print("Enter a valid amount!")

                            else:
                                cursor.execute("""
                                    UPDATE atm_cash
                                    SET total_cash = total_cash + %s
                                    WHERE atm_id = %s
                                """, (amount, records[0][0]))

                                conn.commit()
                                print("\nATM Cash Updated Successfully!")

                        except ValueError:
                            print("Invalid Amount!")

                else:
                    print("ATM Cash Record Not Found!")

                cursor.close()
                conn.close()

        # 8. LOGOUT
        elif choice == "8":

            print("\nAdmin Logout Successful!")
            break

        else:
            print("\nInvalid Choice! Please Try Again.")

        print("\n====================================")
        input("Press Enter to Continue...")


if __name__ == "__main__":
    admin_dashboard()