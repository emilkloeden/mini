import os

from mini.constants import STDOUT_FILENO


class AppendBuffer:
    def __init__(self, string: str = ""):
        self.string = string

    def append(self, string):
        self.string += string

    def flush(self):
        os.write(STDOUT_FILENO, self.string.encode())
        self.string = ""
