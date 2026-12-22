from database import get_connection
import hashlib


def user_dashboard(account_id, user_id, full_name):

    while True:

        print("\n========== USER DASHBOARD ==========")
        print("Welcome:", full_name)

        print("\n1. Balance Inquiry")
        print("2. Cash Withdrawal")
        print("3. Cash Deposit")
        print("4. Fund Transfer")
        print("5. Mini Statement")
        print("6. Change PIN")
        print("7. Account Details")
        print("8. Logout")

        print("------------------------------------")

        choice = input("Enter Your Choice: ")

        conn = get_connection()

        if choice == "8":
            print("\nUser Logout Successful!")
            break

        if choice not in ["1", "2", "3", "4", "5", "6", "7"]:
            print("\nInvalid Choice!")
            continue

        if conn is None:
            print("Database Connection Failed!")
            continue

        cursor = conn.cursor()

        try:

            # 1. BALANCE INQUIRY
            if choice == "1":

                cursor.execute("""
                    SELECT balance FROM accounts
                    WHERE account_id = %s
                """, (account_id,))

                result = cursor.fetchone()

                print("\n========== ACCOUNT BALANCE ==========")
                print("Available Balance: Rs.", result[0])

            # 2. CASH WITHDRAWAL
            elif choice == "2":

                print("\n========== CASH WITHDRAWAL ==========")

                amount = float(input("Enter Withdrawal Amount: "))

                if amount <= 0:
                    print("Enter Valid Amount!")

                else:
                    cursor.execute("""
                        SELECT balance FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                    """, (account_id,))

                    balance = cursor.fetchone()[0]

                    if amount > balance:
                        print("Insufficient Balance!")

                    else:
                        cursor.execute("""
                            UPDATE accounts
                            SET balance = balance - %s
                            WHERE account_id = %s
                        """, (amount, account_id))

                        cursor.execute("""
                            UPDATE atm_cash
                            SET total_cash = total_cash - %s
                            WHERE atm_id = 1
                            AND total_cash >= %s
                        """, (amount, amount))

                        if cursor.rowcount == 0:
                            raise ValueError("ATM has insufficient cash!")

                        cursor.execute("""
                            INSERT INTO transactions
                            (account_id, transaction_type,
                            amount, description)
                            VALUES (%s, 'Withdrawal', %s, %s)
                        """, (account_id, amount, "Cash Withdrawal"))

                        conn.commit()
                        print("Withdrawal Successful!")
                        print("Withdrawn Amount: Rs.", amount)

            # 3. CASH DEPOSIT
            elif choice == "3":

                print("\n========== CASH DEPOSIT ==========")

                amount = float(input("Enter Deposit Amount: "))

                if amount <= 0:
                    print("Enter Valid Amount!")

                else:
                    cursor.execute("""
                        UPDATE accounts
                        SET balance = balance + %s
                        WHERE account_id = %s
                    """, (amount, account_id))

                    cursor.execute("""
                        UPDATE atm_cash
                        SET total_cash = total_cash + %s
                        WHERE atm_id = 1
                    """, (amount,))

                    cursor.execute("""
                        INSERT INTO transactions
                        (account_id, transaction_type,
                        amount, description)
                        VALUES (%s, 'Deposit', %s, %s)
                    """, (account_id, amount, "Cash Deposit"))

                    conn.commit()

                    print("Deposit Successful!")
                    print("Deposited Amount: Rs.", amount)

            # 4. FUND TRANSFER
            elif choice == "4":

                print("\n========== FUND TRANSFER ==========")

                receiver = input("Enter Receiver Account Number: ")
                amount = float(input("Enter Transfer Amount: "))

                if amount <= 0:
                    print("Enter Valid Amount!")

                else:
                    cursor.execute("""
                        SELECT account_id, balance
                        FROM accounts
                        WHERE account_number = %s
                        AND account_status = 'Active'
                    """, (receiver,))

                    receiver_data = cursor.fetchone()

                    if receiver_data is None:
                        print("Receiver Account Not Found!")

                    elif receiver_data[0] == account_id:
                        print("Cannot Transfer To Same Account!")

                    else:
                        cursor.execute("""
                            SELECT balance FROM accounts
                            WHERE account_id = %s
                            FOR UPDATE
                        """, (account_id,))

                        sender_balance = cursor.fetchone()[0]

                        if amount > sender_balance:
                            print("Insufficient Balance!")

                        else:
                            receiver_id = receiver_data[0]

                            cursor.execute("""
                                UPDATE accounts
                                SET balance = balance - %s
                                WHERE account_id = %s
                            """, (amount, account_id))

                            cursor.execute("""
                                UPDATE accounts
                                SET balance = balance + %s
                                WHERE account_id = %s
                            """, (amount, receiver_id))

                            cursor.execute("""
                                INSERT INTO transactions
                                (account_id, transaction_type,
                                amount, description)
                                VALUES
                                (%s, 'Transfer', %s, %s),
                                (%s, 'Deposit', %s, %s)
                            """, (
                                account_id, amount,
                                "Money Transfer Sent",
                                receiver_id, amount,
                                "Money Transfer Received"
                            ))

                            conn.commit()

                            print("Transfer Successful!")
                            print("Transferred Amount: Rs.", amount)

            # 5. MINI STATEMENT
            elif choice == "5":

                print("\n========== MINI STATEMENT ==========")

                cursor.execute("""
                    SELECT transaction_id, transaction_type,
                    amount, description, transaction_date
                    FROM transactions
                    WHERE account_id = %s
                    ORDER BY transaction_id DESC
                    LIMIT 10
                """, (account_id,))

                records = cursor.fetchall()

                if records:
                    for row in records:
                        print("\nTransaction ID:", row[0])
                        print("Type:", row[1])
                        print("Amount: Rs.", row[2])
                        print("Description:", row[3])
                        print("Date:", row[4])
                        print("--------------------------------")

                else:
                    print("No Transactions Found!")

            # 6. CHANGE PIN
            elif choice == "6":

                print("\n========== CHANGE ATM PIN ==========")

                old_pin = input("Enter Old PIN: ")
                new_pin = input("Enter New PIN: ")

                if not (new_pin.isdigit() and len(new_pin) == 4):
                    print("PIN must contain exactly 4 digits!")

                else:
                    old_hash = hashlib.sha256(
                        old_pin.encode()
                    ).hexdigest()

                    new_hash = hashlib.sha256(
                        new_pin.encode()
                    ).hexdigest()

                    cursor.execute("""
                        SELECT card_id FROM atm_cards
                        WHERE account_id = %s
                        AND pin_hash = %s
                        AND card_status = 'Active'
                    """, (account_id, old_hash))

                    card = cursor.fetchone()

                    if card:
                        cursor.execute("""
                            UPDATE atm_cards
                            SET pin_hash = %s,
                            failed_attempts = 0
                            WHERE card_id = %s
                        """, (new_hash, card[0]))

                        conn.commit()
                        print("PIN Changed Successfully!")

                    else:
                        print("Incorrect Old PIN!")

            # 7. ACCOUNT DETAILS
            elif choice == "7":

                print("\n========== ACCOUNT DETAILS ==========")

                cursor.execute("""
                    SELECT u.full_name, u.mobile,
                    u.email, a.account_number,
                    a.balance, a.account_status
                    FROM users u
                    JOIN accounts a
                    ON u.user_id = a.user_id
                    WHERE a.account_id = %s
                """, (account_id,))

                details = cursor.fetchone()

                if details:
                    print("Name:", details[0])
                    print("Mobile:", details[1])
                    print("Email:", details[2])
                    print("Account Number:", details[3])
                    print("Balance: Rs.", details[4])
                    print("Status:", details[5])

        except ValueError as e:
            conn.rollback()
            print("\nError:", e)

        except Exception as e:
            conn.rollback()
            print("\nSomething Went Wrong:", e)

        finally:
            cursor.close()
            conn.close()

        print("\n------------------------------------")
        input("Press Enter to Continue...")


if __name__ == "__main__":
    print("Please Login Through Main Menu.")