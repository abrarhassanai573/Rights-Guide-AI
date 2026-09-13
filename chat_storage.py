"""SQLite persistence for RightsGuide chat conversations.

Conversations are scoped by an anonymous per-browser session_id so
that different users of the deployed app never see, reopen, or
delete each other's chat history.
"""

from __future__ import annotations

import json
import sqlite3
import time
from collections import OrderedDict
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("rights_guide_chats.sqlite3")


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            chat_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL DEFAULT '',
            title TEXT NOT NULL,
            messages TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        )
        """
    )

    # Migration path for databases created before session_id existed
    # (e.g. the earlier Phase 5/6 test database).
    existing_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(conversations)")
    }
    if "session_id" not in existing_columns:
        connection.execute(
            "ALTER TABLE conversations ADD COLUMN session_id TEXT NOT NULL DEFAULT ''"
        )

    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_conversations_session "
        "ON conversations (session_id)"
    )
    return connection


def load_conversations(session_id: str) -> OrderedDict:
    """Load one session's persisted conversations, oldest-to-newest activity."""

    conversations = OrderedDict()
    connection = _connect()
    try:
        rows = connection.execute(
            """
            SELECT chat_id, title, messages
            FROM conversations
            WHERE messages != '[]' AND session_id = ?
            ORDER BY updated_at ASC
            """,
            (session_id,),
        ).fetchall()
    finally:
        connection.close()

    for chat_id, title, messages_json in rows:
        try:
            messages = json.loads(messages_json)
        except json.JSONDecodeError:
            continue
        if isinstance(messages, list) and messages:
            conversations[chat_id] = {"title": title, "messages": messages}
    return conversations


def save_conversation(chat_id, conversation, session_id: str) -> None:
    """Persist one non-empty conversation and its messages for a session."""

    messages = conversation.get("messages", [])
    if not messages:
        return

    connection = _connect()
    try:
        connection.execute(
            """
            INSERT INTO conversations (chat_id, session_id, title, messages, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET
                title = excluded.title,
                messages = excluded.messages,
                updated_at = excluded.updated_at
            """,
            (
                chat_id,
                session_id,
                conversation.get("title") or "Conversation",
                json.dumps(messages, ensure_ascii=False),
                time.time_ns(),
            ),
        )
        connection.commit()
    finally:
        connection.close()


def delete_conversation(chat_id: str, session_id: str) -> None:
    """Delete one persisted conversation, scoped to its owning session."""

    connection = _connect()
    try:
        connection.execute(
            "DELETE FROM conversations WHERE chat_id = ? AND session_id = ?",
            (chat_id, session_id),
        )
        connection.commit()
    finally:
        connection.close()
