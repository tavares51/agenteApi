import sqlite3
import datetime as dt
import json
from langchain.memory import ConversationBufferMemory
from langchain.schema import messages_from_dict, messages_to_dict

DB_PATH = "chat_memory.db"  # Caminho para o banco de dados
TABLE_NAME = "chat_memories"  # Nome da tabela no SQLite

# Função para inicializar o banco de dados e criar a tabela
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            user_id TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Inicializa o banco ao carregar o módulo
init_db()

# Função para carregar a memória do usuário
async def load_memory(user_id: str) -> ConversationBufferMemory:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(f"SELECT payload FROM {TABLE_NAME} WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()

    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    if row:
        payload = row[0]
        try:
            messages_data = json.loads(payload)  # Agora é uma lista de mensagens (dicionários)
            messages = messages_from_dict(messages_data)
            memory.chat_memory.messages = messages
        except (json.JSONDecodeError, TypeError):
            print(f"[AVISO] Histórico inválido para usuário {user_id}. Memória resetada.")

    return memory

# Função para salvar a memória do usuário
async def save_memory(user_id: str, mem: ConversationBufferMemory):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    messages_list = messages_to_dict(mem.chat_memory.messages)  # Serializar como lista de dicionários
    payload = json.dumps(messages_list, ensure_ascii=False)
    updated_at = dt.datetime.utcnow().isoformat()

    cursor.execute(f"""
        INSERT INTO {TABLE_NAME} (user_id, payload, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            payload = excluded.payload,
            updated_at = excluded.updated_at
    """, (user_id, payload, updated_at))
    conn.commit()
    conn.close()
