import mysql.connector
from datetime import date

# ======================
# CONFIGURAÇÃO
# ======================
DB_CONFIG = {
    "host": "localhost",
    "user": "agenda_app",
    "password": "1234",
    "database": "agenda"
}

# ======================
# CONEXÃO
# ======================
def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

# ======================
# INSERIR SERVIÇO
# ======================
def inserir_servico(d):
    conn = get_conn()
    cur = conn.cursor()

    sql = """
        INSERT INTO servicos
        (data_inicio, hora, local, inquilino, descricao, obs, prioridade, continuo, concluido)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    cur.execute(sql, (
        d["data_inicio"],
        d["hora"],
        d["local"],
        d["inquilino"],
        d["descricao"],
        d.get("obs", ""),
        d["prioridade"],
        d.get("continuo", False),
        False
    ))

    conn.commit()
    cur.close()
    conn.close()

# ======================
# LISTAR POR DATA
# ======================
def listar_por_data(data_iso):
    """
    Retorna:
    - serviços do dia
    - serviços contínuos ativos iniciados antes
    """
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    sql = """
        SELECT *
        FROM servicos
        WHERE concluido = 0
        AND (
            data_inicio = %s
            OR (continuo = 1 AND data_inicio <= %s)
        )
        ORDER BY
            CASE
                WHEN hora = 'Dia todo' THEN 1
                ELSE 0
            END,
            hora
    """

    cur.execute(sql, (data_iso, data_iso))
    dados = cur.fetchall()

    cur.close()
    conn.close()
    return dados

# ======================
# EDITAR SERVIÇO
# ======================
def editar_servico(id_servico, d):
    conn = get_conn()
    cur = conn.cursor()

    sql = """
        UPDATE servicos SET
            data_inicio = %s,
            hora = %s,
            local = %s,
            inquilino = %s,
            descricao = %s,
            obs = %s,
            prioridade = %s,
            continuo = %s
        WHERE id = %s
    """

    cur.execute(sql, (
        d["data_inicio"],
        d["hora"],
        d["local"],
        d["inquilino"],
        d["descricao"],
        d.get("obs", ""),
        d["prioridade"],
        d.get("continuo", False),
        id_servico
    ))

    conn.commit()
    cur.close()
    conn.close()

# ======================
# EXCLUIR SERVIÇO
# ======================
def excluir_servico(id_servico):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("DELETE FROM servicos WHERE id = %s", (id_servico,))
    conn.commit()

    cur.close()
    conn.close()

# ======================
# CONCLUIR SERVIÇO
# ======================
def concluir_servico(id_servico):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "UPDATE servicos SET concluido = 1 WHERE id = %s",
        (id_servico,)
    )

    conn.commit()
    cur.close()
    conn.close()
