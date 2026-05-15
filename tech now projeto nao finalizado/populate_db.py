import sqlite3
import random
from datetime import datetime, timedelta
import os

db_path = os.path.join(os.path.dirname(__file__), '..', 'tech now', 'tech now.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# 1. Inserir Produtos
produtos = [
    ('Notebook Gamer Xtreme', 'Notebook com RTX 4070 e 32GB RAM', 8500.00, 15, 'Laptops'),
    ('Smartphone Ultra Pro', 'Tela OLED 120Hz e câmera 200MP', 4200.00, 30, 'Smartphones'),
    ('Fone Bluetooth Noise Cancelling', 'Fone over-ear com cancelamento ativo', 850.00, 50, 'Acessórios'),
    ('Monitor Ultrawide 34"', 'Monitor IPS 144Hz para produtividade', 2100.00, 10, 'Monitores'),
    ('Teclado Mecânico Wireless', 'Switches Red e iluminação RGB', 450.00, 25, 'Periféricos'),
    ('Mouse Gamer Superlight', 'Sensor 25k e peso menor que 60g', 600.00, 40, 'Periféricos'),
    ('Placa de Vídeo RTX 4060', '8GB GDDR6 DLSS 3', 1800.00, 8, 'Hardware'),
    ('Processador Ryzen 7', '8 cores e 16 threads', 1500.00, 12, 'Hardware'),
    ('Memória RAM 16GB DDR5', '5600MHz RGB', 400.00, 60, 'Hardware'),
    ('SSD NVMe 1TB', 'Leitura 7000MB/s', 550.00, 45, 'Hardware'),
    ('Cadeira Gamer Ergonômica', 'Ajuste 4D e suporte lombar', 1200.00, 5, 'Móveis'),
    ('Webcam 4K', 'Foco automático e microfone estéreo', 750.00, 18, 'Acessórios')
]

for p in produtos:
    cur.execute("SELECT ID FROM produtos WHERE nome_produto = ?", (p[0],))
    if not cur.fetchone():
        cur.execute("INSERT INTO produtos (nome_produto, descricao, preco, quantidade_estoque, categoria) VALUES (?, ?, ?, ?, ?)", p)

# 2. Inserir Clientes
cur.execute("SELECT ID FROM clientes")
clientes_existentes = cur.fetchall()
if not clientes_existentes:
    clientes = [
        ('Carlos Eduardo', '11122233344', 'carlos@email.com', '11999999999', 'Rua A, 123'),
        ('Fernanda Lima', '22233344455', 'fernanda@email.com', '11888888888', 'Rua B, 456')
    ]
    for c in clientes:
        cur.execute("INSERT INTO clientes (nome, cpf, email, telefone, endereco) VALUES (?, ?, ?, ?, ?)", c)

# 3. Inserir Vendas (Dados simulados para o gráfico)
cur.execute("SELECT ID FROM clientes LIMIT 2")
clientes_ids = [row[0] for row in cur.fetchall()]

cur.execute("SELECT COUNT(ID) FROM vendas")
vendas_count = cur.fetchone()[0]

if vendas_count < 5 and clientes_ids:
    for i in range(20):
        cliente_id = random.choice(clientes_ids)
        dias_atras = random.randint(0, 6)
        data = (datetime.now() - timedelta(days=dias_atras)).strftime('%Y-%m-%d %H:%M:%S')
        valor = round(random.uniform(200.0, 8000.0), 2)
        cur.execute("INSERT INTO vendas (id_cliente, data_venda, valor_total) VALUES (?, ?, ?)", (cliente_id, data, valor))

conn.commit()
conn.close()
print("Banco populado com produtos e vendas com sucesso!")
