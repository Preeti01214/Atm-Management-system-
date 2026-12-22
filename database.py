import mysql.connector

def get_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1214",
            database="atm_management"
        )

        return conn

    except mysql.connector.Error as e:
        print("Database Connection Error:", e)
        return None