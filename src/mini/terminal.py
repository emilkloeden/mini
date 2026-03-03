import logging
import os
import select
import sys
import termios
import tty


from mini.ansi import CLEAR_SCREEN, ESC_BYTE, RESET_CURSOR_POS
from mini.types import EditorConfig

from mini.constants import STDIN_FILENO, STDOUT_FILENO
from mini.keyboard import EditorKey

logging.basicConfig(filename="app.log", level=logging.DEBUG)


def enable_raw_mode(E: EditorConfig):
    orig = termios.tcgetattr(STDIN_FILENO)
    tty.setraw(STDIN_FILENO)
    E.orig_termios = orig
    return E


def disable_raw_mode(E: EditorConfig) -> None:
    termios.tcsetattr(STDIN_FILENO, termios.TCSAFLUSH, E.orig_termios)


def die():
    reset_screen()
    sys.exit(1)


def reset_screen():
    clear_screen()
    reset_cursor_pos()


def clear_screen():
    write(CLEAR_SCREEN)


def reset_cursor_pos():
    write(RESET_CURSOR_POS)


def write(s: str):
    os.write(STDOUT_FILENO, s.encode())


def read_bytes() -> bytes:
    return os.read(STDIN_FILENO, 1)


def editor_read_key() -> int:
    while True:
        c = read_bytes()
        if c:
            break
    byte = c[0]

    if byte == ESC_BYTE:
        ready, _, _ = select.select([STDIN_FILENO], [], [], 0.05)
        if not ready:
            return ESC_BYTE

        seq0 = read_bytes()
        if not seq0:
            return ESC_BYTE

        ready, _, _ = select.select([STDIN_FILENO], [], [], 0.05)
        if not ready:
            return ESC_BYTE

        seq1 = read_bytes()
        if not seq1:
            return ESC_BYTE

        if seq0[0] == ord("["):
            byte_1 = chr(seq1[0])
            if "0" <= byte_1 <= "9":  # '0' <= byte_1 <= '9'
                seq2 = read_bytes()
                ready, _, _ = select.select([STDIN_FILENO], [], [], 0.05)
                if not ready:
                    return ESC_BYTE
                if seq2[0] == ord("~"):
                    match byte_1:
                        case "1":
                            return EditorKey.HOME_KEY
                        case "3":
                            return EditorKey.DEL_KEY
                        case "4":
                            return EditorKey.END_KEY
                        case "5":
                            return EditorKey.PAGE_UP
                        case "6":
                            return EditorKey.PAGE_DOWN
                        case "7":
                            return EditorKey.HOME_KEY
                        case "8":
                            return EditorKey.END_KEY
            else:
                match byte_1:
                    case "A":
                        return EditorKey.ARROW_UP
                    case "B":
                        return EditorKey.ARROW_DOWN
                    case "C":
                        return EditorKey.ARROW_RIGHT
                    case "D":
                        return EditorKey.ARROW_LEFT
                    case "H":
                        return EditorKey.HOME_KEY
                    case "F":
                        return EditorKey.END_KEY

        elif seq0[0] == ord("O"):
            byte_1 = chr(seq1[0])
            match byte_1:
                case "H":
                    return EditorKey.HOME_KEY
                case "F":
                    return EditorKey.END_KEY
        return ESC_BYTE
    return byte
