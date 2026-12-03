# Session 6 exercise: messages and settings for your agent
#
# Do each TODO below. When you're done, tell Claude "done" and it will run the checker.
# You can run this file yourself any time with:  python3 lessons/session-06/exercise.py

# Your agent's data. Leave these lines as they are.
settings = {"model": "claude-haiku-5-5", "max_steps": 5}
history = [
    {"role": "user", "content": "hi"},
    {"role": "assistant", "content": "Hello! How can I help?"},
]


# TODO 1: Make a dictionary called message with two pairs:
#         "role" is "user" and "content" is "What's the weather?"
message = {"role": "user", "content": "What's the weather?"}

# TODO 2: Print the model from settings, like this:
#         Model: claude-haiku-5-5
#         (Look it up with its key, don't just type the name.)
print(f"Model: {settings['model']}")

# TODO 3: Change max_steps in settings to 8. Then add a new key "verbose" with the value True.
#         Then print these two lines:
#         Max steps: 8
#         Verbose: True
settings["max_steps"] = 8
settings["verbose"] = True
print(f"Max steps: {settings['max_steps']}")
print(f'Verbose: {settings['verbose']}')

# TODO 4: settings has no "timeout" key. Print it safely with .get, using 30 as the backup:
#         Timeout: 30
print(f"Timeout: {settings.get('timeout', 30)}")

# TODO 5: Add your message from TODO 1 to the end of history (append).
#         Then loop through history and print every message like this:
#         user: hi
#         assistant: Hello! How can I help?
#         user: What's the weather?
#         (Hint: inside an f-string, use single quotes for the key: msg['role'])
history.append(message)
for msg in history:
    print(f"{msg['role']}: {msg['content']}")
          
# TODO 6: After the loop, print how many messages there are:
#         Messages: 3
#         (Use len, don't just type 3.)
print(f"Messages: {len(history)}")
