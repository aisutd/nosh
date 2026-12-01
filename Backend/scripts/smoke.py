"""Opt-in live API smoke test. Creates and removes only its own test account.

Run inside the backend container with `python scripts/smoke.py`.
Scans use synthetic fixtures: this tests execution, not detection accuracy.
Shared recipe sources saved by the normal API are deliberately not deleted.
"""
import os
import secrets
import tempfile
from pathlib import Path
from uuid import uuid4

import certifi
import cv2
import httpx
import numpy as np
from pymongo import MongoClient


def main():
    marker = "docker-check-" + uuid4().hex
    email = marker + "@example.com"
    password = secrets.token_urlsafe(24)
    database = MongoClient(os.environ["MONGO_URI"], tlsCAFile=certifi.where(),
                           serverSelectionTimeoutMS=10000).recipecluster
    api = httpx.Client(base_url=os.environ.get("NOSH_TEST_API", "http://localhost:8000"), timeout=600)
    passed = []

    def request(method, path, **kwargs):
        response = api.request(method, path, **kwargs)
        if response.is_error:
            raise RuntimeError(f"{method} {path}: HTTP {response.status_code}")
        return response.json()

    def ok(name):
        passed.append(name)
        print(f"PASS {name}", flush=True)

    try:
        request("POST", "/register", json={"username": marker, "email": email, "password": password})
        token = request("POST", "/token", data={"username": email, "password": password})["access_token"]
        api.headers["Authorization"] = "Bearer " + token
        assert request("GET", "/me")["email"] == email
        ok("registration and sign-in")
        frame = np.full((240, 320, 3), 255, dtype=np.uint8)
        cv2.putText(frame, "tomato", (30, 120), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
        encoded, image = cv2.imencode(".png", frame)
        assert encoded
        result = request("POST", "/scan", files={"image": ("fixture.png", image.tobytes(), "image/png")})
        assert isinstance(result["ingredients"], list)
        ok("image scan with synthetic OCR fixture")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.mp4"
            writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 5, (320, 240))
            assert writer.isOpened()
            for _ in range(5):
                writer.write(frame)
            writer.release()
            result = request("POST", "/scan-video", files={"video": (path.name, path.read_bytes(), "video/mp4")})
            assert isinstance(result["ingredients"], list)
        ok("video scan with synthetic fixture")
        pantry = ["pasta", "tomato", "garlic", "onion", "basil", "parmesan cheese", "butter", "milk", "egg"]
        for name in pantry:
            request("POST", "/ingredients/add", params={"ingredient": name})
        options = request("POST", "/recipes/options", json={"ingredients": pantry})
        assert options["recipes"], "No recipes returned for test pantry"
        recipe = options["recipes"][0]
        ok("recipe retrieval")
        request("POST", "/recipes/save/" + recipe["id"], json={"ingredients": pantry})
        assert any(item["id"] == recipe["id"] for item in request("GET", "/recipes/saved"))
        request("GET", "/recipes/" + recipe["id"])
        ok("save and open recipe")
        generated = request("POST", "/recipes/saved-generate/" + recipe["id"], params={"servings": 2})["result"]
        assert generated["status"] == "ok", "Recipe generation did not produce a usable recipe"
        text = generated["recipe"]
        ok("recipe instructions and serving selection")
        turn = request("POST", "/voice/turn", json={"message": "start cooking", "recipe": text})
        assert turn["step"] == 0
        answer = request("POST", "/voice/turn", json={"message": "What should I do first?", "recipe": text})
        assert answer["answer"] and "could not verify" not in answer["answer"].lower()
        ok("voice navigation and cooking question (text transcript)")
        request("PUT", "/inventory", json={"name": "tomato", "quantity": 5, "unit": "count"})
        request("POST", "/inventory/consume", json={"ingredients": ["2 tomatoes"]})
        items = request("GET", "/inventory")
        assert next(item for item in items if item["name"] == "tomato")["quantity"] == 3
        ok("mark cooked and inventory deduction")
        return 0
    except Exception as exc:
        # Never dump response bodies, headers, connection strings, or login data.
        print(f"FAIL live smoke after {len(passed)} checks ({type(exc).__name__})", flush=True)
        return 1
    finally:
        try:
            account = database.user.find_one({"email": email, "username": marker}, {"_id": 1})
            if account:
                database.inventory.delete_many({"user_id": account["_id"]})
                database.user.delete_one({"_id": account["_id"], "email": email, "username": marker})
                print("Removed this run's test account and inventory; shared recipes preserved.", flush=True)
        except Exception:
            print("Test account cleanup could not reach MongoDB; remove only username " + marker, flush=True)
        api.close()
        database.client.close()


if __name__ == "__main__":
    raise SystemExit(main())
