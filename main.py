from __future__ import annotations

import random
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass

from colorama import init
from getkey import getkey, keys

BACKGROUND_COLOUR: str | int = 100
ACCENT_COLOUR: str | int = 44


class Format:
    END = "\x1b[0m"
    UNDERLINE = "\x1b[4m"
    BLINK = "\x1b[5m"
    STRIKE = "\x1b[9m"

    RM_UNDERLINE = "\x1b[24m"


def print_f(*args, **kwargs):
    if "sep" in kwargs:
        print(*args + (Format.END,), sep=Format.END + kwargs["sep"], **kwargs)
    else:
        print(*args + (Format.END,), sep=Format.END, **kwargs)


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
            tokens.extend(str(self)[pos:])
        return tokens

    @property
    def plain(self) -> str:
        return self._ANSI_RE.sub("", self)

    def __len__(self) -> int:
        return len(self.plain)

    def ljust(self, width: int, fillchar: str = " ") -> str:
        if width <= 0:
            return ""
        fill_unit = fillchar[0] if fillchar else " "
        out: list[str] = []
        visible_len = 0

        for token in self.parts:
            if len(token) > 1:
                out.append(token)
            elif visible_len < width:
                out.append(token)
                visible_len += 1

        if visible_len < width:
            out.append(fill_unit * (width - visible_len))

        return "".join(out)

    def __getitem__(self, index) -> StyledString:
        if isinstance(index, slice):
            start, stop, step = index.indices(len(self))
            if step != 1:
                return StyledString(self.plain[index])
            out: list[str] = []
            visible_idx = 0
            for token in self.parts:
                if len(token) > 1:
                    out.append(token)
                else:
                    if start <= visible_idx < stop:
                        out.append(token)
                    visible_idx += 1
            return StyledString("".join(out))
        if isinstance(index, int):
            return StyledString(self.plain[index])
        raise NotImplementedError


@dataclass
class TypingResult:
    time: int
    errorPercentage: float | None = None


def run(target: list[str]) -> TypingResult:
    # os.system("cls||clear")
    print("\x1bc")
    # print("\x1bc")
    # start = time.time_ns()
    start = -1

    current: list[str] = [""]
    presses = 0
    correct = 0
    while True:
        # move(0, 0)
        # print(" " * 1000)
        # move(0, 0)
        print("\x1bc")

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
                if j == 0 and len(current[-1]) >= len(target[j + len(current) - 1]):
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
                if (
                    len(current[-1]) > len(target[len(current) - 1])
                    or current[-1][-1] == target[len(current) - 1][len(current[-1]) - 1]
                ):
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
    def output(self, width: int, height: int) -> list[StyledString] | list[str]: ...

    @abstractmethod
    def input(self, key: str) -> None: ...

    def __len__(self) -> int:
        return len(self.name)

    def __str__(self) -> str:
        return self.name


class BackgroundsTab(Tab):
    def __init__(self):
        super().__init__("Backgrounds")
        self.width = -1
        # self.colours = list(range(40, 48)) + list(range(100, 108))
        self.colours: list[tuple[int | str, int | str]] = [
            (100, 44),
            (104, 42),
            (40, 41),
            ("48;5;111", "48;5;9"),
            ("48;5;241", "48;5;250"),
        ]
        self.selected_colour = 0

    def output(self, width: int, height: int) -> list[StyledString]:
        self.width = width
        # return ["Backgrounds tab"]
        colours_per_row = width // 4
        output = []
        for i, colour in enumerate(self.colours):
            if i % colours_per_row == 0:
                output.append("")
                output.append("")
            output[-2] += (
                compose_colour(bg=0)
                + ("┌" if i == self.selected_colour else " ")
                + compose_colour(bg=colour[0])
                + "  "
                + compose_colour(bg=0)
                + ("┐" if i == self.selected_colour else " ")
                + compose_colour(bg=0)
            )
            output[-1] += (
                compose_colour(bg=0)
                + ("└" if i == self.selected_colour else " ")
                + compose_colour(bg=colour[1])
                + "  "
                + compose_colour(bg=0)
                + ("┘" if i == self.selected_colour else " ")
                + compose_colour(bg=0)
            )
        return [StyledString(line) for line in output] + [
            StyledString(compose_colour(bg=0)) for _ in range(height - len(output))
        ]

    def input(self, key: str) -> None:
        if self.width == -1:
            return
        match key:
            case keys.UP:
                self.selected_colour -= self.width // 4
                self.selected_colour %= len(self.colours)
            case keys.DOWN:
                self.selected_colour += self.width // 4
                self.selected_colour %= len(self.colours)
            case keys.RIGHT:
                self.selected_colour += 1
                self.selected_colour %= len(self.colours)
            case keys.LEFT:
                self.selected_colour += -1
                self.selected_colour %= len(self.colours)
            case keys.ENTER:
                global BACKGROUND_COLOUR, ACCENT_COLOUR
                BACKGROUND_COLOUR, ACCENT_COLOUR = self.colours[self.selected_colour]


class SettingsTab(Tab):
    def __init__(self):
        super().__init__("Settings")
        self._o = [""]
        self.submenus: list[list[Tab]] = [[BackgroundsTab()]]
        self.submenu_position = [0, 0]
        self.current_submenu: Tab | None = None

    def output(self, width: int, height: int) -> list[StyledString] | list[str]:
        # return self._o.copy()
        # return []
        if self.current_submenu is None:
            output = []
            for i, row in enumerate(self.submenus):
                for j, submenu in enumerate(row):
                    if i == self.submenu_position[0] and j == self.submenu_position[1]:
                        output.append(
                            StyledString(
                                compose_colour(bg=ACCENT_COLOUR)
                                + str(submenu)
                                + compose_colour(bg=BACKGROUND_COLOUR)
                            )
                        )
                    else:
                        output.append(StyledString(str(submenu)))

            return output
        return self.current_submenu.output(width, height)

    def input(self, key: str) -> None:
        # self._o[-1] += repr(key)[1:-1]
        # return
        if self.current_submenu is None:
            match key:
                case "\x1b[A":
                    self.submenu_position[0] -= 1
                    self.submenu_position[0] %= len(self.submenus)
                case "\x1b[B":
                    self.submenu_position[0] += 1
                    self.submenu_position[0] %= len(self.submenus)
                case "\x1b[C":
                    self.submenu_position[1] += 1
                    self.submenu_position[1] %= len(
                        self.submenus[self.submenu_position[0]]
                    )
                case "\x1b[D":
                    self.submenu_position[1] -= 1
                    self.submenu_position[1] %= len(
                        self.submenus[self.submenu_position[0]]
                    )
                case "\n" | "\r":
                    self.current_submenu = self.submenus[self.submenu_position[0]][
                        self.submenu_position[1]
                    ]
                case _:
                    pass
        else:
            if key == "\x1b":
                self.current_submenu = None
                return
            self.current_submenu.input(key)


class TypeTab(Tab):
    def __init__(self):
        super().__init__("Type")
        self._reset(["Hi", "there"])

    def _reset(self, target_sentence: list[str] | None = None):
        self.target_sentence: list[str] = (
            target_sentence if target_sentence is not None else []
        )
        self.current_sentence: list[str] = [""]
        self.start_time = -1
        self.keypresses = 0
        self.correct = 0

    def _make_sentence(self) -> StyledString:
        output = ""
        for i, word in enumerate(self.current_sentence):
            if i != 0:
                output += (
                    compose_colour(1, 30, bg=BACKGROUND_COLOUR)
                    + " "
                    + compose_colour(1, 0, bg=BACKGROUND_COLOUR)
                )
            if i >= len(self.target_sentence):
                if i == len(self.current_sentence) - 1:
                    if len(word) > 0:
                        output += word + compose_colour(bg=ACCENT_COLOUR) + " "
                    else:
                        output += compose_colour(bg=ACCENT_COLOUR) + " "
                else:
                    output += word
            else:
                if not self.target_sentence[i].startswith(word) or (
                    self.target_sentence[i] != word
                    and i + 1 != len(self.current_sentence)
                ):
                    output += Format.UNDERLINE
                for j, c in enumerate(word):
                    if j < len(self.target_sentence[i]):
                        if self.target_sentence[i][j] == c:
                            colour = compose_colour(1, 37, bg=BACKGROUND_COLOUR)
                        else:
                            colour = compose_colour(1, 31, bg=BACKGROUND_COLOUR)
                    else:
                        colour = compose_colour(2, 31, bg=BACKGROUND_COLOUR)
                    output += colour + c
                rest = len(self.target_sentence[i]) - len(word)
                if rest > 0:
                    for j, c in enumerate(
                        self.target_sentence[i][len(self.target_sentence[i]) - rest :]
                    ):
                        if j == 0 and len(self.current_sentence) == i + 1:
                            bg = ACCENT_COLOUR
                        else:
                            bg = BACKGROUND_COLOUR
                        output += compose_colour(bg=bg) + c
                if not self.target_sentence[i].startswith(word) or (
                    self.target_sentence[i] != word
                    and i + 1 != len(self.current_sentence)
                ):
                    output += compose_colour(BACKGROUND_COLOUR)
            if (
                i == len(self.target_sentence) - 1
                and word == self.target_sentence[-1]
                and len(self.target_sentence) - len(self.current_sentence) == 0
            ):
                output += "WIN"
            elif (
                i == len(self.target_sentence) - 1
                and len(self.target_sentence) - len(self.current_sentence) == 0
                and len(word) >= len(self.target_sentence[-1])
            ):
                output += compose_colour(bg=ACCENT_COLOUR) + " "
            output += compose_colour(bg=BACKGROUND_COLOUR)
            rest = len(self.target_sentence) - len(self.current_sentence)
            if rest > 0:
                for j, word in enumerate(
                    self.target_sentence[len(self.target_sentence) - rest :]
                ):
                    if j == 0 and len(self.current_sentence[-1]) >= len(
                        self.target_sentence[j + len(self.current_sentence) - 1]
                    ):
                        background = ACCENT_COLOUR
                    else:
                        background = BACKGROUND_COLOUR
                    output += compose_colour(bg=background) + " "
                    for c in word:
                        output += compose_colour(bg=BACKGROUND_COLOUR) + c
            output += compose_colour(bg=BACKGROUND_COLOUR)

        return StyledString(output)

    def output(self, width: int, height: int) -> list[StyledString] | list[str]:
        return [self._make_sentence()]

    def input(self, key: str) -> None:
        # for c in key:
        #     print(hex(ord(c)))
        # raise SystemExit
        match key:
            case "\x08" | "\x7f":
                if len(self.current_sentence[-1]) > 0:
                    self.current_sentence[-1] = self.current_sentence[-1][:-1]
                else:
                    if len(self.current_sentence) <= 1:
                        pass
                    elif (
                        len(self.current_sentence) > len(self.target_sentence) + 1
                        or self.target_sentence[len(self.current_sentence) - 2]
                        != self.current_sentence[-2]
                    ):
                        self.current_sentence.pop()

            case "\x17" | "\xe0\x53":
                if len(self.current_sentence[-1]) > 0:
                    self.current_sentence[-1] = ""
                else:
                    if len(self.current_sentence) <= 1:
                        pass
                    elif (
                        len(self.current_sentence) > len(self.target_sentence) + 1
                        or self.target_sentence[len(self.current_sentence) - 2]
                        != self.current_sentence[-2]
                    ):
                        self.current_sentence.pop()

            case " ":
                if self.current_sentence[-1] != "":
                    self.current_sentence.append("")

            case _ if len(key) <= 1 and key.isalpha():
                self.current_sentence[-1] += key
                if self.start_time == -1:
                    self.start_time = time.time_ns()
                self.keypresses += 1
                if len(self.current_sentence) > len(self.target_sentence) or (
                    len(self.current_sentence[-1])
                    > len(self.target_sentence[len(self.current_sentence) - 1])
                    or self.current_sentence[-1][-1]
                    == self.target_sentence[len(self.current_sentence) - 1][
                        len(self.current_sentence[-1]) - 1
                    ]
                ):
                    self.correct += 1


def menu():
    tab = 0
    tabs: list[Tab | str] = [TypeTab(), SettingsTab(), "Data"]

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
        print(
            compose_colour(bg=BACKGROUND_COLOUR)
            + "┌"
            + "┬".join(
                "─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0))
                for i, t in enumerate(tabs)
            )
            + "┐"
        )
        print(
            compose_colour(bg=BACKGROUND_COLOUR)
            + "│"
            + (compose_colour(bg=BACKGROUND_COLOUR) + "│").join(
                compose_colour(bg=ACCENT_COLOUR if i == tab else BACKGROUND_COLOUR)
                + str(t).center(
                    len(t) + extra_space_per_tab + leftover_space * (i == 0)
                )
                for i, t in enumerate(tabs)
            )
            + compose_colour(bg=BACKGROUND_COLOUR)
            + "│"
        )
        print(
            compose_colour(bg=BACKGROUND_COLOUR)
            + "├"
            + "┴".join(
                "─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0))
                for i, t in enumerate(tabs)
            )
            + "┤"
        )

        current_tab = tabs[tab]

        if isinstance(current_tab, Tab):
            output = current_tab.output(width, height)
            if len(output) < height:
                output.extend(["" for _ in range(height - len(output))])  # type: ignore
        else:
            output = ["" for _ in range(height)]

        for line in output:
            print(
                compose_colour(bg=BACKGROUND_COLOUR)
                + "│"
                + line[:width].ljust(width)
                + compose_colour(bg=BACKGROUND_COLOUR)
                + "│"
            )

        print(compose_colour(bg=BACKGROUND_COLOUR) + "└" + "─" * width + "┘")

        key = getkey()
        if not isinstance(key, str):
            continue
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

        words = [
            random.choice(WORDS).capitalize() if i == 0 else random.choice(WORDS)
            for i in range(100)
        ]
        result = run(words)
        seconds = result.time / 1000000000
        raw = len(words) / seconds * 60
        if result.errorPercentage:
            wpm = raw * result.errorPercentage
        else:
            wpm = raw
        print(f"Test complete in {result.time / 1000000000}s, wpm {wpm} (raw {raw})")
except KeyboardInterrupt:
    pass
