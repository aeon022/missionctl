#!/usr/bin/env python3
"""Build <tool>.mcpb (Claude Desktop extension, universal macOS) and server.json for the
official MCP registry from the latest GitHub release. Publishes nothing.

usage: scripts/mcpb.py mailctl [calctl ...]     -> build/mcp/<tool>/
"""
import hashlib, json, os, subprocess, sys, tarfile, tempfile, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = {
    "mailctl": "Read, search and draft Apple Mail from your AI assistant. Local, open source.",
    "calctl": "Read Apple Calendar, find free slots and create events. Local, open source.",
    "taskctl": "Apple Reminders, Google Tasks and Microsoft To Do for your AI assistant.",
}

def run(*cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw).stdout

def tools_of(binary):
    """Ask the server itself which tools it has, so the manifest cannot drift."""
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "pack", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    p = subprocess.Popen([binary, "mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        p.stdin.write("".join(json.dumps(m) + "\n" for m in msgs)); p.stdin.flush()
        for line in p.stdout:
            reply = json.loads(line)
            if reply.get("id") == 2:
                return [{"name": t["name"], "description": t.get("description", "")} for t in reply["result"]["tools"]]
    finally:
        p.kill()
    sys.exit(f"{binary}: no tool list")

def build(tool):
    repo = f"aeon022/{tool}"
    tag = run("gh", "release", "view", "-R", repo, "--json", "tagName", "-q", ".tagName").strip()
    version = tag.lstrip("v")
    out = os.path.join(ROOT, "build", "mcp", tool)
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run("gh", "release", "download", tag, "-R", repo, "-D", tmp, "-p", "*darwin*", "-p", "checksums.txt")
        sums = dict(reversed(l.split()) for l in open(os.path.join(tmp, "checksums.txt")))
        parts = []
        for arch in ("amd64", "arm64"):
            name = f"{tool}_{version}_darwin_{arch}.tar.gz"
            data = open(os.path.join(tmp, name), "rb").read()
            if hashlib.sha256(data).hexdigest() != sums[name]:
                sys.exit(f"{name}: checksum mismatch")
            part = os.path.join(tmp, f"{tool}-{arch}")
            with tarfile.open(os.path.join(tmp, name)) as t, open(part, "wb") as f:
                f.write(t.extractfile(tool).read())
            parts.append(part)
        universal = os.path.join(tmp, tool)
        run("lipo", "-create", "-output", universal, *parts)
        os.chmod(universal, 0o755)
        manifest = {
            "manifest_version": "0.3", "name": tool, "version": version, "description": TEXT[tool],
            "author": {"name": "Gerwin Weiher", "url": "https://missionctl.sh"},
            "homepage": f"https://missionctl.sh/{tool}",
            "repository": {"type": "git", "url": f"https://github.com/{repo}"},
            "license": "MIT",
            "server": {"type": "binary", "entry_point": f"server/{tool}",
                       "mcp_config": {"command": "${__dirname}/server/" + tool, "args": ["mcp"]}},
            "tools": tools_of(universal),
            "compatibility": {"platforms": ["darwin"]},
        }
        bundle = os.path.join(out, f"{tool}.mcpb")
        with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("manifest.json", json.dumps(manifest, indent=2))
            z.write(universal, f"server/{tool}")
    server = {
        "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
        "name": f"io.github.aeon022/{tool}", "title": tool, "description": TEXT[tool], "version": version,
        "repository": {"url": f"https://github.com/{repo}", "source": "github"},
        "packages": [{"registryType": "mcpb",
                      "identifier": f"https://github.com/{repo}/releases/download/{tag}/{tool}.mcpb",
                      "fileSha256": hashlib.sha256(open(bundle, "rb").read()).hexdigest(),
                      "transport": {"type": "stdio"}}],
    }
    assert len(server["description"]) <= 100
    json.dump(server, open(os.path.join(out, "server.json"), "w"), indent=2)
    print(f"{tool} {version}: {len(manifest['tools'])} tools, {os.path.getsize(bundle) // 1024} KB -> {out}")

for t in sys.argv[1:] or sys.exit(__doc__):
    build(t)
