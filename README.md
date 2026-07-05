# AI Code Migrator

Migrates Python source code to Rust or JavaScript using AST analysis + Ollama LLM.

## How It Works

1. **AST Parsing** — incoming Python is parsed with `ast.parse` to extract structural metadata (imports, functions, classes, node counts).
2. **Ollama Prompt** — the original source + AST summary is sent to a local Ollama instance (`codellama` model) with a language-specific instruction prompt.
3. **Diff Generation** — `difflib.unified_diff` produces a side-by-side diff of original vs migrated code.

## API

### `POST /api/migrate`

Multipart form: `file` (`.py` upload), `target_language` (`"rust"` or `"js"`).

Returns:
```json
{
  "original": "...",
  "migrated": "...",
  "diff": "...",
  "ast": {"node_counts": {...}, "imports": [...], "functions": [...], "classes": [...]},
  "language": "rust"
}
```

## Ollama Setup

```bash
# Install Ollama (macOS/Linux)
curl -fsSL https://ollama.ai/install.sh | sh
# Pull the code model
ollama pull codellama
# Ensure it runs on default port 11434
ollama serve
```

## Run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
