import json
import random
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from threading import Thread
from typing import Any, SupportsIndex

import typedload
from colorama import init
from getkey import getkey, keys

BACKGROUND_COLOUR: str | int = 100
ACCENT_COLOUR: str | int = 44
TEXT_NORMAL: str | int = 39
TEXT_ACCENT: str | int = 93


WORD_SETS = {
    "Basic": [
        "the",
        "print",
        "hello",
        "party",
        "dance",
        "sing",
        "music",
        "perform",
        "gym",
        "programming",
        "python",
        "mathematics",
        "science",
        "computer",
        "keyboard",
        "monitor",
    ],
    "Short": [
        "the",
        "be",
        "to",
        "of",
        "and",
        "a",
        "in",
        "that",
        "have",
        "it",
        "for",
        "not",
        "on",
        "with",
        "he",
        "as",
        "you",
        "do",
        "at",
        "this",
        "but",
        "his",
        "by",
        "from",
        "they",
        "we",
        "say",
        "her",
        "she",
        "or",
        "an",
        "will",
        "my",
        "one",
        "all",
        "would",
        "there",
        "their",
        "what",
        "so",
        "up",
        "out",
        "if",
        "about",
        "who",
        "get",
        "which",
        "go",
        "me",
        "when",
        "make",
        "can",
        "like",
        "time",
        "no",
        "just",
        "him",
        "know",
        "take",
        "people",
        "into",
        "year",
        "your",
        "good",
        "some",
        "could",
        "them",
        "see",
    ],
    "Long": [
        "antidisestablishmentarianism",
        "floccinaucinihilipilification",
        "pneumonoultramicroscopicsilicovolcanoconiosis",
        "supercalifragilisticexpialidocious",
        "hippopotomonstrosesquipedaliophobia",
        "thyroparathyroidectomized",
        "psychoneuroendocrinological",
        "hepaticocholangiogastrostomy",
        "spectrophotofluorometrically",
        "pseudopseudohypoparathyroidism",
    ],
}

# WORD_SET = WORD_SETS["Default"]
# WORD_SET_NAME = "Default"

# WORDS = 10

TYPING_SETTINGS = {"WORDS": 10, "WORD_SET": "Basic"}


class Format:
    END = "\x1b[0m"
    UNDERLINE = "\x1b[4m"
    BLINK = "\x1b[5m"
    STRIKE = "\x1b[9m"

    RM_UNDERLINE = "\x1b[24m"


# def print_f(*args, **kwargs):
#     if "sep" in kwargs:
#         print(*args + (Format.END,), sep=Format.END + kwargs["sep"], **kwargs)
#     else:
#         print(*args + (Format.END,), sep=Format.END, **kwargs)


def move(x: int, y: int):
    print(f"\x1b[{y};{x}H")


def compose_colour(
    style: str | int = "0",
    fg: str | int = TEXT_NORMAL,
    bg: str | int = BACKGROUND_COLOUR,
):
    return f"\x1b[{style};{fg};{bg}m"


class StyledString(str):
    _ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

    @property
    def parts(self) -> list[str]:
        tokens: list[str] = []
        raw = str.__str__(self)
        pos = 0

        for match in self._ANSI_RE.finditer(raw):
            if match.start() > pos:
                tokens.extend(raw[pos:match.start()])

            tokens.append(match.group(0))
            pos = match.end()

        if pos < str.__len__(self):
            tokens.extend(raw[pos:])

        return tokens

    # def __str__(self) -> str:
    #     return "".join(self.parts)

    @property
    def plain(self) -> str:
        return self._ANSI_RE.sub("", self)

    def __len__(self) -> int:
        return len(self.plain)

    def ljust(self, width: SupportsIndex, fillchar: str = " ") -> "StyledString":
        width = width.__index__()
        if width <= 0:
            return StyledString("")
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

        return StyledString("".join(out))

    def __getitem__(self, index) -> "StyledString":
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

    def __add__(self, other) -> "StyledString":
        if isinstance(other, (str, StyledString)):
            return StyledString(str(self) + str(other))
        raise NotImplementedError


@dataclass
class TypingResult:
    time: int
    accuracy: float
    wpm: float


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
                return TypingResult(time.time_ns() - start, correct / presses, 0)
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

            # case _ if len(key) <= 1 and key.isalpha():
            case _ if len(key) <= 1:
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

    def on_open(self) -> None: ...

    def __len__(self) -> int:
        return len(self.name)

    def __str__(self) -> str:
        return self.name


class StylesTab(Tab):
    def __init__(self):
        super().__init__("Styles")
        self.width = -1
        # self.colours = list(range(40, 48)) + list(range(100, 108))
        self.colours: list[
            tuple[int | str, int | str]
            | tuple[int | str, int | str, int | str, int | str]
        ] = [
            (100, 44, 39, 93),
            (104, 42, 39, 96),
            (40, 41, 39, 91),
            ("48;5;111", "48;5;9", 39, "38;5;26"),
            ("48;5;241", "48;5;250", 39, "38;5;236"),
            ("48;5;16", "48;5;231"),
            ("48;5;16", "48;5;75", 39, "38;5;13"),
            ("48;5;74", "48;5;172", 39, "38;5;166"),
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
                global BACKGROUND_COLOUR, ACCENT_COLOUR, TEXT_NORMAL, TEXT_ACCENT
                c = self.colours[self.selected_colour]
                if len(c) == 2:
                    BACKGROUND_COLOUR, ACCENT_COLOUR = c
                    TEXT_NORMAL, TEXT_ACCENT = 39, 93
                else:
                    BACKGROUND_COLOUR, ACCENT_COLOUR, TEXT_NORMAL, TEXT_ACCENT = c


# class WordSetTab(Tab):
#     def __init__(self):
#         super().__init__("Word Sets")
#         self.word_sets = list(WORD_SETS.keys())
#         self.selected_set = 0

#     def output(self, width: int, height: int) -> list[StyledString]:
#         output = []
#         for i, word_set in enumerate(self.word_sets):
#             if i == self.selected_set:
#                 output.append(
#                     StyledString(
#                         compose_colour(bg=ACCENT_COLOUR)
#                         + word_set
#                         + compose_colour(bg=BACKGROUND_COLOUR)
#                     )
#                 )
#             else:
#                 output.append(StyledString(word_set))
#         return output

#     def input(self, key: str) -> None:
#         match key:
#             case keys.UP:
#                 self.selected_set -= 1
#                 self.selected_set %= len(self.word_sets)
#             case keys.DOWN:
#                 self.selected_set += 1
#                 self.selected_set %= len(self.word_sets)
#             case keys.ENTER:
#                 global WORD_SET, WORD_SET_NAME
#                 WORD_SET = WORD_SETS[self.word_sets[self.selected_set]]
#                 WORD_SET_NAME = self.word_sets[self.selected_set]


class TypeSettingsTab(Tab):
    def __init__(self):
        super().__init__("Typing")
        self.selected_option = 0
        self.options: list[tuple[str, tuple[Any, ...], str]] = [
            ("Word Count", (5, 10, 25, 50), "WORDS"),
            ("Word Set", tuple(WORD_SETS.keys()), "WORD_SET")
        ]

    def output(self, width: int, height: int) -> list[StyledString] | list[str]:
        output: list[StyledString] = []
        for i, option in enumerate(self.options):
            line = StyledString(option[0].ljust(15))

            if i == self.selected_option:
                current = TYPING_SETTINGS.get(option[2])
                # if current is not None and current in option[1]:
                #     current_i = option[1].index(current)
                #     for j, o in enumerate(option[1]):
                #         if j == current_i:
                #             line += StyledString(
                #                 compose_colour(bg=ACCENT_COLOUR)
                #                 + str(o)
                #                 + compose_colour(bg=BACKGROUND_COLOUR)
                #             ).ljust(5)
                #         else:
                #             line += StyledString(o).ljust(5)
                for o in option[1]:
                    if o == current:
                        line += StyledString(
                            compose_colour(bg=ACCENT_COLOUR)
                            + str(o)
                            + compose_colour(bg=BACKGROUND_COLOUR)
                            # o
                        ).ljust(7)
                    else:
                        line += StyledString(o).ljust(7)
            else:
                for o in option[1]:
                    line += StyledString(o).ljust(7)

            output.append(line)
        return output

    def input(self, key: str) -> None:
        match key:
            case keys.UP:
                self.selected_option -= 1
                self.selected_option %= len(self.options)

            case keys.DOWN:
                self.selected_option += 1
                self.selected_option %= len(self.options)

            case keys.LEFT:
                current_option = self.options[self.selected_option]
                current = TYPING_SETTINGS[current_option[2]]
                current_index = current_option[1].index(current)
                new_index = current_index - 1
                new_index %= len(current_option[1])
                TYPING_SETTINGS[current_option[2]] = current_option[1][new_index]

            case keys.RIGHT:
                current_option = self.options[self.selected_option]
                current = TYPING_SETTINGS[current_option[2]]
                current_index = current_option[1].index(current)
                new_index = current_index + 1
                new_index %= len(current_option[1])
                TYPING_SETTINGS[current_option[2]] = current_option[1][new_index]


class SettingsTab(Tab):
    def __init__(self):
        super().__init__("Settings")
        self._o = [""]
        # self.submenus: list[Tab] = [StylesTab(), WordSetTab(), TypeSettingsTab()]
        self.submenus: list[Tab] = [StylesTab(), TypeSettingsTab()]
        self.submenu_position = 0
        self.current_submenu: Tab | None = None

    def output(self, width: int, height: int) -> list[StyledString] | list[str]:
        # return self._o.copy()
        # return []
        if self.current_submenu is None:
            output = []
            for i, submenu in enumerate(self.submenus):
                if i == self.submenu_position:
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
                case keys.UP:
                    self.submenu_position -= 1
                    self.submenu_position %= len(self.submenus)
                case keys.DOWN:
                    self.submenu_position += 1
                    self.submenu_position %= len(self.submenus)
                case keys.ENTER:
                    self.current_submenu = self.submenus[self.submenu_position]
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
        self._reset(random.choices(WORD_SETS[TYPING_SETTINGS["WORD_SET"]], k=TYPING_SETTINGS["WORDS"]))

    def _reset(self, target_sentence: list[str] | None = None):
        self.target_sentence: list[str] = (
            target_sentence if target_sentence is not None else []
        )
        self.current_sentence: list[str] = [""]
        self.start_time = -1
        self.keypresses = 0
        self.correct = 0

        self.result: TypingResult | None = None

    def on_open(self) -> None:
        self._reset(random.choices(WORD_SETS[TYPING_SETTINGS["WORD_SET"]], k=TYPING_SETTINGS["WORDS"]))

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
                prefix = ""
                if not self.target_sentence[i].startswith(word) or (
                    self.target_sentence[i] != word
                    and i + 1 != len(self.current_sentence)
                ):
                    prefix = Format.UNDERLINE
                for j, c in enumerate(word):
                    if j < len(self.target_sentence[i]):
                        if self.target_sentence[i][j] == c:
                            colour = compose_colour(1, 37, bg=BACKGROUND_COLOUR)
                        else:
                            colour = compose_colour(1, 31, bg=BACKGROUND_COLOUR)
                    else:
                        colour = compose_colour(2, 31, bg=BACKGROUND_COLOUR)
                    output += prefix + colour + c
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
                for j, word in enumerate(self.target_sentence):
                    for k, char in enumerate(word):
                        if (
                            k >= len(self.current_sentence[j])
                            or self.current_sentence[j][k] != char
                        ):
                            self.keypresses += 1
                chars_typed = sum(len(word) for word in self.target_sentence)
                average_words = chars_typed / 5
                t = time.time_ns() - self.start_time
                accuracy = self.correct / self.keypresses if self.keypresses > 0 else 1
                self.result = TypingResult(
                    t, accuracy, average_words / (t / 1_000_000_000) * 60 * accuracy
                )
                # wpm = average_words / (t / 1_000_000_000) * 60 * accuracy
                try:
                    with open("typer_stats.json", "r") as f:
                        data = typedload.load(json.load(f), Stats)
                except (FileNotFoundError, json.JSONDecodeError):
                    data = Stats([])
                data.sessions.append(
                    Session(
                        word_set=TYPING_SETTINGS["WORD_SET"],
                        timestamp=time.time_ns(),
                        result=self.result,
                        # wpm=wpm,
                    )
                )
                # print(data)
                with open("typer_stats.json", "w") as f:
                    json.dump(typedload.dump(data), f, indent=4)
            elif (
                i == len(self.target_sentence) - 1
                and len(self.target_sentence) - len(self.current_sentence) == 0
                and len(word) >= len(self.target_sentence[-1])
            ):
                output += compose_colour(bg=ACCENT_COLOUR) + " "
            output += compose_colour(bg=BACKGROUND_COLOUR)
        if len(self.current_sentence) < len(self.target_sentence):
            remaining = self.target_sentence[len(self.current_sentence) :]
            for j, word in enumerate(remaining):
                target_idx = len(self.current_sentence) + j
                prev_word = self.current_sentence[-1]
                # Highlight leading space if current word is already complete/past target
                if j == 0 and len(prev_word) >= len(
                    self.target_sentence[target_idx - 1]
                ):
                    space_bg = ACCENT_COLOUR
                else:
                    space_bg = BACKGROUND_COLOUR
                output += compose_colour(bg=space_bg) + " "
                for c in word:
                    output += compose_colour(bg=BACKGROUND_COLOUR) + c
        output += compose_colour(bg=BACKGROUND_COLOUR)

        return StyledString(output)

    def output(self, width: int, height: int) -> list[StyledString] | list[str]:
        if self.result is not None:
            acc_str = (
                f"{self.result.accuracy * 100:.2f}%"
                if self.result.accuracy is not None
                else "N/A"
            )
            return [
                StyledString(compose_colour(bg=BACKGROUND_COLOUR) + "Test complete!"),
                StyledString(
                    compose_colour(bg=BACKGROUND_COLOUR)
                    + f"Time: {self.result.time / 1_000_000_000:.2f}s"
                ),
                StyledString(
                    compose_colour(bg=BACKGROUND_COLOUR) + f"Accuracy: {acc_str}"
                ),
                StyledString(
                    compose_colour(bg=BACKGROUND_COLOUR)
                    + f"Raw WPM: {self.result.wpm / self.result.accuracy:.2f}"
                ),
                StyledString(
                    compose_colour(bg=BACKGROUND_COLOUR)
                    + f"Adjusted WPM: {self.result.wpm:.2f}"
                ),
                StyledString(
                    compose_colour(bg=BACKGROUND_COLOUR) + "Press enter to reset."
                ),
            ]

        styled = self._make_sentence()
        lines: list[StyledString] = [StyledString(compose_colour(bg=BACKGROUND_COLOUR))]
        current_visible = 0
        active_ansi: list[str] = []

        for token in styled.parts:
            is_ansi = token.startswith("\x1b[")
            if is_ansi:
                if token in ("\x1b[0m", Format.RM_UNDERLINE):
                    active_ansi = [
                        seq for seq in active_ansi if seq != Format.UNDERLINE
                    ]
                    if token == "\x1b[0m":
                        active_ansi.clear()
                else:
                    active_ansi.append(token)
                lines[-1] = lines[-1] + token
                continue

            if current_visible + 1 > width:
                lines[-1] = lines[-1] + compose_colour(bg=BACKGROUND_COLOUR)
                prefix = "".join(active_ansi)
                lines.append(
                    StyledString(compose_colour(bg=BACKGROUND_COLOUR) + prefix + token)
                )
                current_visible = 1
            else:
                lines[-1] = lines[-1] + token
                current_visible += 1

        lines[-1] = lines[-1] + compose_colour(bg=BACKGROUND_COLOUR)
        return lines[:height]

    def input(self, key: str) -> None:
        # for c in key:
        #     print(hex(ord(c)))
        # raise SystemExit
        match key:
            case keys.ENTER:
                if self.result is not None:
                    self._reset(random.choices(WORD_SETS[TYPING_SETTINGS["WORD_SET"]], k=TYPING_SETTINGS["WORDS"]))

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


@dataclass
class Session:
    word_set: str
    timestamp: int
    # wpm: float
    result: TypingResult


@dataclass
class Stats:
    sessions: list[Session]
    average_wpm: float | None = None
    best_wpm: float | None = None
    average_accuracy: float | None = None


class DataTab(Tab):
    stat_file: str = "typer_stats.json"
    graph_size = 8

    def __init__(self):
        self.data: Stats = Stats([])
        super().__init__("Data")
        self.selected_session = 0

    def on_open(self) -> None:
        try:
            with open(self.stat_file, "r") as f:
                self.data = typedload.load(json.load(f), Stats)
        except (FileNotFoundError, json.JSONDecodeError):
            return

        total_wpm = sum(s.result.wpm for s in self.data.sessions)

        self.data.average_wpm = total_wpm / len(self.data.sessions)

        self.data.best_wpm = max(s.result.wpm for s in self.data.sessions)

        total_accuracy = sum(s.result.accuracy for s in self.data.sessions)

        self.data.average_accuracy = total_accuracy / len(self.data.sessions)

        self.data.sessions.sort(key=lambda s: s.timestamp, reverse=True)

    def output(self, width: int, height: int) -> list[StyledString]:
        if len(self.data.sessions) == 0:
            return []
        output: list[StyledString] = []
        # current = StyledString()
        sessions = self.data.sessions
        recent_sessions = sessions[: min(50, len(sessions))]
        max_wpm = max(session.result.wpm for session in recent_sessions)
        bars = [
            StyledString(int(max_wpm / (self.graph_size - 1) * i)).ljust(3)
            for i in range(self.graph_size)
        ]
        for session_num, session in enumerate(recent_sessions[::-1]):
            percentage = session.result.wpm / max_wpm  # from 0 - 1
            # box_size = int(percentage * 8 + 0.5)  # from 0 - 8?
            total_size = int(percentage * (self.graph_size * 8) + 0.5)
            filled_bars = total_size // 8
            extra = total_size % 8
            # size = [8] * filled_bars + [extra]

            for i in range(self.graph_size):
                if session_num == self.selected_session:
                    bars[i] += StyledString(
                        compose_colour(fg=TEXT_ACCENT, bg=BACKGROUND_COLOUR)
                    )
                if i < filled_bars:
                    bars[i] += StyledString("\u2588")
                elif i == filled_bars and extra != 0:
                    bars[i] += StyledString(chr(int(f"258{extra}", 16)))
                else:
                    bars[i] += StyledString(" ")
                bars[i] += StyledString(
                    compose_colour(fg=TEXT_NORMAL, bg=BACKGROUND_COLOUR)
                )

            # current += StyledString(chr(int(f"258{box_size}", 16)))

        output.extend(bars[::-1])

        s = recent_sessions[::-1][self.selected_session]
        output.append(
            StyledString(
                f"{time.strftime("%c", time.localtime(s.timestamp / 1_000_000_000))} - {int(s.result.wpm)} WPM"
            )
        )
        return output

    def input(self, key: str) -> None:
        match key:
            case keys.RIGHT:
                self.selected_session += 1
                self.selected_session %= min(len(self.data.sessions), 50)
            case keys.LEFT:
                self.selected_session -= 1
                self.selected_session %= min(len(self.data.sessions), 50)


def menu():
    tab = 0
    tabs: list[Tab | str] = [TypeTab(), SettingsTab(), DataTab()]

    space = 50
    space_without_separators = space + 1 - len(tabs)
    extra_space = space_without_separators - sum(len(t) for t in tabs)
    extra_space_per_tab = int(extra_space / len(tabs))
    leftover_space = extra_space - extra_space_per_tab * len(tabs)

    width = space
    height = 10

    def show():
        while True:
            o = ""
            o += "\x1bc"
            o += (
                compose_colour(bg=BACKGROUND_COLOUR)
                + "┌"
                + "┬".join(
                    "─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0))
                    for i, t in enumerate(tabs)
                )
                + "┐"
                + "\n"
            )
            o += (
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
                + "\n"
            )
            o += (
                compose_colour(bg=BACKGROUND_COLOUR)
                + "├"
                + "┴".join(
                    "─" * (len(t) + extra_space_per_tab + leftover_space * (i == 0))
                    for i, t in enumerate(tabs)
                )
                + "┤"
                + "\n"
            )

            current_tab = tabs[tab]

            if isinstance(current_tab, Tab):
                output = current_tab.output(width, height)
                if len(output) < height:
                    output.extend(["" for _ in range(height - len(output))])  # type: ignore
            else:
                output = ["" for _ in range(height)]

            for line in output:
                o += (
                    compose_colour(bg=BACKGROUND_COLOUR)
                    + "│"
                    + line[:width].ljust(width)
                    + compose_colour(bg=BACKGROUND_COLOUR)
                    + "│"
                    + "\n"
                )

            o += (
                compose_colour(bg=BACKGROUND_COLOUR)
                + "└"
                + "─" * width
                + "┘"
                + Format.END
            )

            print(o)
            time.sleep(0.05)

    show_thread = Thread(target=show, daemon=True)
    show_thread.start()

    while True:
        # move(0, 0)
        current_tab = tabs[tab]

        key = getkey()
        if not isinstance(key, str):
            continue
        match key:
            case "\x09":
                tab += 1
                tab %= len(tabs)
                current_tab = tabs[tab]
                if isinstance(current_tab, Tab):
                    current_tab.on_open()
            case "\x1b\x5b\x5a":
                tab -= 1
                tab %= len(tabs)
                if isinstance(current_tab, Tab):
                    current_tab.on_open()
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
        #     random.choice(WORDS).capitalize() if i == 0 else random.choice(WORDS)
        #     for i in range(100)
        # ]
        # result = run(words)
        # seconds = result.time / 1000000000
        # raw = len(words) / seconds * 60
        # if result.errorPercentage:
        #     wpm = raw * result.errorPercentage
        # else:
        #     wpm = raw
        # print(f"Test complete in {result.time / 1000000000}s, wpm {wpm} (raw {raw})")
except KeyboardInterrupt:
    pass
