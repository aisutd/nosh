"""Read-only dependency checks; never prints connection strings or tokens."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    failures = []

    def check(name, action, remedy):
        try:
            action()
            print(f"PASS {name}", flush=True)
        except Exception:
            # Driver exceptions can contain credentials and connection details.
            failures.append(name)
            print(f"FAIL {name}: {remedy}", flush=True)

    def configuration():
        assert os.environ.get("MONGO_URI") and os.environ.get("SECRET_KEY")

    def mongo():
        import certifi
        from pymongo import MongoClient
        with MongoClient(os.environ["MONGO_URI"], tlsCAFile=certifi.where(),
                         serverSelectionTimeoutMS=10000, connectTimeoutMS=10000) as client:
            client.admin.command("ping")
            # Read one identifier to verify app database permissions, without logging it.
            client.recipecluster.user.find_one({}, {"_id": 1})

    def ollama():
        import httpx
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        response = httpx.get(f"{host}/api/tags", timeout=10)
        response.raise_for_status()
        names = {item["name"].split(":")[0] for item in response.json()["models"]}
        assert {"llama3.2", "gemma2"} <= names

    def detector():
        from ultralytics import YOLO
        import numpy as np
        path = Path(__file__).resolve().parents[1] / "models" / "best (1).pt"
        assert path.is_file()
        YOLO(str(path)).predict(np.zeros((64, 64, 3), dtype=np.uint8), verbose=False)

    def retrieval():
        # Readiness verifies installed artifacts; initialization handles downloads.
        os.environ["HF_HUB_OFFLINE"] = "1"
        from rag.store import client_for, COLLECTION_NAME, embedding_function, validate_collection
        collection = client_for().get_collection(COLLECTION_NAME, embedding_function=embedding_function())
        validate_collection(collection)
        assert collection.count() > 0
        assert collection.query(query_texts=["tomato pasta"], n_results=1)["ids"][0]

    def ocr():
        import easyocr
        easyocr.Reader(["en"], gpu=False, download_enabled=False, verbose=False)

    check("configuration", configuration, "Set MONGO_URI and SECRET_KEY in Backend/.env.")
    check("MongoDB", mongo, "Check team credentials, Atlas network access, and database permissions.")
    check("Ollama models", ollama, "Start Mac Ollama; pull llama3.2 and gemma2; verify NOSH_OLLAMA_HOST connectivity.")
    check("detection weights", detector, "Mount the trained weights at Backend/models/best (1).pt.")
    check("recipe retrieval", retrieval, "Run docker compose run --rm init to build the recipe index.")
    check("OCR models", ocr, "Run docker compose run --rm init to download OCR models.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
