"""Self-check for guard.py in a throwaway repo: python .claude/hooks/test_guard.py"""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); bad = 0
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    repo = os.path.join(tmp, "my repo"); hooks = os.path.join(repo, ".claude", "hooks"); os.makedirs(hooks); shutil.copy(os.path.join(HERE, "guard.py"), hooks)
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True)
    git("init", "-b", "cars"); git("config", "user.email", "t@example.com"); git("config", "user.name", "t")
    def write(name, data):
        p = os.path.join(repo, name); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(data)
    write(".claude/guard-private.txt", b"# words\nSecretName\n"); write("README.md", b"old SecretName\nkeep\n"); git("add", "README.md"); git("commit", "-m", "start")
    def expect(blocked, tool, text, cwd=repo):
        global bad
        key = "command" if tool in ("Bash", "PowerShell") else "file_path"
        r = subprocess.run([sys.executable, os.path.join(hooks, "guard.py")], input=json.dumps({"tool_name": tool, "tool_input": {key: text}, "cwd": cwd}), capture_output=True, text=True)
        ok = r.returncode == (2 if blocked else 0) and "crashed" not in r.stderr and "failed, so" not in r.stderr; bad += not ok
        print("ok  " if ok else "FAIL", "block" if blocked else "allow", tool, repr(text[:70]), "" if ok else (r.returncode, r.stderr))
        return r
    expect(True, "Edit", os.path.join(repo, "src", "a.luau")); expect(True, "Write", "src/new/b.luau"); expect(False, "Edit", os.path.join(repo, "Assets", "City", "src", "a.js")); expect(False, "Write", os.path.join(tmp, "src", "x.py"))
    for c in ("git push", "git push origin cars", "git push -u origin HEAD", "git push origin HEAD:cars", "git status && git log", "git checkout -- README.md", "echo git push origin main", 'cd "%s" && git push origin cars' % repo): expect(False, "Bash", c)
    for c in ("git push origin main", "git push origin cars:main", "git push origin cars main", "git push --all", "git push origin :cars", "git status; git push origin HEAD:refs/heads/main", "cd .. && git push", 'git -C "%s" push origin main' % repo): expect(True, "Bash", c)
    expect(True, "PowerShell", "git add .; if ($?) { git push origin main }")
    def staged(blocked, name, data, command="git commit -m x"):
        write(name, data); git("add", "-f", name); expect(blocked, "Bash", command); git("rm", "-f", "--cached", name); os.remove(os.path.join(repo, name))
    staged(False, "a.txt", b"fine"); staged(False, "a.txt", b"fine", 'git commit -m "fix a; git tag"'); staged(False, "a.txt", b"fine", "git commit --amend --no-edit")
    staged(True, "src/a.luau", b"x"); staged(True, "Assets/Cars/X/Source/a.fbx", b"x"); staged(True, "big.bin", b"\0" * (25 * 2**20 + 1)); staged(False, "big.bin", b"\0" * (25 * 2**20))
    staged(True, "a.txt", b"by secretname"); staged(True, "a.bin", b"\0\1C:/Users/SecretName\0"); staged(True, "SecretName.txt", b"x"); staged(True, "a.txt", b"x", 'git commit -m "for SecretName"')
    staged(True, "a.txt", b"x", "git add . && git commit -m x"); staged(True, "a.txt", b"x", "git commit -am x"); staged(True, "a.txt", b"x", "cd .. && git commit -m x"); staged(False, "a.txt", b"x", 'git -C "%s" commit -F - <<\'E\'\nhello\nE' % repo)
    write("README.md", b"keep\n"); git("add", "README.md"); expect(False, "Bash", "git commit -m 'take the name out'")
    os.remove(os.path.join(repo, ".claude", "guard-private.txt")); r = expect(False, "Bash", "git commit -m x"); bad += "missing" not in r.stdout
    git("switch", "-c", "props"); expect(True, "Edit", "src/a.luau"); expect(False, "Bash", "git push origin props"); expect(True, "Bash", "git push origin cars"); expect(True, "Bash", "git push origin main")
    git("switch", "-c", "other"); expect(False, "Edit", "src/a.luau"); expect(False, "Bash", "git push origin other")
sys.exit("%d FAILED" % bad if bad else print("all ok"))
