from langchain.memory import ConversationBufferMemory

def criar_memoria():
    return ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )
