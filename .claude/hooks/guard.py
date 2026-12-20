"""Claude Code PreToolUse hook for the `cars` and `props` branches (factory branches). Exit 2 blocks the call and tells Claude why.
Blocks: edits to src/, pushes to other branches, and commits with src/, Source/, files over 25 MB or a private word.
Private words: .claude/guard-private.txt, one per line, never committed. Test: python .claude/hooks/test_guard.py
shortcut: reads the command text, so it stops slips, not a script that runs git by itself; add a git pre-push hook if that happens."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRANCHES, MAX_MB = ("cars", "props"), 25
ARG = r"""(?:"[^"]*"|'[^']*'|[^\s;&|"']+)"""
GIT = re.compile(r"(?:^|[;&|\n({])\s*(?:&\s*)?git(?:\.exe)?((?:\s+(?:-[Cc]\s+%s|--?[\w-]+(?:=%s)?))*)\s+(add|mv|rm|commit|push|switch|checkout)\b((?:[ \t]+%s)*)" % (ARG, ARG, ARG))
MOVES = re.compile(r"(?:^|[;&|\n({])\s*(?:cd|pushd|chdir|sl|Set-Location|Push-Location)\b", re.I)

def stop(why): sys.exit("Guard hook (.claude/hooks/guard.py): " + why)
def git(where, *args):
    r = subprocess.run(["git", "-C", where, *args], capture_output=True)
    if r.returncode: stop("git %s failed, so the check could not run: %s" % (args[0], r.stderr.decode(errors="replace").strip()))
    return r.stdout
def words(text): return [w.strip("\"'") for w in re.findall(ARG, text)]
def branch(where): return git(where, "branch", "--show-current").decode().strip()

def edit(path, cwd):
    path = os.path.realpath(os.path.join(cwd, path)); top = os.path.dirname(path)
    while not os.path.exists(os.path.join(top, ".git")):
        if os.path.dirname(top) == top: return
        top = os.path.dirname(top)
    common = lambda d: os.path.normcase(git(d, "rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip())
    if os.path.relpath(path, top).lower().split(os.sep)[0] == "src" and common(top) == common(ROOT):
        stop("src/ is gameplay code and is not changed from the factory branches (cars, props).")

def push(args, where, moved):
    flags = [a for a in args if a.startswith("-")]; refs = [a for a in args if not a.startswith("-")][1:]
    here = branch(where) if not moved else branch(ROOT)
    if any(f in ("--all", "--mirror", "--branches", "--tags", "--delete", "-d", "--prune") for f in flags): stop("push only `%s`: git push origin %s" % (here, here))
    for ref in refs or ["HEAD"]:
        to = ref.lstrip("+").split(":")[-1].removeprefix("refs/heads/")
        if to == "HEAD" and not moved: to = here
        if to != here or to not in BRANCHES or ref.startswith(":"): stop("only the current factory branch `%s` may be pushed from here. Use: git push origin %s" % (here, here))

def private():
    try: lines = open(os.path.join(ROOT, ".claude", "guard-private.txt"), encoding="utf-8-sig").read().splitlines()
    except FileNotFoundError: return None
    return [l.strip().lower() for l in lines if l.strip() and not l.startswith("#")]

def commit(args, where, command):
    names = git(where, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=d", "-z").decode().split("\0")[:-1]
    touched = git(where, "diff", "--cached", "--name-only", "--no-renames", "-z").decode().split("\0")[:-1]
    for n in touched:
        if n.lower().startswith("src/"): stop("%s is in src/, which is not changed from the factory branches." % n)
    for n in names:
        if "source" in n.lower().split("/")[:-1]: stop("%s is in a Source/ folder, which stays out of git." % n)
        mb = int(git(where, "cat-file", "-s", ":" + n)) / 2**20
        if mb > MAX_MB: stop("%s is %.1f MB, the limit is %d MB." % (n, mb, MAX_MB))
    terms = private()
    if terms is None: return print(json.dumps({"systemMessage": "Guard hook: .claude/guard-private.txt is missing, so this commit was not checked for private words."}))
    added = b"\n".join(l for l in git(where, "diff", "--cached", "--no-renames", "--no-ext-diff", "--no-textconv", "--no-color", "--text", "-U0").split(b"\n") if l.startswith(b"+")).lower()
    for i, t in enumerate(terms, 1):  # the word itself is not repeated, only its line number
        if t.encode() in added or t in "\n".join(names).lower() or t in command.lower(): stop("the staged files, their names or the commit command contain the private word on line %d of .claude/guard-private.txt." % i)

def main():
    call = json.load(sys.stdin); tool, inp, cwd = call["tool_name"], call["tool_input"], call.get("cwd") or ROOT
    if branch(ROOT) not in BRANCHES: return
    if tool in ("Edit", "Write", "NotebookEdit"): return edit(inp.get("file_path") or inp.get("notebook_path"), cwd)
    command = inp.get("command", ""); found = [(words(m[1]), m[2], words(m[3])) for m in GIT.finditer(command)]; verbs = [v for _, v, _ in found]
    moved = bool(MOVES.search(command)) or "switch" in verbs or "checkout" in verbs
    for before, verb, args in found:
        where = os.path.join(cwd, before[before.index("-C") + 1]) if "-C" in before else cwd
        if verb == "push": push(args, where, moved)
        if verb == "commit":
            if moved: stop("run git commit without cd, switch or checkout in the same command (git -C <folder> commit works).")
            if {"add", "mv", "rm"} & set(verbs): stop("stage first, then commit in a separate command, so the staged files can be checked.")
            short = "".join(a[1:].split("m")[0] for a in args if re.fullmatch(r"-[a-zA-Z]+", a))
            if set(short) & set("aio") or {"--all", "--include", "--only", "--"} & set(args): stop("stage the files with git add first, then commit without -a, -i, -o or file names.")
            commit(args, where, command)

if __name__ == "__main__":
    try: main()
    except SystemExit as e:
        if e.code: print(e.code, file=sys.stderr); sys.exit(2)
    except Exception as e: print("Guard hook crashed, nothing was checked: %r" % e, file=sys.stderr); sys.exit(2)
