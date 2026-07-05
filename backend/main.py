import ast
import difflib
import json
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI(title="ai-code-migrator")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "codellama"

LANGUAGE_PROMPTS = {
    "rust": "Translate the following Python code to idiomatic Rust. Preserve logic and add error handling where appropriate.",
    "js": "Translate the following Python code to modern JavaScript (ES2023). Preserve logic and use async/await where appropriate.",
}


def ast_summary(source: str) -> dict:
    tree = ast.parse(source)
    nodes = {}
    for node in ast.walk(tree):
        t = type(node).__name__
        nodes[t] = nodes.get(t, 0) + 1
    imports = [n.names[0].name if isinstance(n, ast.Import) else f"{n.module}" for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    funcs = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    return {"node_counts": nodes, "imports": imports, "functions": funcs, "classes": classes}


def generate_diff(original: str, migrated: str) -> str:
    return "".join(difflib.unified_diff(original.splitlines(keepends=True), migrated.splitlines(keepends=True), fromfile="original.py", tofile=f"migrated"))


@app.post("/api/migrate")
@app.get("/health")
async def health():
    return {"status": "ok", "project": "ai-code-migrator"}


@app.post("/api/migrate")
async def migrate(file: UploadFile = File(...), target_language: str = Form(...)):
    if target_language not in LANGUAGE_PROMPTS:
        raise HTTPException(400, f"Unsupported language. Use one of: {list(LANGUAGE_PROMPTS.keys())}")
    source = (await file.read()).decode()
    try:
        summary = ast_summary(source)
    except SyntaxError as e:
        raise HTTPException(400, f"Invalid Python syntax: {e}")

    prompt = f"{LANGUAGE_PROMPTS[target_language]}\n\n```python\n{source}\n```\n\nAST summary: {json.dumps(summary)}"
    async with httpx.AsyncClient() as client:
        resp = await client.post(OLLAMA_URL, json={"model": MODEL, "prompt": prompt, "stream": False}, timeout=120)
        resp.raise_for_status()
        migrated = resp.json()["response"]

    diff = generate_diff(source, migrated)
    return {"original": source, "migrated": migrated, "diff": diff, "ast": summary, "language": target_language}
