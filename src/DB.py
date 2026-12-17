import mysql.connector
from config import Config

def get_db_connection():
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )
    return connection

def query_all(sql_query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql_query, params)
        results = cursor.fetchall()
    finally:
        cursor.close()
        connection.close()
 

def query_one(sql_query, params=None):
    row = query_all(sql_query, params)
    return row[0] if row else None

def execute_query(sql_query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(sql_query, params)
        connection.commit()
    except Exception as e:
        connection.rollback()
        raise e
    finally:
        cursor.close()
        connection.close()