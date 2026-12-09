import os
import random
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass

from colorama import init
from getkey import getkey


class Format:
    END = "\x1b[0m"
    UNDERLINE = "\x1b[4m"
    BLINK = "\x1b[5m"
    STRIKE = "\x1b[9m"

    RM_UNDERLINE = "\x1b[24m"

def print_f(*args, **kwargs):
    if "sep" in kwargs:
        print(*args + (Format.END, ), sep=Format.END + kwargs["sep"], **kwargs)
    else:
        print(*args + (Format.END, ), sep=Format.END, **kwargs)


def move(x: int, y: int):
    print(f"\x1b[{y};{x}H")

def compose_colour(style: str | int = "", fg: str | int = "", bg: str | int = ""):
    return f"\x1b[{style};{fg};{bg}m"


class StyledString(str):
    _ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

    @property
    def parts(self) -> list[str]:
        tokens: list[str] = []
        pos = 0
        for match in self._ANSI_RE.finditer(self):
            if match.start() > pos:
                tokens.extend(str(self)[pos : match.start()])
            tokens.append(match.group(0))
            pos = match.end()
        if pos < len(self):
            tokens.extend(self[pos:])
        return tokens

    @property
    def plain(self) -> str:
        return self._ANSI_RE.sub("", self)

    def __len__(self) -> int:
        return len(self.plain)

    def ljust(self, width: int, fillchar: str = " ") -> str:
        o = ""
        i = 0
        for token in self.parts:
            if i >= width:
                continue
            o += token
            if len(token) <= 1:
                i += 1
        if len(o) < width:
            o += fillchar * (width - i)
        return o

    def __getitem__(self, index) -> str:
        if isinstance(index, slice):
            o = ""
            i = 0
            for token in self.parts:
                indices = index.indices(len(self))
                if indices[0] <= i < indices[1]:
                    o += token
                if len(token) <= 1:
                    i += 1
            return o
        if isinstance(index, int):
            return self.plain[index]


@dataclass
class TypingResult:
    time: int
    errorPercentage: float | None = None

def run(target: list[str]) -> TypingResult:
    os.system("cls||clear")
    # start = time.time_ns()
    start = -1

    current: list[str] = [""]
    presses = 0
    correct = 0
    while True:
        move(0, 0)
        print(" " * 1000)
        move(0, 0)

        for i, word in enumerate(current):
            if i != 0:
                print("\x1b[1;30;40m ", end="")
            if i >= len(target):
                print(word, end="")
            else:
                if not target[i].startswith(word) or (
                    target[i] != word and i + 1 != len(current)
                ):
                    print(Format.UNDERLINE, end="")
                for j, c in enumerate(word):
                    if j < len(target[i]):
                        if target[i][j] == c:
                            colour = "1;37;40"
                        else:
                            colour = "1;31;40"
                    else:
                        colour = "2;31;40"
                    print(f"\x1b[{colour}m{c}", end="")
                rest = len(target[i]) - len(word)
                if rest > 0:
                    for j, c in enumerate(target[i][len(target[i]) - rest :]):
                        if j == 0 and len(current) == i + 1:
                            background = "100"
                        else:
                            background = "40"
                        print(
                            f"\x1b[1;30;{background}m{c}",
                            end="",
                        )
                if not target[i].startswith(word) or (
                    target[i] != word and i + 1 != len(current)
                ):
                    print(Format.END, end="")
            if (
                i == len(target) - 1
                and word == target[-1]
                and len(target) - len(current) == 0
            ):
                print("You win!")
                for j, word in enumerate(target):
                    for k, char in enumerate(word):
                        if k >= len(current[j]) or current[j][k] != char:
                            presses += 1
                return TypingResult(time.time_ns() - start, correct / presses)
        print(Format.END, end="")
        print("\x1b[1;30;40m", end="")
        rest = len(target) - len(current)
        if rest > 0:
            for j, word in enumerate(target[len(target) - rest :]):
                if j == 0 and len(current[-1]) >= len(
                    target[j + len(current) - 1]
                ):
                    background = "100"
                else:
                    background = "40"
                print(f"\x1b[1;30;{background}m ", end="")
                for c in word:
                    print(f"\x1b[1;30;40m{c}", end="")
        print(Format.END)

        key = getkey()
        if not isinstance(key, str):
            continue


        match key:
            case "\x08" | "\x7f":
                if len(current[-1]) > 0:
                    current[-1] = current[-1][:-1]
                else:
                    if len(current) <= 1:
                        pass
                    elif (
                        len(current) > len(target) + 1
                        or target[len(current) - 2] != current[-2]
                    ):
                        current.pop()

            case "\x17":
                if len(current[-1]) > 0:
                    current[-1] = ""
                else:
                    if len(current) <= 1:
                        pass
                    elif (
                        len(current) > len(target) + 1
                        or target[len(current) - 2] != current[-2]
                    ):
                        current.pop()

            case " ":
                if current[-1] != "":
                    current.append("")

            case _ if len(key) <= 1 and key.isalpha():
                current[-1] += key
                if start == -1:
                    start = time.time_ns()
                presses += 1
                if len(current[-1]) > len(target[len(current) - 1]) or current[-1][-1] == target[len(current) - 1][len(current[-1]) - 1]:
                    correct += 1
            case _:
                # if len(key) > 1:
                #     continue
                # if ord("A") <= ord(key) <= ord("z"):
                #     current[-1] += key
                #     if start == -1:
                #         start = time.time_ns()
                #     presses += 1
                #     if len(current[-1]) > len(target[len(current) - 1]) or current[-1][-1] == target[len(current) - 1][len(current[-1]) - 1]:
                #         correct += 1
                # else:
                #     continue
                pass


class Tab(ABC):
    def __init__(self, name: str):
        self.name = StyledString(name)

    @abstractmethod
    def output(self, width: int, height: int) -> list[str]: ...

    @abstractmethod
    def input(self, key: str) -> None: ...

    def __len__(self) -> int:
        return len(self.name)

    def __str__(self) -> str:
        return self.name

class SettingsTab(Tab):
    def __init__(self):
        super().__init__("Settings")
        self._o = [""]

    def output(self, width: int, height: int) -> list[str]:
        return self._o.copy()

    def input(self, key: str) -> None:
        self._o[-1] += repr(key)[1:-1]


def menu():
    tab = 0
    tabs: list[Tab | str] = ["Type", SettingsTab(), "Data"]

    space = 50
    space_without_separators = space + 1 - len(tabs)
    extra_space = space_without_separators - sum(len(t) for t in tabs)
    extra_space_per_tab = int(extra_space / len(tabs))
    leftover_space = extra_space - extra_space_per_tab * len(tabs)

    width = space
    height = 10

    while True:
        # move(0, 0)
        print("\x1bc")
        print(compose_colour(bg=100) + "┌" + "┬".join("─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0)) for i, t in enumerate(tabs)) + "┐")
        print(compose_colour(bg=100) + "│" + (compose_colour(bg=100) + "│").join(compose_colour(bg=44 if i == tab else 100) + str(t).center(len(t) + extra_space_per_tab + leftover_space * (i == 0)) for i, t in enumerate(tabs)) + compose_colour(bg=100) + "│")
        print(compose_colour(bg=100) + "├" + "┴".join("─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0)) for i, t in enumerate(tabs)) + "┤")

        current_tab = tabs[tab]
        
        if isinstance(current_tab, Tab):
            output = current_tab.output(width, height)
            if len(output) < height:
                output.extend("" for _ in range(height - len(output)))
        else:
            output = ["" for _ in range(height)]

        for line in output:
            print(compose_colour(bg=100) + "│" + line[:width].ljust(width) + compose_colour(bg=100) + "│")
        
        print(compose_colour(bg=100) + "└" + "─" * width + "┘")


        key = getkey()
        
        match key:
            case "\x09":
                tab += 1
                tab %= len(tabs)
            case "\x1b\x5b\x5a":
                tab -= 1
                tab %= len(tabs)
            case _ if isinstance(current_tab, Tab):
                current_tab.input(key)
            case _:
                pass


    # print(Format.END)

# WORDS = ["e"]
WORDS = ["print", "hello", "party", "dance", "sing", "music", "gym", "programming"]
try:
    if __name__ == "__main__":
        init(autoreset=True)
        print("\x1bc")
        
        menu()

        # words = [
        #         random.choice(WORDS).capitalize() if i == 0 else random.choice(WORDS)
        #         for i in range(100)
        #     ]
        # result = run(
        #     words
        # )
        # seconds = result.time / 1000000000
        # raw = len(words) / seconds * 60
        # if result.errorPercentage:
        #     wpm = raw * result.errorPercentage
        # else:
        #     wpm = raw
        # print(f"Test complete in {result.time / 1000000000}s, wpm {wpm} (raw {raw})")
except KeyboardInterrupt:
    pass