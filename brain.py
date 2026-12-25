"""The brain: a free model that runs on this computer with Ollama. No key, no cloud."""
import json, os, urllib.request
MODEL = os.environ.get("DESK_MODEL", "qwen3.5:9b"); URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")

def ask(system, user, schema=None, temperature=0.2):
    body = {"model": MODEL, "stream": False, "think": False, "options": {"temperature": temperature, "num_ctx": 8192, **({"num_gpu": 0} if os.environ.get("DESK_CPU") else {}), "seed": int(os.environ.get("SEED", 7))},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if schema: body["format"] = schema
    r = urllib.request.Request(URL + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    text = json.load(urllib.request.urlopen(r, timeout=300))["message"]["content"]
    return json.loads(text) if schema else text.strip()
