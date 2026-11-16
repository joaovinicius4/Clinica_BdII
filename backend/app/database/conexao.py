import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def criar_conexao():
    return mysql.connector.connect(
        host=os.environ["BDII_DB_HOST"],
        port=int(os.environ["BDII_DB_PORT"]),
        user=os.environ["BDII_DB_USER"],
        password=os.environ["BDII_DB_PASSWORD"],
        database=os.environ["BDII_DB_NAME"],
    )