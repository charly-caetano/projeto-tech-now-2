from flask import Flask, jsonify, send_from_directory, request
import sqlite3
import os

# Define a pasta atual como a raiz de arquivos estáticos (html, css, js)
app = Flask(__name__, static_folder='.', static_url_path='')

def get_db_connection():
    # Pega o caminho correto do banco de dados na pasta 'tech now'
    db_path = os.path.join(os.path.dirname(__file__), '..', 'tech now', 'tech now.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/login/gerente')
def login_gerente():
    return send_from_directory('.', 'login_gerente.html')

@app.route('/login/cliente')
def login_cliente():
    return send_from_directory('.', 'login_cliente.html')

@app.route('/cadastro/cliente')
def cadastro_cliente():
    return send_from_directory('.', 'cadastro_cliente.html')

@app.route('/area-cliente')
def area_cliente():
    return send_from_directory('.', 'area_cliente.html')

@app.route('/api/metrics')
def get_metrics():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # 1. Faturamento Total
        cur.execute("SELECT SUM(valor_total) as faturamento FROM vendas")
        faturamento_row = cur.fetchone()
        faturamento = faturamento_row['faturamento'] if faturamento_row['faturamento'] else 0
        
        # 2. Ticket Médio
        cur.execute("SELECT AVG(valor_total) as ticket FROM vendas")
        ticket_row = cur.fetchone()
        ticket_medio = ticket_row['ticket'] if ticket_row['ticket'] else 0
        
        # 3. Total de Clientes (Substituindo Taxa de Conversão por Total de Clientes)
        cur.execute("SELECT COUNT(ID) as total_clientes FROM clientes")
        clientes = cur.fetchone()['total_clientes']
        
        # 4. Total de Pedidos/Vendas
        cur.execute("SELECT COUNT(ID) as total_vendas FROM vendas")
        vendas = cur.fetchone()['total_vendas']

        # 5. Dados de Hoje
        cur.execute("SELECT SUM(valor_total) as f_hoje, COUNT(ID) as p_hoje FROM vendas WHERE date(data_venda) = date('now', 'localtime')")
        hoje_row = cur.fetchone()
        faturamento_hoje = hoje_row['f_hoje'] if hoje_row['f_hoje'] else 0
        pedidos_hoje = hoje_row['p_hoje'] if hoje_row['p_hoje'] else 0

        # 6. Dados do Mês
        cur.execute("SELECT SUM(valor_total) as f_mes, COUNT(ID) as p_mes FROM vendas WHERE strftime('%Y-%m', data_venda) = strftime('%Y-%m', 'now', 'localtime')")
        mes_row = cur.fetchone()
        faturamento_mes = mes_row['f_mes'] if mes_row['f_mes'] else 0
        pedidos_mes = mes_row['p_mes'] if mes_row['p_mes'] else 0
        
        # 7. Clientes Novos Hoje e Mês
        cur.execute("SELECT COUNT(ID) as c_hoje FROM clientes WHERE date(data_cadastro) = date('now', 'localtime')")
        clientes_hoje = cur.fetchone()['c_hoje']
        cur.execute("SELECT COUNT(ID) as c_mes FROM clientes WHERE strftime('%Y-%m', data_cadastro) = strftime('%Y-%m', 'now', 'localtime')")
        clientes_mes = cur.fetchone()['c_mes']

        # 8. Mês Anterior para Comparação
        cur.execute("SELECT SUM(valor_total) as f_mes_ant, COUNT(ID) as p_mes_ant FROM vendas WHERE strftime('%Y-%m', data_venda) = strftime('%Y-%m', 'now', '-1 month', 'localtime')")
        mes_ant_row = cur.fetchone()
        faturamento_mes_ant = mes_ant_row['f_mes_ant'] if mes_ant_row['f_mes_ant'] else 0
        pedidos_mes_ant = mes_ant_row['p_mes_ant'] if mes_ant_row['p_mes_ant'] else 0
        
        cur.execute("SELECT COUNT(ID) as c_mes_ant FROM clientes WHERE strftime('%Y-%m', data_cadastro) = strftime('%Y-%m', 'now', '-1 month', 'localtime')")
        clientes_mes_ant = cur.fetchone()['c_mes_ant']
        
        conn.close()
        
        return jsonify({
            'faturamento': faturamento,
            'ticket_medio': ticket_medio,
            'clientes': clientes,
            'pedidos': vendas,
            'faturamento_hoje': faturamento_hoje,
            'faturamento_mes': faturamento_mes,
            'pedidos_hoje': pedidos_hoje,
            'pedidos_mes': pedidos_mes,
            'clientes_hoje': clientes_hoje,
            'clientes_mes': clientes_mes,
            'faturamento_mes_ant': faturamento_mes_ant,
            'pedidos_mes_ant': pedidos_mes_ant,
            'clientes_mes_ant': clientes_mes_ant,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/produtos')
def get_produtos():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT ID, nome_produto, descricao, preco, quantidade_estoque, categoria, ativo FROM produtos LIMIT 20")
        produtos = [dict(row) for row in cur.fetchall()]
        conn.close()
        return jsonify({'status': 'success', 'produtos': produtos})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/chart-vendas')
def get_chart_vendas():
    try:
        dias = request.args.get('dias', '7')
        where_clause = ""
        if dias != 'todos':
            try:
                dias_int = int(dias)
                where_clause = f"WHERE date(data_venda) >= date('now', '-{dias_int} days', 'localtime')"
            except:
                where_clause = "WHERE date(data_venda) >= date('now', '-7 days', 'localtime')"

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(f"""
            SELECT date(data_venda) as dia, SUM(valor_total) as total
            FROM vendas
            {where_clause}
            GROUP BY date(data_venda)
            ORDER BY date(data_venda) ASC
        """)
        vendas = cur.fetchall()
        conn.close()
        
        labels = [row['dia'] for row in vendas]
        data = [row['total'] for row in vendas]
        
        return jsonify({'status': 'success', 'labels': labels, 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/comprar', methods=['POST'])
def comprar_produto():
    try:
        dados = request.get_json()
        produto_id = dados.get('produto_id')
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Buscar produto
        cur.execute("SELECT preco, quantidade_estoque FROM produtos WHERE ID = ?", (produto_id,))
        produto = cur.fetchone()
        
        if not produto:
            return jsonify({'status': 'error', 'message': 'Produto não encontrado.'})
            
        if produto['quantidade_estoque'] <= 0:
            return jsonify({'status': 'error', 'message': 'Estoque esgotado.'})
            
        # Baixar o estoque
        cur.execute("UPDATE produtos SET quantidade_estoque = quantidade_estoque - 1 WHERE ID = ?", (produto_id,))
        
        # Inserir a Venda simulando cliente ID 1
        cur.execute("INSERT INTO vendas (id_cliente, valor_total) VALUES (1, ?)", (produto['preco'],))
        
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Compra registrada com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/produtos/cadastrar', methods=['POST'])
def cadastrar_produto():
    try:
        dados = request.get_json()
        nome = dados.get('nome')
        categoria = dados.get('categoria')
        preco = float(dados.get('preco'))
        estoque = int(dados.get('estoque'))
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO produtos (nome_produto, descricao, preco, quantidade_estoque, categoria) VALUES (?, ?, ?, ?, ?)", 
                    (nome, categoria, preco, estoque, categoria))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Produto cadastrado com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/produtos/editar', methods=['POST'])
def editar_produto():
    try:
        dados = request.get_json()
        pid = dados.get('id')
        nome = dados.get('nome')
        categoria = dados.get('categoria')
        preco = float(dados.get('preco'))
        estoque = int(dados.get('estoque'))
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE produtos 
            SET nome_produto=?, categoria=?, preco=?, quantidade_estoque=?, descricao=? 
            WHERE ID=?
        """, (nome, categoria, preco, estoque, categoria, pid))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Produto atualizado com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/estoque/adicionar', methods=['POST'])
def adicionar_estoque():
    try:
        dados = request.get_json()
        pid = dados.get('id')
        qtd = int(dados.get('quantidade', 0))
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE produtos SET quantidade_estoque = quantidade_estoque + ? WHERE ID = ?", (qtd, pid))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Estoque atualizado com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/estoque/status', methods=['POST'])
def alterar_status_estoque():
    try:
        dados = request.get_json()
        pid = dados.get('id')
        ativo = int(dados.get('ativo', 1))
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE produtos SET ativo = ? WHERE ID = ?", (ativo, pid))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Status alterado com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/minhas-compras')
def minhas_compras():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        # Assumindo cliente 1 para o mock da demonstração
        cur.execute("""
            SELECT ID, data_venda, valor_total 
            FROM vendas 
            WHERE id_cliente = 1 
            ORDER BY data_venda DESC
        """)
        compras = [dict(row) for row in cur.fetchall()]
        conn.close()
        return jsonify({'status': 'success', 'compras': compras})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/clientes')
def get_clientes():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT ID, nome, email, telefone, endereco FROM clientes LIMIT 20")
        clientes = [dict(row) for row in cur.fetchall()]
        conn.close()
        return jsonify({'status': 'success', 'clientes': clientes})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/clientes/editar', methods=['POST'])
def editar_cliente():
    try:
        dados = request.get_json()
        cid = dados.get('id')
        nome = dados.get('nome')
        email = dados.get('email')
        telefone = dados.get('telefone')
        endereco = dados.get('endereco')
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE clientes 
            SET nome=?, email=?, telefone=?, endereco=? 
            WHERE ID=?
        """, (nome, email, telefone, endereco, cid))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Cliente atualizado com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/clientes/<int:cliente_id>/historico')
def historico_cliente(cliente_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT ID, data_venda, valor_total 
            FROM vendas 
            WHERE id_cliente = ? 
            ORDER BY data_venda DESC
        """, (cliente_id,))
        compras = [dict(row) for row in cur.fetchall()]
        conn.close()
        return jsonify({'status': 'success', 'compras': compras})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/clientes/cadastrar', methods=['POST'])
def cadastrar_cliente():
    try:
        dados = request.get_json()
        nome = dados.get('nome')
        cpf = dados.get('cpf')
        email = dados.get('email')
        telefone = dados.get('telefone')
        endereco = dados.get('endereco')
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO clientes (nome, cpf, email, telefone, endereco) VALUES (?, ?, ?, ?, ?)", 
                    (nome, cpf, email, telefone, endereco))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Conta criada com sucesso!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    print("Iniciando o servidor backend em http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
