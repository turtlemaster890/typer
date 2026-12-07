import os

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


def run(target: list[str]):
    os.system("cls||clear")

    current: list[str] = [""]
    while True:
        key = getkey()
        if not isinstance(key, str):
            continue

        # print(hex(ord(key)))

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

            case " ":
                if current[-1] != "":
                    current.append("")

            case _:
                current[-1] += key
        move(0, 0)
        print(" " * 1000)
        move(0, 0)
        # print(*current)

        for i, word in enumerate(current):
            if i != 0:
                print("\x1b[1;30;40m ", end="")
            if i >= len(target):
                print(word, end="")
            else:
                if not target[i].startswith(word):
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
                    print(
                        f"\x1b[1;30;40m{target[i][len(target[i]) - rest :]}",
                        end="",
                    )
                if not target[i].startswith(word):
                    print(Format.END, end="")
        print(Format.END, end="")
        print("\x1b[1;30;40m", end="")
        rest = len(target) - len(current)
        if rest > 0:
            for word in target[len(target) - rest :]:
                print(f"\x1b[1;30;40m {word}", end="")
        print(Format.END)


if __name__ == "__main__":
    init()
    run(["Hello", "There", "Bob"])
