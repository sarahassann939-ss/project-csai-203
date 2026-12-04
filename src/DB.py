import mysql.connector
from config import Config

def get_db_connection():
    connection = mysql.connector.connect(
        host=Config.DB_host,
        user=Config.DB_user,
        password=Config.DB_password,
        database=Config.DB_name
    )
    return connection

def query_all(sql_query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(sql_query, params)
    results = cursor.fetchall()
    cursor.close()
    connection.close()
    return results

def query_one(sql_query, params=None):
    row = query_all(sql_query, params)
    return row[0] if row else None

def execute_query(sql_query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(sql_query, params)
    connection.commit()
    cursor.close()
    connection.close()