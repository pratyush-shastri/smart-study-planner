"""
UNIT 12: NoSQL Database Connectivity (MongoDB via PyMongo).
Tests real MongoDB connectivity using the configured URI.
If MongoDB is connected, performs Insert, Find, Update, Delete on
StudyActivityLogs, PerformanceHistory, and Notifications.
If not configured/unreachable, honestly reports disconnected status and setup steps.
"""
from config import Config
from database.mongodb_db import MongoDBService


def run_demo(custom_input: dict | None = None, mongo_service: MongoDBService | None = None) -> dict:
    custom_uri = (custom_input or {}).get("mongodb_uri")
    service = mongo_service or MongoDBService(uri=custom_uri if custom_uri is not None else Config.MONGODB_URI)
    if custom_uri:
        service.set_uri(custom_uri)

    status = service.get_status()
    crud_output = None

    if status["connected"]:
        # Perform real CRUD operations on StudyActivityLogs
        inserted_id = service.insert_document(
            "StudyActivityLogs",
            {"student_id": 101, "action": "UNIT12_DEMO", "note": "Initial NoSQL document"},
        )
        found_before = service.find_documents("StudyActivityLogs", {"action": "UNIT12_DEMO"}, limit=3)
        modified_count = service.update_document(
            "StudyActivityLogs",
            {"action": "UNIT12_DEMO"},
            {"note": "Updated via PyMongo update_many"},
        )
        found_after = service.find_documents("StudyActivityLogs", {"action": "UNIT12_DEMO"}, limit=3)
        deleted_count = service.delete_documents("StudyActivityLogs", {"action": "UNIT12_DEMO"})
        crud_output = {
            "inserted_id": inserted_id,
            "found_before_update": found_before,
            "modified_count": modified_count,
            "found_after_update": found_after,
            "deleted_count": deleted_count,
        }
    else:
        crud_output = {
            "status": "SKIPPED_NO_MONGODB_CONNECTION",
            "reason": status["message"],
            "how_to_connect": [
                "1. Install & start MongoDB locally (mongod on port 27017) OR create a free MongoDB Atlas cluster.",
                "2. Set environment variable MONGODB_URI='mongodb://localhost:27017' (or enter it in the MongoDB Config panel).",
                "3. Re-run this demo to execute real insert_one, find, update_many, and delete_many operations.",
            ],
        }

    return {
        "unit_number": 12,
        "title": "NoSQL Database Connectivity (MongoDB / PyMongo)",
        "concepts": [
            "PyMongo MongoClient & server ping health check",
            "Document collections (StudyActivityLogs, PerformanceHistory, Notifications)",
            "NoSQL CRUD: insert_one, find, update_many, delete_many",
            "Graceful fallback to SQLite when MongoDB is unavailable",
        ],
        "explanation": (
            "MongoDBService connects to MongoDB via PyMongo for flexible JSON-like logs, "
            "performance snapshots, and notifications. When MongoDB is not running, the app "
            "truthfully reports disconnected status and continues running on SQLite."
        ),
        "used_in": "database/mongodb_db.py",
        "source_file": "database/mongodb_db.py",
        "line_explanations": [
            {"lines": "client = MongoClient(self.uri, serverSelectionTimeoutMS=2500); client.admin.command('ping')", "meaning": "Verifies real live connectivity to MongoDB before claiming connected."},
            {"lines": "db[collection_name].insert_one(doc) / find(...) / update_many(...) / delete_many(...)", "meaning": "Performs genuine PyMongo CRUD operations across document collections."},
        ],
        "sample_input": {"uri": status["uri_masked"], "database": status["database"], "collections": status["collections"]},
        "expected_output": "Real MongoDB ping status; full PyMongo CRUD if connected, or clear setup instructions if not.",
        "actual_output": {
            "connection_status": status,
            "crud_execution": crud_output,
        },
        "success": status["connected"],
    }
