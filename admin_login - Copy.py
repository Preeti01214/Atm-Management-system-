from database import get_connection
import hashlib



def admin_login():

    print("\n========== ADMIN LOGIN ==========")

    username = input("Enter Admin Username: ")
    password = input("Enter Admin Password: ")

    password_hash = hashlib.sha256(
        password.encode()
    ).hexdigest()

    conn = get_connection()

    if conn is None:
        print("Database Connection Failed!")
        return

    cursor = conn.cursor()

    cursor.execute("""
        SELECT admin_id, username
        FROM admin
        WHERE username = %s AND password = %s
    """, (username, password_hash))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:

        print("\nAdmin Login Successful!")
        print("Welcome:", result[1])

        from admin import admin_dashboard
        admin_dashboard()

    else:
        print("\nInvalid Username or Password!")


if __name__ == "__main__":
    admin_login()