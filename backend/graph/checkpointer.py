
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

from database.connection import DATABASE_PATH


# Open a persistent SQLite connection for LangGraph.
connection = sqlite3.connect(
    str(DATABASE_PATH),
    check_same_thread=False,
    timeout=30,
)

# Initialize the LangGraph checkpointer.
checkpointer = SqliteSaver(connection)

# Create LangGraph's checkpoint tables if they don't exist.
checkpointer.setup()


def delete_thread(thread_id: str) -> None:
    """Remove all LangGraph checkpoints for a chat thread."""
    checkpointer.conn.execute("DELETE FROM checkpoints WHERE thread_id = ?", (thread_id,))
    checkpointer.conn.execute("DELETE FROM writes WHERE thread_id = ?", (thread_id,))
    checkpointer.conn.commit()
