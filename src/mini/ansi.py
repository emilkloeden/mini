_PREFIX = "\x1b["
HIDE_CURSOR = _PREFIX + "?25l"
SHOW_CURSOR = _PREFIX + "?25h"
CLEAR_SCREEN = _PREFIX + "2J"
RESET_CURSOR_POS = _PREFIX + "H"
INVERT_COLORS = _PREFIX + "7m"
RESET_FORMATTING = _PREFIX + "m"


ESC_BYTE = 0x1B


def set_cursor_pos(x: int, y: int):
    # Note we've flipped x and y here
    return f"\x1b[{y};{x}H"


def iscntrl(byte: int):
    return byte < 32 or byte == 127
