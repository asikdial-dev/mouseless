from typing import Callable, Optional

_last_action: str = ""
_action_callback: Optional[Callable[[str], None]] = None


def set_action_callback(cb: Optional[Callable[[str], None]]):
    global _action_callback
    _action_callback = cb


def log_action(text: str):
    global _last_action, _action_callback
    _last_action = text
    print(f"[Mouseless] {text}")
    if _action_callback:
        try:
            _action_callback(text)
        except Exception as e:
            print("Action callback error:", e)


def get_last_action() -> str:
    return _last_action