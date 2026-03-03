from dataclasses import dataclass, field
from typing import Any

Termios = list[Any]


@dataclass
class EditorRow:
    size: int
    chars: str
    render_size: int
    render: str
    hl: list[int] = field(default_factory=list)


@dataclass
class EditorConfig:
    orig_termios: Termios
    screen_rows: int
    screen_cols: int
    cx: int
    cy: int
    rx: int
    row_offset: int
    col_offset: int
    num_rows: int
    rows: list[EditorRow]
    file_name: str
    status_msg: str
    status_msg_time: int
    dirty: int
    quit_times: int
