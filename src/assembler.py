import argparse
import csv


# Для каждой команды храним код A и размеры полей B, C, D в битах.
COMMANDS = {
    "LOAD": (72, (5, 21)),
    "READ": (16, (5, 5)),
    "WRITE": (37, (5, 14, 5)),
    "POW": (56, (5, 5, 23)),
}


def parse_command(row):
    name = row[0].strip().upper()
    if name not in COMMANDS:
        raise ValueError(f"Неизвестная команда «{name}»")

    code, widths = COMMANDS[name]
    if len(row) - 1 != len(widths):
        raise ValueError(f"{name} ожидает {len(widths)} аргумента")

    fields = {"A": code}
    for key, raw, bits in zip("BCD", row[1:], widths):
        if not raw.strip().isdecimal():
            raise ValueError(f"Поле {key} требует целого числа от 0")
        value = int(raw)
        maximum = 2 ** bits - 1
        if value > maximum:
            raise ValueError(f"Поле {key} должно быть от 0 до {maximum}")
        fields[key] = value
    return fields


def assemble(path):
    program = []
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        try:
            for row in reader:
                if row:
                    program.append(parse_command(row))
        except (ValueError, csv.Error) as error:
            raise ValueError(f"Строка {reader.line_num}. {error}") from error
    return program


def main():
    parser = argparse.ArgumentParser(description="Ассемблер УВМ,py вариант 27")
    parser.add_argument("source", help="Исходная программа CSV")
    parser.add_argument("output", help="Путь к бинарному файлу для этапа 2")
    parser.add_argument("--test", action="store_true", help="Показать поля")
    args = parser.parse_args()

    try:
        program = assemble(args.source)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if args.test:
        for command in program:
            print(", ".join(f"{k}={v}" for k, v in command.items()))
    else:
        print(f"Разобрано команд — {len(program)}. Запись файла на этапе 2.")


if __name__ == "__main__":
    main()
