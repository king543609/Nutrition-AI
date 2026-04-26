"""
src/db/mongo_manager.py
========================
MongoDB integration for Nutrition-AI.

Collections:
  • sessions     — tracks each unique browser session
  • chat_logs    — persists every message (user + assistant) with timestamps
  • query_stats  — aggregate query/response latency analytics
"""

import logging
from datetime import datetime, timezone
from typing import List, Dict, Optional

from pymongo import MongoClient, DESCENDING
from pymongo.collection import Collection
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from src.config import config

logger = logging.getLogger(__name__)


class MongoManager:
    """Manages all MongoDB interactions for the Nutrition-AI application."""

    def __init__(self) -> None:
        self.client: Optional[MongoClient] = None
        self.db = None
        self._connect()

    # ──────────────────────────────────────────────────────────────────────
    # Connection
    # ──────────────────────────────────────────────────────────────────────
    def _connect(self) -> None:
        """Establish connection to MongoDB. Fails gracefully if unavailable."""
        try:
            self.client = MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=3000)
            # Ping to confirm connection
            self.client.admin.command("ping")
            self.db = self.client.get_default_database()
            self._ensure_indexes()
            logger.info(f"Connected to MongoDB: {config.MONGO_URI}")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.warning(f"MongoDB unavailable — running without persistence: {e}")
            self.client = None
            self.db = None

    @property
    def is_connected(self) -> bool:
        """Returns True if the database connection is active."""
        return self.client is not None and self.db is not None

    def _ensure_indexes(self) -> None:
        """Create indexes for efficient querying."""
        if self.db is None:
            return
        try:
            # Index session_id on chat_logs for fast history retrieval
            self.db.chat_logs.create_index([("session_id", 1), ("timestamp", DESCENDING)])
            # Index timestamp for stats
            self.db.query_stats.create_index([("timestamp", DESCENDING)])
            logger.info("MongoDB indexes verified.")
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")

    # ──────────────────────────────────────────────────────────────────────
    # Session Management
    # ──────────────────────────────────────────────────────────────────────
    def create_session(self, session_id: str) -> None:
        """Register a new user session."""
        if not self.is_connected:
            return
        try:
            self.db.sessions.update_one(
                {"session_id": session_id},
                {
                    "$setOnInsert": {
                        "session_id": session_id,
                        "created_at": datetime.now(timezone.utc),
                    },
                    "$set": {"last_active": datetime.now(timezone.utc)},
                },
                upsert=True,
            )
        except Exception as e:
            logger.error(f"Error creating session: {e}")

    def update_session_activity(self, session_id: str) -> None:
        """Update the last_active timestamp of a session."""
        if not self.is_connected:
            return
        try:
            self.db.sessions.update_one(
                {"session_id": session_id},
                {"$set": {"last_active": datetime.now(timezone.utc)}},
            )
        except Exception as e:
            logger.error(f"Error updating session activity: {e}")

    # ──────────────────────────────────────────────────────────────────────
    # Chat History
    # ──────────────────────────────────────────────────────────────────────
    def save_message(self, session_id: str, role: str, content: str) -> None:
        """
        Persist a single chat message to the database.

        Args:
            session_id: Unique identifier for the user session.
            role: 'user' or 'assistant'.
            content: The message text.
        """
        if not self.is_connected:
            return
        try:
            self.db.chat_logs.insert_one(
                {
                    "session_id": session_id,
                    "role": role,
                    "content": content,
                    "timestamp": datetime.now(timezone.utc),
                }
            )
        except Exception as e:
            logger.error(f"Error saving message: {e}")

    def load_chat_history(self, session_id: str) -> List[Dict]:
        """
        Retrieves the full chat history for a session, ordered chronologically.

        Returns list of {"role": ..., "content": ...} dicts compatible with
        Streamlit's st.session_state.chat_history format.
        """
        if self.db is None:
            return []
        try:
            docs = self.db.chat_logs.find(
                {"session_id": session_id},
                {"_id": 0, "role": 1, "content": 1},
            ).sort("timestamp", 1)
            return [{"role": d["role"], "content": d["content"]} for d in docs]
        except Exception as e:
            logger.error(f"Error loading chat history: {e}")
            return []

    def clear_chat_history(self, session_id: str) -> int:
        """Deletes all chat messages for a session. Returns count of deleted docs."""
        if self.db is None:
            return 0
        try:
            result = self.db.chat_logs.delete_many({"session_id": session_id})
            logger.info(f"Cleared {result.deleted_count} messages for session {session_id}")
            return result.deleted_count
        except Exception as e:
            logger.error(f"Error clearing chat history: {e}")
            return 0

    # ──────────────────────────────────────────────────────────────────────
    # Query Analytics
    # ──────────────────────────────────────────────────────────────────────
    def log_query_stat(
        self,
        session_id: str,
        question: str,
        answer_length: int,
        duration_ms: float,
        is_audio: bool = False,
    ) -> None:
        """
        Records performance/analytics data for each AI query.

        Args:
            session_id:    Session that made the query.
            question:      The user's original question.
            answer_length: Character count of the AI answer.
            duration_ms:   Time taken to generate the response in milliseconds.
            is_audio:      Whether the query came from voice input.
        """
        if not self.is_connected:
            return
        try:
            self.db.query_stats.insert_one(
                {
                    "session_id": session_id,
                    "question_preview": question[:120],  # store first 120 chars only
                    "answer_length": answer_length,
                    "duration_ms": round(duration_ms, 2),
                    "is_audio": is_audio,
                    "timestamp": datetime.now(timezone.utc),
                }
            )
        except Exception as e:
            logger.error(f"Error logging query stat: {e}")

    def get_total_queries(self) -> int:
        """Returns total number of queries across all sessions."""
        if self.db is None:
            return 0
        try:
            return self.db.query_stats.count_documents({})
        except Exception as e:
            logger.error(f"Error fetching total queries: {e}")
            return 0


# ── Singleton instance ────────────────────────────────────────────────────────
mongo = MongoManager()
