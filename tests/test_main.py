import pytest
from httpx import AsyncClient, ASGITransport
import sys
sys.path.insert(0, "backend")
from main import app, ast_summary, generate_diff


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ast_summary():
    code = "import os\nimport json\n\ndef hello(name):\n    return f'hi {name}'\n\nclass Foo:\n    pass\n"
    s = ast_summary(code)
    assert "FunctionDef" in s["node_counts"]
    assert "ClassDef" in s["node_counts"]
    assert "os" in s["imports"]
    assert "hello" in s["functions"]
    assert "Foo" in s["classes"]


def test_diff():
    o = "print('hello')"
    m = 'puts "hello"'
    d = generate_diff(o, m)
    assert "original.py" in d
    assert "migrated" in d
