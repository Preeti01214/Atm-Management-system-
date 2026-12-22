from database import get_connection
import hashlib
import getpass


def user_login():

    print("\n========== USER LOGIN ==========")

    card_number = input("Enter ATM Card Number: ")
    pin = input("Enter ATM PIN: ")

    pin_hash = hashlib.sha256(
        pin.encode()
    ).hexdigest()

    conn = get_connection()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            c.card_id,
            c.card_number,
            c.pin_hash,
            c.failed_attempts,
            c.card_status,
            a.account_id,
            a.user_id,
            a.account_number,
            a.balance,
            a.account_status,
            u.full_name
        FROM atm_cards c
        JOIN accounts a ON c.account_id = a.account_id
        JOIN users u ON a.user_id = u.user_id
        WHERE c.card_number = %s
    """, (card_number,))

    user = cursor.fetchone()

    if user is None:

        print("\nInvalid ATM Card Number!")

    elif user[4] == "Blocked":

        print("\nYour ATM Card is Blocked!")

    elif user[9] == "Blocked":

        print("\nYour Bank Account is Blocked!")

    elif user[2] != pin_hash:

        attempts = user[3] + 1

        if attempts >= 3:

            cursor.execute("""
                UPDATE atm_cards
                SET failed_attempts = %s,
                    card_status = 'Blocked'
                WHERE card_id = %s
            """, (attempts, user[0]))

            print("\n3 Wrong PIN Attempts!")
            print("Your ATM Card has been Blocked.")

        else:

            cursor.execute("""
                UPDATE atm_cards
                SET failed_attempts = %s
                WHERE card_id = %s
            """, (attempts, user[0]))

            print("\nIncorrect PIN!")
            print("Attempts Remaining:", 3 - attempts)

        conn.commit()

    else:

        cursor.execute("""
            UPDATE atm_cards
            SET failed_attempts = 0
            WHERE card_id = %s
        """, (user[0],))

        conn.commit()

        print("\nLogin Successful!")
        print("Welcome:", user[10])
        print("Account Number:", user[7])

        account_id = user[5]
        user_id = user[6]
        full_name = user[10]

        cursor.close()
        conn.close()

        from user import user_dashboard

        user_dashboard(account_id, user_id, full_name)
        return

    cursor.close()
    conn.close()


if __name__ == "__main__":
    user_login()