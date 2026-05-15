import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '..', 'tech now', 'tech now.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

produtos = [
    ('Notebook Gamer Legion 5i', 'Laptops', 8500.00, 15),
    ('Smartphone Galaxy S23 Ultra', 'Smartphones', 6500.00, 22),
    ('Placa de Vídeo RTX 4070 Ti', 'Hardware', 5200.00, 8),
    ('Processador AMD Ryzen 7 7800X3D', 'Hardware', 2800.00, 12),
    ('Monitor Ultrawide LG 34"', 'Monitores', 2100.00, 10),
    ('Teclado Mecânico Keychron K2', 'Periféricos', 650.00, 30),
    ('Mouse Logitech MX Master 3S', 'Periféricos', 550.00, 25),
    ('Headset Bluetooth Sony WH-1000XM5', 'Acessórios', 2200.00, 14),
    ('SSD NVMe Samsung 990 Pro 2TB', 'Hardware', 1300.00, 40),
    ('Cadeira Gamer Noblechairs Epic', 'Acessórios', 3200.00, 5)
]

for p in produtos:
    cur.execute(
        "INSERT INTO produtos (nome_produto, descricao, preco, quantidade_estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (p[0], p[1], p[2], p[3], p[1])
    )

conn.commit()
conn.close()
print("10 produtos premium inseridos com sucesso!")
