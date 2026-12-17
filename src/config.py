import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-in-production')
    DB_HOST = os.getenv('DB_HOST', 'db')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'academic_planner')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    TESTING = False
    DEBUG = False
    REGISTRATION_OPEN = os.getenv('REGISTRATION_OPEN', 'True').lower() == 'true'

    class DevelopmentConfig(BaseConfig):
        DEBUG = True
    class TestingConfig(BaseConfig):
        TESTING = True
        DB_NAME = os.getenv('TEST_DB_NAME', 'academic_planner_test')
    class ProductionConfig(BaseConfig):
        DEBUG = False
        SECRET_KEY = os.getenv('SECRET_KEY')

    CONFIGS = {
        'development': DevelopmentConfig,
        'testing': TestingConfig,
        'production': ProductionConfig
    }

    Config = DevelopmentConfig 
        