import argparse
import json
from pathlib import Path

if __package__:
    from .assembler import COMMANDS, COMMAND_SIZE
else:
    from assembler import COMMANDS, COMMAND_SIZE


def decode_command(data):
    if len(data) != COMMAND_SIZE:
        raise ValueError("Неполная команда в конце файла")

    word = int.from_bytes(data, "little")
    code = word & 127
    word >>= 7
    for name, (opcode, widths) in COMMANDS.items():
        if opcode == code:
            fields = {}
            for key, bits in zip("BCD", widths):
                fields[key] = word & (2 ** bits - 1)
                word >>= bits
            return name, fields
    raise ValueError(f"Неизвестный код операции {code}")


def execute(program):
    registers = [0] * 32
    memory = {}

    for offset in range(0, len(program), COMMAND_SIZE):
        name, fields = decode_command(program[offset:offset + COMMAND_SIZE])
        b = fields["B"]
        c = fields["C"]

        if name == "LOAD":
            registers[b] = c
        elif name == "READ":
            address = registers[b]
            registers[c] = memory.get(address, 0)
        elif name == "WRITE":
            address = registers[fields["D"]] + c
            memory[address] = registers[b]
        elif name == "POW":
            memory[fields["D"]] = pow(registers[c], registers[b])
    return memory


def main():
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("program", type=Path, help="Файл машинного кода")
    parser.add_argument("output", type=Path, help="Дамп памяти JSON")
    parser.add_argument("start", type=int, help="Первый адрес")
    parser.add_argument("end", type=int, help="Последний адрес включительно")
    args = parser.parse_args()

    if not 0 <= args.start <= args.end:
        parser.error("Адреса должны удовлетворять 0 <= начало <= конец")

    try:
        if args.output.exists() and args.program.samefile(args.output):
            parser.error("Выбери разные файлы для программы и дампа")
        memory = execute(args.program.read_bytes())
        addresses = range(args.start, args.end + 1)
        dump = {address: memory.get(address, 0) for address in addresses}
        args.output.write_text(json.dumps(dump, indent=2), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
