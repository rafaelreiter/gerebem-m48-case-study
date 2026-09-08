# views/IA/business/ai_router.py
"""
Roteador de IA do GerenciadorSalaoM48.

Estrategia (RAG leve com memoria local):
    1. procura no banco local (resposta exata);
    2. se nao achar, procura por similaridade (TF-IDF do scikit-learn ou difflib);
    3. se ainda nao achar, gera resposta usando a nuvem (se configurada) com
       fallback para o Ollama local;
    4. grava a nova pergunta/resposta no banco local (memoria que aprende com uso).

Tudo e controlado pelo arquivo ia_config.json, editavel pelo desenvolvedor.
"""

import json
import os
import sqlite3
from difflib import SequenceMatcher
from pathlib import Path

try:
    import requests
except Exception:  # pragma: no cover - depende do venv
    requests = None

ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = ROOT / "ia_config.json"

TABLE_SQL = (
    "CREATE TABLE IF NOT EXISTS perguntas_respostas ("
    "id INTEGER PRIMARY KEY, pergunta TEXT, resposta TEXT, "
    "fonte TEXT, uso INTEGER DEFAULT 1)"
)


def load_config():
    if not CONFIG_PATH.exists():
        return {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def save_config(config):
    with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
        json.dump(config, fh, ensure_ascii=False, indent=2)


def db_path(domain, config):
    base = ROOT / config.get("path", {}).get("banco", "databases/db_files")
    return base / f"perguntas_respostas_{domain}.db"


def _ensure_table(conn):
    cur = conn.cursor()
    cur.execute(TABLE_SQL)
    cols = [r[1] for r in cur.execute("PRAGMA table_info(perguntas_respostas)")]
    for col in ("fonte", "uso"):
        if col not in cols:
            try:
                cur.execute(f"ALTER TABLE perguntas_respostas ADD COLUMN {col}")
            except sqlite3.Error:
                pass
    conn.commit()


def connect(domain, config):
    path = db_path(domain, config)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    _ensure_table(conn)
    return conn


def exact_search(conn, question):
    cur = conn.cursor()
    cur.execute(
        "SELECT resposta FROM perguntas_respostas "
        "WHERE LOWER(pergunta) = LOWER(?) LIMIT 1",
        (question,),
    )
    row = cur.fetchone()
    return row[0] if row else None


def _vectorizer_available():
    try:
        import sklearn.feature_extraction.text  # noqa: F401
        return True
    except Exception:
        return False


def similarity_search(conn, question, threshold):
    cur = conn.cursor()
    cur.execute("SELECT pergunta, resposta FROM perguntas_respostas")
    rows = cur.fetchall()
    if not rows:
        return None, 0.0

    if _vectorizer_available():
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        vectorizer = TfidfVectorizer()
        matrix = vectorizer.fit_transform([r[0] for r in rows])
        qvec = vectorizer.transform([question])
        scores = cosine_similarity(qvec, matrix)[0]
    else:
        scores = [
            SequenceMatcher(None, question.lower(), r[0].lower()).ratio()
            for r in rows
        ]

    best_idx = int(max(range(len(scores)), key=lambda i: scores[i]))
    best_score = float(scores[best_idx])
    if best_score >= threshold:
        return rows[best_idx][1], best_score
    return None, best_score


def query_ollama(question, persona, config):
    if requests is None:
        raise RuntimeError("requests indisponivel no ambiente")
    settings = config.get("path", {}).get("ollama", {})
    base_url = settings.get("base_url", "http://127.0.0.1:11435")
    model = settings.get("model", "qwen2.5-coder:3b")
    messages = [{"role": "user", "content": question}]
    if persona:
        messages.insert(0, {"role": "system", "content": persona})
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": config.get("temperature", 0.7)},
    }
    resp = requests.post(
        f"{base_url}/api/chat", json=payload, timeout=60
    )
    resp.raise_for_status()
    data = resp.json()
    return (data.get("message") or {}).get("content") or None


def query_online(provider, question, persona, config):
    if requests is None:
        raise RuntimeError("requests indisponivel no ambiente")
    settings = (config.get("path", {}).get("nuvem") or {}).get(provider)
    if not settings:
        raise ValueError(f"provedor de nuvem nao configurado: {provider}")
    key = os.environ.get(settings.get("env_key", ""), "")
    if not key:
        raise ValueError(
            f"variavel de ambiente {settings.get('env_key')} nao definida"
        )
    messages = [{"role": "user", "content": question}]
    if persona:
        messages.insert(0, {"role": "system", "content": persona})
    payload = {
        "model": settings["model"],
        "messages": messages,
        "temperature": config.get("temperature", 0.7),
    }
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    resp = requests.post(settings["url"], json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"] or None
    except Exception:
        return None


def _generate(question, persona, config):
    fallback_order = config.get("fallback_order", ["nuvem", "ollama"])
    online_names = set((config.get("path", {}).get("nuvem") or {}).keys())

    for target in fallback_order:
        if target == "nuvem":
            provider = config.get("provider", "ollama")
            if provider in online_names:
                try:
                    answer = query_online(provider, question, persona, config)
                    if answer:
                        return answer, f"nuvem ({provider})"
                except Exception as exc:
                    return None, f"erro nuvem: {exc}"
            continue
        if target == "ollama":
            try:
                answer = query_ollama(question, persona, config)
                if answer:
                    return answer, "ollama local"
            except Exception as exc:
                return None, f"erro ollama: {exc}"
    return None, "nenhum gerador disponivel"


def remember(conn, question, answer, fonte):
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM perguntas_respostas WHERE LOWER(pergunta)=LOWER(?)",
        (question,),
    )
    row = cur.fetchone()
    if row:
        cur.execute(
            "UPDATE perguntas_respostas SET resposta=?, fonte=?, uso=uso+1 WHERE id=?",
            (answer, fonte, row[0]),
        )
    else:
        cur.execute(
            "INSERT INTO perguntas_respostas (pergunta, resposta, fonte, uso) "
            "VALUES (?, ?, ?, 1)",
            (question, answer, fonte),
        )
    conn.commit()


def respond(question, domain="gestao", config=None):
    config = config or load_config()
    conn = connect(domain, config)
    try:
        answer = exact_search(conn, question)
        if answer:
            return answer, "banco local (exata)"

        best, score = similarity_search(
            conn, question, config.get("similarity_threshold", 0.6)
        )
        if best:
            return best, f"banco local (similar, {score:.0%})"

        answer, source = _generate(question, config.get("persona", ""), config)
        if answer:
            remember(conn, question, answer, source)
        return answer, source or "sem resposta"
    finally:
        conn.close()


if __name__ == "__main__":
    q = input("Pergunta: ").strip() or "o que e um salao de beleza"
    ans, src = respond(q, "gestao")
    print(f"[{src}] -> {ans}")