
import mysql.connector
from mysql.connector import Error

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Karan@123",
        database="smartbiz_ai"
    )

    if connection.is_connected():
        print("================================")
        print("MYSQL CONNECTION SUCCESSFUL!")
        print("================================")

        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()

        print("Connected Database:", result[0])

        cursor.close()
        connection.close()

        print("MySQL Connection Closed.")

except Error as e:
    print("MySQL Connection Failed!")
    print("Error:", e)
