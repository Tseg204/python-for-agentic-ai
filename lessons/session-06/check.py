"""Checks your Session 6 exercise.

Run:  python3 lessons/session-06/check.py
(Optional: pass a different file path to check that file instead.)
"""

import ast
import contextlib
import io
import signal
import sys
from pathlib import Path

target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "exercise.py"
TOTAL = 6
source = target.read_text()
tree = ast.parse(source)


class Stuck(Exception):
    pass


def _alarm(signum, frame):
    raise Stuck()


signal.signal(signal.SIGALRM, _alarm)


def run_with(**overrides):
    """Run the file, optionally with some top-level variables changed.
    Returns (printed lines, variables) or raises."""
    new_tree = ast.parse(source)
    for node in new_tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in overrides:
                    node.value = ast.copy_location(
                        ast.parse(repr(overrides[t.id]), mode="eval").body, node.value)
    ast.fix_missing_locations(new_tree)
    out = io.StringIO()
    names = {"__name__": "__main__"}
    signal.alarm(3)
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(new_tree, str(target), "exec"), names)
    finally:
        signal.alarm(0)
    return [line.rstrip() for line in out.getvalue().splitlines()], names


def safe_run(**overrides):
    try:
        return run_with(**overrides)[0]
    except BaseException:
        return None


try:
    lines, names = run_with()
except Stuck:
    print("Your file never finished. Check any loop: does it have a way to stop?")
    print(f"SCORE: 0/{TOTAL}")
    sys.exit(1)
except Exception as err:
    print("Your file stopped with an error before I could check it:")
    print(f"  {type(err).__name__}: {err}")
    print("Hint: KeyError means a dict key was misspelled or is missing (keys need quotes).")
    print("NameError means a variable is used before it's made. SyntaxError often means a missing comma, colon or quote.")
    print(f"SCORE: 0/{TOTAL}")
    sys.exit(1)


def has_call(name):
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == name
               for n in ast.walk(tree))


def uses_get_on(var):
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get"
               and isinstance(n.func.value, ast.Name) and n.func.value.id == var for n in ast.walk(tree))


def has_for_over(var):
    return any(isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == var
               for n in ast.walk(tree))


results_list = []  # (skill, passed, message)


def check(skill, passed, ok_msg, hint):
    passed = bool(passed)
    results_list.append((skill, passed, ok_msg if passed else hint))


# 1. message dict
message = names.get("message")
want = {"role": "user", "content": "What's the weather?"}
if not isinstance(message, dict):
    hint1 = 'Make it with curly braces: message = {"role": "user", "content": "What\'s the weather?"}'
elif message != want:
    hint1 = f"I found {message!r}. It needs exactly the pairs role: user and content: What's the weather? (check spelling and quotes)."
else:
    hint1 = ""
check("dicts", message == want, "made the message dict", hint1)

# 2. model lookup
other2 = safe_run(settings={"model": "other-model", "max_steps": 1})
ok2 = "Model: claude-haiku-5-5" in lines and other2 is not None and "Model: other-model" in other2
if "Model: claude-haiku-5-5" not in lines:
    hint2 = 'Print with an f-string and a key lookup: print(f"Model: {settings[\'model\']}")'
elif not ok2:
    hint2 = "Looks right, but look the value up from settings with its key, don't type the name."
else:
    hint2 = ""
check("dicts", ok2, "looked up the model by its key", hint2)

# 3. change and add
s = names.get("settings", {})
ok3 = isinstance(s, dict) and s.get("max_steps") == 8 and s.get("verbose") is True \
    and "Max steps: 8" in lines and "Verbose: True" in lines
if not isinstance(s, dict) or s.get("max_steps") != 8:
    hint3 = 'Change a value with settings["max_steps"] = 8'
elif s.get("verbose") is not True:
    hint3 = 'Add a new key the same way: settings["verbose"] = True (True has a capital T, no quotes).'
else:
    hint3 = 'Print them with lookups: print(f"Max steps: {settings[\'max_steps\']}") and the same for "verbose".'
check("dicts", ok3, "changed max_steps and added verbose", hint3)

# 4. get with backup
other4 = safe_run(settings={"model": "x", "max_steps": 1, "timeout": 10})
ok4 = "Timeout: 30" in lines and uses_get_on("settings") and other4 is not None and "Timeout: 10" in other4
if "Timeout: 30" not in lines:
    hint4 = 'Use .get with a backup: settings.get("timeout", 30) and put it in an f-string: Timeout: ...'
elif not uses_get_on("settings"):
    hint4 = 'Use settings.get("timeout", 30) so it works even when the key is missing.'
elif not ok4:
    hint4 = "Use .get on settings, don't type 30 as text. If a timeout exists, it should win."
else:
    hint4 = ""
check("dicts", ok4, "used .get with a backup value", hint4)

# 5. append + loop
want5 = ["user: hi", "assistant: Hello! How can I help?", "user: What's the weather?"]
shown = [l for l in lines if l.startswith("user: ") or l.startswith("assistant: ")]
other5 = safe_run(history=[{"role": "user", "content": "yo"}])
shown_other = [l for l in (other5 or []) if l.startswith("user: ") or l.startswith("assistant: ")]
ok5 = shown == want5 and has_call("append") and has_for_over("history") and shown_other == [
    "user: yo", "user: What's the weather?"]
if not has_call("append"):
    hint5 = "Add the message with history.append(message)."
elif not has_for_over("history"):
    hint5 = "Loop through the list: for msg in history:"
elif shown != want5:
    hint5 = (f"I saw {shown}. Each line should look like role: content, e.g. "
             "print(f\"{msg['role']}: {msg['content']}\"). Append before you loop so the new message shows up.")
elif not ok5:
    hint5 = "Use the keys inside the loop (msg['role'], msg['content']) instead of typing the text."
else:
    hint5 = ""
check("dicts", ok5, "appended the message and printed the whole chat", hint5)

# 6. count
other6 = safe_run(history=[{"role": "user", "content": "yo"}])
ok6 = "Messages: 3" in lines and other6 is not None and "Messages: 2" in other6
if "Messages: 3" not in lines:
    hint6 = 'After the loop (not indented): print(f"Messages: {len(history)}")'
else:
    hint6 = "Use len(history) instead of typing 3."
check("lists", ok6, "counted the messages with len", hint6)

print(f"Checking {target.name}\n")
for i, (skill, passed, msg) in enumerate(results_list, 1):
    mark = "PASS" if passed else "FAIL"
    print(f"{mark}  {i}. [{skill}] {msg}")
score = sum(p for _, p, _ in results_list)
print(f"\nSCORE: {score}/{len(results_list)}")
if score == len(results_list):
    print("All done. Nice work!")
