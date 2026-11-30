
import sys
from pathlib import Path

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    PREDEFINED[f"R{i}"] = i

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101"
}


def clean_lines(source):
    lines = []
    for number, line in enumerate(source.splitlines(), 1):
        line = line.split("//")[0].strip().replace(" ", "").replace("\t", "")
        if line:
            lines.append((number, line))
    return lines


def assemble(source):
    lines = clean_lines(source)
    symbols = PREDEFINED.copy()
    instructions = []

    # Pass 1: collect labels
    rom_address = 0
    for number, line in lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if not label or label in symbols:
                raise ValueError(f"Invalid or duplicate label at line {number}: {line}")
            symbols[label] = rom_address
        else:
            instructions.append((number, line))
            rom_address += 1

    # Pass 2: translate instructions
    next_variable = 16
    machine_code = []

    for number, line in instructions:
        if line.startswith("@"):
            symbol = line[1:]
            if symbol.isdigit():
                address = int(symbol)
            else:
                if symbol not in symbols:
                    symbols[symbol] = next_variable
                    next_variable += 1
                address = symbols[symbol]

            if not 0 <= address <= 32767:
                raise ValueError(f"Invalid address at line {number}: {line}")

            machine_code.append(format(address, "016b"))

        else:
            dest = ""
            jump = ""

            if "=" in line:
                dest, line = line.split("=", 1)
                dest = "".join(c for c in "AMD" if c in dest)
                
            if ";" in line:
                comp, jump = line.split(";", 1)
            else:
                comp = line

            if comp not in COMP or dest not in DEST or jump not in JUMP:
                print("DEBUG:", repr(comp), comp in COMP, repr(dest), dest in DEST, repr(jump), jump in JUMP)
                raise ValueError(f"Invalid instruction at line {number}: {line}")
            machine_code.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])

    return machine_code, symbols


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py filename.asm")
        return

    input_file = Path(sys.argv[1])
    source = input_file.read_text(encoding="utf-8")
    machine_code, symbols = assemble(source)

    output_file = input_file.with_suffix(".hack")
    output_file.write_text("\n".join(machine_code) + "\n", encoding="utf-8")

    # K = 44, so save labels and variables.
    predefined_names = set(PREDEFINED)
    user_symbols = {
        name: address for name, address in symbols.items()
        if name not in predefined_names
    }

    symbols_file = input_file.parent / "symbols.txt"
    with symbols_file.open("w", encoding="utf-8") as file:
        for name, address in sorted(user_symbols.items(), key=lambda item: item[1]):
            file.write(f"{name} = {address}\n")

    print(f"Success! Generated: {output_file}")
    print(f"Symbols saved: {symbols_file}")


if __name__ == "__main__":
    main()
