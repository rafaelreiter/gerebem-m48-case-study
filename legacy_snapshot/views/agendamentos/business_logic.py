import sqlite3
import os

# Caminhos para os bancos de dados
agendamentos_db_path = os.path.join('databases', 'db_files', 'agendamentos.db')
profissionais_db_path = os.path.join('databases', 'db_files', 'profissionais.db')

def criar_tabela_agendamentos():
    # Cria a tabela de agendamentos no banco de dados, se não existir
    os.makedirs(os.path.dirname(agendamentos_db_path), exist_ok=True)
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Agendamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                servico TEXT NOT NULL,
                profissional TEXT NOT NULL,
                horario TEXT NOT NULL,
                cliente TEXT NOT NULL,
                observacao TEXT,
                valor REAL,  -- Coluna para armazenar o valor do serviço
                status TEXT DEFAULT 'Pendente',
                cliente_id INTEGER  -- Coluna para armazenar o ID do cliente
            )
        ''')
        conn.commit()
    except sqlite3.Error as e:
        print(f"Erro ao criar tabela de agendamentos: {e}")
    finally:
        if conn:
            conn.close()

def criar_tabela_profissionais():
    # Cria a tabela de profissionais no banco de dados, se não existir
    os.makedirs(os.path.dirname(profissionais_db_path), exist_ok=True)
    conn = None
    try:
        conn = sqlite3.connect(profissionais_db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Profissionais (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                servico TEXT NOT NULL,
                data TEXT NOT NULL,
                horarios TEXT NOT NULL,
                status TEXT DEFAULT 'Disponível',
                observacao TEXT
            )
        ''')
        conn.commit()
    except sqlite3.Error as e:
        print(f"Erro ao criar tabela de profissionais: {e}")
    finally:
        if conn:
            conn.close()

def inicializar_banco_de_dados():
    # Inicializa os bancos de dados criando as tabelas, se necessário
    criar_tabela_agendamentos()
    criar_tabela_profissionais()

def get_servicos_disponiveis(data_selecionada):
    # Retorna a lista de serviços disponíveis para uma data específica
    servicos = []
    conn = None
    try:
        conn = sqlite3.connect(profissionais_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT DISTINCT servico 
            FROM Profissionais 
            WHERE instr(data, ?) > 0
        """, (data_selecionada, ))
        servicos = [row[0] for row in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"Erro ao obter serviços disponíveis: {e}")
    finally:
        if conn:
            conn.close()
    return servicos

def get_profissionais_disponiveis(data_selecionada, servico_selecionado):
    # Retorna a lista de profissionais disponíveis para uma data e serviço específicos
    profissionais = []
    conn = None
    try:
        conn = sqlite3.connect(profissionais_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT nome 
            FROM Profissionais 
            WHERE instr(data, ?) > 0 AND servico = ?
        """, (data_selecionada, servico_selecionado))
        profissionais = [row[0] for row in cursor.fetchall()]
    except sqlite3.Error as e:
        print(f"Erro ao obter profissionais disponíveis: {e}")
    finally:
        if conn:
            conn.close()
    return profissionais

def get_horarios_disponiveis(data_selecionada, servico_selecionado, profissional):
    # Retorna a lista de horários disponíveis para uma data, serviço e profissional específicos
    horarios_disponiveis = []
    conn = None
    try:
        conn = sqlite3.connect(profissionais_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT horarios 
            FROM Profissionais 
            WHERE instr(data, ?) > 0 AND servico = ? AND nome = ?
        """, (data_selecionada, servico_selecionado, profissional))
        result = cursor.fetchone()
        if result:
            todos_horarios = result[0].split(', ')
            horarios_ocupados = get_horarios_ocupados(data_selecionada,
                                                      servico_selecionado,
                                                      profissional)
            horarios_disponiveis = [
                horario for horario in todos_horarios
                if horario not in horarios_ocupados
            ]
    except sqlite3.Error as e:
        print(f"Erro ao obter horários disponíveis: {e}")
    finally:
        if conn:
            conn.close()
    return horarios_disponiveis

def get_horarios_ocupados(data_selecionada, servico_selecionado, profissional):
    # Retorna a lista de horários ocupados para uma data, serviço e profissional específicos
    horarios_ocupados = []
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT horario 
            FROM Agendamentos 
            WHERE data = ? AND servico = ? AND profissional = ?
            AND status != 'Cancelado'
        """, (data_selecionada, servico_selecionado, profissional))
        resultados = cursor.fetchall()
        for row in resultados:
            horarios_ocupados.extend(row[0].split(', '))
    except sqlite3.Error as e:
        print(f"Erro ao obter horários ocupados: {e}")
    finally:
        if conn:
            conn.close()
    return horarios_ocupados

def adicionar_agendamento(data, servico, profissional, horario, cliente,
                          observacao, cliente_id):
    # Adiciona um novo agendamento ao banco de dados
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO Agendamentos (data, servico, profissional, horario, cliente, observacao, cliente_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            -- O valor será implementado posteriormente, por enquanto insira NULL.
        """, (data, servico, profissional, horario, cliente, observacao, cliente_id))
        conn.commit()
        atualizar_horarios_profissionais(data,
                                         servico,
                                         profissional,
                                         horario,
                                         operacao="agendar")
    except sqlite3.Error as e:
        print(f"Erro ao adicionar agendamento: {e}")
    finally:
        if conn:
            conn.close()

def atualizar_agendamento(agendamento_id, data, servico, profissional, horario,
                          cliente, observacao, cliente_id):
    # Atualiza um agendamento existente no banco de dados
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()

        # Primeiro, recuperar o horário antigo para liberar no banco de dados de profissionais
        cursor.execute(
            "SELECT data, servico, profissional, horario FROM Agendamentos WHERE id = ?",
            (agendamento_id, ))
        agendamento_antigo = cursor.fetchone()

        if agendamento_antigo:
            liberar_horarios_profissionais(agendamento_antigo[0],
                                           agendamento_antigo[1],
                                           agendamento_antigo[2],
                                           agendamento_antigo[3])

        # Atualizar o agendamento com novos dados
        cursor.execute(
            """
            UPDATE Agendamentos
            SET data = ?, servico = ?, profissional = ?, horario = ?, cliente = ?, observacao = ?, cliente_id = ?
            WHERE id = ?
            -- O valor será atualizado futuramente.
        """, (data, servico, profissional, horario, cliente, observacao, cliente_id, agendamento_id))
        conn.commit()

        # Atualizar os horários dos profissionais para refletir o novo agendamento
        atualizar_horarios_profissionais(data,
                                         servico,
                                         profissional,
                                         horario,
                                         operacao="agendar")
    except sqlite3.Error as e:
        print(f"Erro ao atualizar agendamento: {e}")
    finally:
        if conn:
            conn.close()

def atualizar_horarios_profissionais(data, servico, profissional, horario,
                                     operacao):
    # Atualiza os horários dos profissionais no banco de dados
    conn = None
    try:
        conn = sqlite3.connect(profissionais_db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT horarios FROM Profissionais
            WHERE instr(data, ?) > 0 AND servico = ? AND nome = ?
        """, (data, servico, profissional))
        result = cursor.fetchone()

        if result:
            horarios = result[0].split(', ')
            if operacao == "agendar":
                horarios = [
                    h for h in horarios if h not in horario.split(', ')
                ]
            elif operacao == "liberar":
                horarios.extend(horario.split(', '))

            # Atualizar os horários no banco de dados de profissionais
            novos_horarios = ', '.join(sorted(set(horarios)))
            cursor.execute(
                """
                UPDATE Profissionais
                SET horarios = ?
                WHERE instr(data, ?) > 0 AND servico = ? AND nome = ?
            """, (novos_horarios, data, servico, profissional))
            conn.commit()

    except sqlite3.Error as e:
        print(f"Erro ao atualizar horários de profissionais: {e}")
    finally:
        if conn:
            conn.close()

def liberar_horarios_profissionais(data, servico, profissional, horario):
    # Reutiliza a função `atualizar_horarios_profissionais` para liberar horários
    atualizar_horarios_profissionais(data,
                                     servico,
                                     profissional,
                                     horario,
                                     operacao="liberar")

def cancelar_agendamento(agendamento_id):
    # Cancela um agendamento, liberando os horários correspondentes
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()

        # Recuperar as informações do agendamento antes de cancelar
        cursor.execute(
            "SELECT data, servico, profissional, horario FROM Agendamentos WHERE id = ?",
            (agendamento_id, ))
        agendamento = cursor.fetchone()

        if agendamento:
            # Atualizar o banco de dados de profissionais para liberar os horários
            liberar_horarios_profissionais(agendamento[0], agendamento[1],
                                           agendamento[2], agendamento[3])

            # Marcar o agendamento como cancelado
            cursor.execute(
                "UPDATE Agendamentos SET status = 'Cancelado' WHERE id = ?",
                (agendamento_id, ))
            conn.commit()

    except sqlite3.Error as e:
        print(f"Erro ao cancelar agendamento: {e}")
    finally:
        if conn:
            conn.close()

def update_status(agendamento_id, status):
    # Atualiza o status de um agendamento (Ex: Concluído, Cancelado)
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE Agendamentos
            SET status = ?
            WHERE id = ?
        """, (status, agendamento_id))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Erro ao atualizar status do agendamento: {e}")
    finally:
        if conn:
            conn.close()

def get_agendamentos():
    # Retorna a lista de agendamentos existentes
    agendamentos = []
    conn = None
    try:
        conn = sqlite3.connect(agendamentos_db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, data, servico, profissional, horario, cliente, observacao, valor, status, cliente_id
            FROM Agendamentos
        """)
        agendamentos = cursor.fetchall()

        if not agendamentos:
            print("Nenhum agendamento encontrado.")
    except sqlite3.Error as e:
        print(f"Erro ao obter agendamentos: {e}")
    finally:
        if conn:
            conn.close()
    return agendamentos

# Inicialize o banco de dados na inicialização do programa
inicializar_banco_de_dados()
