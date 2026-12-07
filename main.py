from getkey import getkey


def run(target: list[str]):
    current: list[str] = [""]
    while True:
        key = getkey()
        if not isinstance(key, str):
            continue

        print(hex(ord(key)))

        match key:

            case "\x08":
                current[-1] = current[-1][:-1]
                

            case " ":
                current.append("")
                
            case _:
                current[-1] += key
        print(*current)


if __name__ == "__main__":
    run(["Hello", "There"])
