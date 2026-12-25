import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="ARYA2007",
        database="nss_management"
    )
    
    return connection
    