from enum import IntEnum


class EditorKey(IntEnum):
    CARRIAGE_RETURN = 13
    ESCAPE = 27
    BACKSPACE = 127
    ARROW_LEFT = 1000
    ARROW_RIGHT = 1001
    ARROW_UP = 1002
    ARROW_DOWN = 1003
    DEL_KEY = 1004
    HOME_KEY = 1005
    END_KEY = 1006
    PAGE_UP = 1007
    PAGE_DOWN = 1008


DIRECTION_KEYS = (
    EditorKey.ARROW_RIGHT,
    EditorKey.ARROW_LEFT,
    EditorKey.ARROW_DOWN,
    EditorKey.ARROW_UP,
)
