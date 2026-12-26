import json
import subprocess
import sys

RUNNER = '''
import sys, json
data = json.load(sys.stdin)
ns = {}
try:
    exec(data["code"], ns)
except Exception as e:
    print(json.dumps({"error": "Code error: " + repr(e)}))
    sys.exit(0)
fn = ns.get(data["func"])
if fn is None:
    print(json.dumps({"error": "Function " + data["func"] + " not found. Do not rename it."}))
    sys.exit(0)
results = []
for args, expected in data["tests"]:
    try:
        got = fn(*args)
        results.append({"args": args, "expected": expected, "got": got, "ok": got == expected})
    except Exception as e:
        results.append({"args": args, "expected": expected, "got": repr(e), "ok": False})
print(json.dumps({"results": results}, default=str))
'''


def run_tests(code, func, tests, timeout=5):
    payload = json.dumps({"code": code, "func": func, "tests": tests})
    try:
        p = subprocess.run([sys.executable, "-c", RUNNER], input=payload,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"error": "Time limit exceeded. Check for an infinite loop."}
    lines = p.stdout.strip().splitlines()
    if not lines:
        err = p.stderr.strip().splitlines()
        return {"error": "Your code crashed: " + (err[-1] if err else "unknown error")}
    try:
        return json.loads(lines[-1])
    except Exception:
        return {"error": "Could not read the result. Avoid input() in your code."}