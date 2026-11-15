import os

import mysql.connector
from dotenv import load_dotenv


load_dotenv()

conexao = mysql.connector.connect(
    host=os.environ["BDII_DB_HOST"],
    port=int(os.environ["BDII_DB_PORT"]),
    user=os.environ["BDII_DB_USER"],
    password=os.environ["BDII_DB_PASSWORD"],
    database=os.environ["BDII_DB_NAME"],
)

cursor = conexao.cursor()
cursor.execute("SELECT DATABASE(), @@port, VERSION()")
banco, porta, versao = cursor.fetchone()

print(f"Banco conectado: {banco}")
print(f"Porta: {porta}")
print(f"Versão do MySQL: {versao}")

cursor.close()
conexao.close()