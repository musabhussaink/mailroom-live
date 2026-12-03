# Entry point for mailroom-live.
# Run it with: uv run python main.py


def greet(project: str) -> str:
    return "Hello from " + project + "!"


print(greet("mailroom-live"))
