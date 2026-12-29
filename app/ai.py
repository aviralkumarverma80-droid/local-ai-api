
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:1b"

def ask_ollama(question: str) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": f"""
You are a professional AI assistant.

Answer the following question in a clear,
detailed, educational and well-structured way.

Instructions:
1. Give a clear introduction.
2. Explain the concept in detail.
3. Include important points.
4. Provide practical examples.
5. Use simple English.
6. Include advantages and applications when relevant.
7. End with a short conclusion.

Question: {question}

Provide a detailed and informative answer.
""",
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 800
                }
            },
            timeout=180
        )

        response.raise_for_status()
        data = response.json()

        return data["response"].strip()

    except requests.RequestException as error:
        raise RuntimeError(f"Ollama connection failed: {error}")

