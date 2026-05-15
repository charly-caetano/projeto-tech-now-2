import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '..', 'tech now', 'tech now.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("DELETE FROM produtos")
cur.execute("DELETE FROM vendas")
cur.execute("DELETE FROM itens_venda")
conn.commit()
conn.close()
print("Banco de dados limpo. Pronto para novos cadastros reais!")
