import os
import random
import time
from dataclasses import dataclass

from colorama import init
from getkey import getkey


def move(x: int, y: int):
    print(f"\033[{y};{x}H")


class Format:
    END = "\x1b[0m"
    UNDERLINE = "\x1b[4m"
    BLINK = "\x1b[5m"
    STRIKE = "\x1b[9m"

    RM_UNDERLINE = "\x1b[24m"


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
                            background = 40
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
                for i, word in enumerate(target):
                    for j, char in enumerate(word):
                        if j >= len(current[i]) or current[i][j] != char:
                            presses += 1
                return TypingResult(time.time_ns() - start, correct / presses)
        print(Format.END, end="")
        print("\x1b[1;30;40m", end="")
        rest = len(target) - len(current)
        if rest > 0:
            for i, word in enumerate(target[len(target) - rest :]):
                if i == 0 and len(current[-1]) >= len(
                    target[i + len(current) - 1]
                ):
                    background = "100"
                else:
                    background = 40
                print(f"\x1b[1;30;{background}m ", end="")
                for c in word:
                    print(f"\x1b[1;30;40m{c}", end="")
        print(Format.END)

        key = getkey()
        if not isinstance(key, str):
            continue

        # print(hex(ord(key)))
        print(hex(ord(key)))

        match key:

            case "\x08":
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

            case _:
                if len(key) > 1:
                    continue
                if ord("A") <= ord(key) <= ord("z"):
                    current[-1] += key
                    if start == -1:
                        start = time.time_ns()
                    presses += 1
                    if len(current[-1]) > len(target[len(current) - 1]) or current[-1][-1] == target[len(current) - 1][len(current[-1]) - 1]:
                        correct += 1
                else:
                    continue


WORDS = ["print", "hello", "party", "dance", "sing", "music", "gym", "programming"]

if __name__ == "__main__":
    init()
    words = [
            random.choice(WORDS).capitalize() if i == 0 else random.choice(WORDS)
            for i in range(10)
        ]
    result = run(
        words
    )
    seconds = result.time / 1000000000
    raw = len(words) / seconds * 60
    if result.errorPercentage:
        wpm = raw * result.errorPercentage
    else:
        wpm = raw
    print(f"Test complete in {result.time / 1000000000}s, wpm {wpm} (raw {raw})")