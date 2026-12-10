import argparse
import csv
from pathlib import Path


COMMAND_SIZE = 5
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


def encode_command(fields):
    word = fields["A"] | (fields["B"] << 7) | (fields["C"] << 12)
    if "D" in fields:
        shift = 26 if fields["A"] == COMMANDS["WRITE"][0] else 17
        word |= fields["D"] << shift
    return word.to_bytes(COMMAND_SIZE, "little")


def main():
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 27")
    parser.add_argument("source", type=Path, help="Исходная программа CSV")
    parser.add_argument("output", type=Path, help="Двоичный файл результата")
    parser.add_argument("--test", action="store_true", help="Показать байты")
    args = parser.parse_args()

    try:
        program = assemble(args.source)
        if args.output.exists() and args.source.samefile(args.output):
            parser.error("Укажи разные файлы для исходника и результата")
        commands = [encode_command(fields) for fields in program]
        size = args.output.write_bytes(b"".join(commands))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if args.test:
        for command in commands:
            print(", ".join(f"0x{byte:02X}" for byte in command))
    print(f"Размер файла в байтах — {size}")


if __name__ == "__main__":
    main()
