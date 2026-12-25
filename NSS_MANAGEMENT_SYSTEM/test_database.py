from database import get_db_connection

try:
    connection = get_db_connection()

    if connection.is_connected():
        print("SUCCESS! Python is connected to MySQL.")

    connection.close()

except Exception as e:
    print("Connection failed:")
    print(e)