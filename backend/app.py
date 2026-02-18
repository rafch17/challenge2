from flask import Flask, request, jsonify
from flask_cors import CORS
import os, uuid, redis
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Permitir CORS desde cualquier origen
CORS(app)


# Redis connection
r = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD"),
    decode_responses=True
)

# ---------- HEALTH ----------
@app.get("/health")
def health():
    try:
        r.ping()
        return jsonify({"status": "ok", "redis": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "error", "redis": "down", "details": str(e)}), 500

# ---------- CREATE TASK ----------
@app.post("/tasks")
def create_task():
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400

        data = request.get_json()
        title = data.get("title")

        if not title or not title.strip():
            return jsonify({"error": "Title is required"}), 400

        task_id = str(uuid.uuid4())

        task = {
            "id": task_id,
            "title": title.strip(),
            "done": "false"
        }

        r.hset(f"task:{task_id}", mapping=task)
        r.sadd("tasks", task_id)

        response = {
            "id": task_id,
            "title": title.strip(),
            "done": False
        }

        return jsonify(response), 201

    except Exception as e:
        return jsonify({"error": "Failed to create task", "details": str(e)}), 500

# ---------- GET TASKS ----------
@app.get("/tasks")
def get_tasks():
    try:
        tasks = []
        task_ids = r.smembers("tasks")

        for task_id in task_ids:
            task = r.hgetall(f"task:{task_id}")
            if task:
                task["done"] = task["done"] == "true"
                tasks.append(task)

        return jsonify(tasks), 200

    except Exception as e:
        return jsonify({"error": "Failed to fetch tasks", "details": str(e)}), 500

# ---------- UPDATE TASK ----------
@app.put("/tasks/<task_id>")
def update_task(task_id):
    try:
        key = f"task:{task_id}"

        if not r.exists(key):
            return jsonify({"error": "Task not found"}), 404

        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400

        data = request.get_json()
        update_data = {}

        if "title" in data:
            if not data["title"] or not data["title"].strip():
                return jsonify({"error": "Title cannot be empty"}), 400
            update_data["title"] = data["title"].strip()

        if "done" in data:
            if not isinstance(data["done"], bool):
                return jsonify({"error": "Done must be boolean"}), 400
            update_data["done"] = str(data["done"]).lower()

        if not update_data:
            return jsonify({"error": "No valid fields to update"}), 400

        r.hset(key, mapping=update_data)

        return jsonify({"message": "Task updated"}), 200

    except Exception as e:
        return jsonify({"error": "Failed to update task", "details": str(e)}), 500

# ---------- DELETE TASK ----------
@app.delete("/tasks/<task_id>")
def delete_task(task_id):
    try:
        key = f"task:{task_id}"

        if not r.exists(key):
            return jsonify({"error": "Task not found"}), 404

        r.delete(key)
        r.srem("tasks", task_id)

        return jsonify({"message": "Task deleted"}), 200

    except Exception as e:
        return jsonify({"error": "Failed to delete task", "details": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 3001)), debug=True)
