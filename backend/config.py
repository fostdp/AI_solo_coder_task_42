import os
import sqlite3

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'wordcastle-secret-key-2024'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    @staticmethod
    def get_db_path():
        return os.path.join(BASE_DIR, 'wordcastle.db')

    @staticmethod
    def get_connection():
        db_path = Config.get_db_path()
        return sqlite3.connect(db_path)
