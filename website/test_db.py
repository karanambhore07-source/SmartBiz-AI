import mysql.connector
from db_config import DB_CONFIG

try:
    connection = mysql.connector.connect(**DB_CONFIG)

    if connection.is_connected():
        print("MySQL Connection Successful!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()
        print("Connected Database:", result[0])

        cursor.close()
        connection.close()

except mysql.connector.Error as error:
    print("MySQL Connection Failed!")
    print("Error:", error)