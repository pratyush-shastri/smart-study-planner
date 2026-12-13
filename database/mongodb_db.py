"""
MongoDB Service implementing Unit 12: NoSQL Database Connectivity via PyMongo.
Manages StudyActivityLogs, PerformanceHistory, and Notifications collections.

Honesty rule: Never fabricates a successful connection when MongoDB is
unconfigured or unreachable. Returns clear connection status and setup guidance.
"""
from datetime import datetime
from typing import Any

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import Config


class MongoDBService:
    """PyMongo client wrapper for optional NoSQL logging and history."""

    COLLECTIONS = ("StudyActivityLogs", "PerformanceHistory", "Notifications")

    def __init__(self, uri: str | None = None, db_name: str | None = None):
        self.uri = (uri if uri is not None else Config.MONGODB_URI).strip()
        self.db_name = db_name or Config.MONGODB_DB_NAME
        self._client: MongoClient | None = None
        self._db = None

    def set_uri(self, uri: str, db_name: str | None = None) -> None:
        self.close()
        self.uri = uri.strip()
        if db_name:
            self.db_name = db_name.strip()

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
            self._db = None

    def get_status(self) -> dict[str, Any]:
        """Test actual MongoDB connectivity via ping command."""
        if not self.uri:
            return {
                "configured": False,
                "connected": False,
                "uri_masked": "(not configured)",
                "database": self.db_name,
                "collections": list(self.COLLECTIONS),
                "message": (
                    "MongoDB URI is not configured. SQLite is active as the primary working database. "
                    "Set MONGODB_URI or enter a MongoDB connection URI (e.g., mongodb://localhost:27017) to connect."
                ),
            }
        try:
            client = MongoClient(self.uri, serverSelectionTimeoutMS=2500)
            client.admin.command("ping")
            db = client[self.db_name]
            existing_cols = db.list_collection_names()
            self._client = client
            self._db = db
            return {
                "configured": True,
                "connected": True,
                "uri_masked": self._mask_uri(self.uri),
                "database": self.db_name,
                "collections": existing_cols or list(self.COLLECTIONS),
                "message": f"Connected to MongoDB database '{self.db_name}'.",
            }
        except PyMongoError as exc:
            self.close()
            return {
                "configured": True,
                "connected": False,
                "uri_masked": self._mask_uri(self.uri),
                "database": self.db_name,
                "collections": list(self.COLLECTIONS),
                "message": f"MongoDB connection failed: {exc}",
            }

    @staticmethod
    def _mask_uri(uri: str) -> str:
        if "@" in uri and "://" in uri:
            prefix, rest = uri.split("://", 1)
            _, host_part = rest.split("@", 1)
            return f"{prefix}://***:***@{host_part}"
        return uri

    def _require_db(self):
        status = self.get_status()
        if not status["connected"] or self._db is None:
            raise ConnectionError(status["message"])
        return self._db

    def insert_document(self, collection_name: str, document: dict[str, Any]) -> str:
        if collection_name not in self.COLLECTIONS:
            raise ValueError(f"Unsupported collection: {collection_name}")
        db = self._require_db()
        doc = dict(document)
        doc.setdefault("timestamp", datetime.utcnow().isoformat())
        res = db[collection_name].insert_one(doc)
        return str(res.inserted_id)

    def find_documents(
        self, collection_name: str, query: dict[str, Any] | None = None, limit: int = 20
    ) -> list[dict[str, Any]]:
        if collection_name not in self.COLLECTIONS:
            raise ValueError(f"Unsupported collection: {collection_name}")
        db = self._require_db()
        cursor = db[collection_name].find(query or {}).sort("_id", -1).limit(int(limit))
        results = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            results.append(doc)
        return results

    def update_document(
        self, collection_name: str, filter_query: dict[str, Any], update_fields: dict[str, Any]
    ) -> int:
        if collection_name not in self.COLLECTIONS:
            raise ValueError(f"Unsupported collection: {collection_name}")
        db = self._require_db()
        res = db[collection_name].update_many(filter_query, {"$set": update_fields})
        return int(res.modified_count)

    def delete_documents(self, collection_name: str, filter_query: dict[str, Any]) -> int:
        if collection_name not in self.COLLECTIONS:
            raise ValueError(f"Unsupported collection: {collection_name}")
        db = self._require_db()
        res = db[collection_name].delete_many(filter_query)
        return int(res.deleted_count)
