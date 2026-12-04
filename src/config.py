import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_only_change')
    DB_host = os.getenv('DB_HOST', 'localhost')
    DB_user = os.getenv('DB_USER', 'root')
    DB_password = os.getenv('DB_PASSWORD', '')
    DB_name = os.getenv('DB_NAME', 'Academic_Planner')