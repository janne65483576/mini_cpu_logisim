import re
import sys
from pathlib import Path

# ChatGPT bester Mann 

# ============================================================
# ISA Definition
# ============================================================

REGISTERS = {
    "R0": 0,
    "R1": 1,
    "R2": 2,
    "R3": 3,
}

ALU_OPS = {
    "ADD": 0b00,
    "SUB": 0b01,
    "OR":  0b10,
    "AND": 0b11,
}

MEM_OPS = {
    "LOAD":  0b00,
    "STORE": 0b01,
}

JMP_OPS = {
    "JMP": 0b00,
    "BCS": 0b01,
    "BZS":  0b10,
}

CATEGORY = {
    "ALU": 0b00,
    "MEM": 0b01,
    "JMP": 0b10,
    "IMM": 0b11,
}

IMM_OPS = {
    "LDI": 0b00,
}

# ============================================================
# Hilfsfunktionen
# ============================================================

def strip_comment(line: str) -> str:
    """
    Entfernt Kommentare:
      ; Kommentar
      # Kommentar
    """
    line = line.split(";")[0]
    line = line.split("#")[0]
    return line.strip()


def parse_register(token: str) -> int:
    token = token.strip().upper()
    if token not in REGISTERS:
        raise ValueError(f"Ungültiges Register: {token}")
    return REGISTERS[token]


def parse_memory_operand(token: str) -> int:
    token = token.strip().upper()
    m = re.fullmatch(r"\[(R[0-3])\]", token)
    if not m:
        raise ValueError(f"Ungültiger Speicheroperand: {token} (erwartet [R0]..[R3])")
    return parse_register(m.group(1))


def parse_immediate8(token: str) -> int:
    """
    8-Bit Immediate (0..255)
    Unterstützt:
      42
      0b101010
      0x2A
    """
    token = token.strip().lower()

    if token.startswith("0b"):
        value = int(token, 2)
    elif token.startswith("0x"):
        value = int(token, 16)
    else:
        value = int(token, 10)

    if not (0 <= value <= 0xFF):
        raise ValueError(f"Immediate außerhalb des 8-Bit Bereichs (0..255): {value}")

    return value


def encode_instruction(category: int, op: int, rx: int, ry: int) -> int:
    """
    KORREKTES Format laut deiner ISA:
    [ry(2)][rx(2)][op(2)][cat(2)]

    bit 7..6 = ry
    bit 5..4 = rx
    bit 3..2 = op
    bit 1..0 = category
    """
    return ((ry & 0b11) << 6) | ((rx & 0b11) << 4) | ((op & 0b11) << 2) | (category & 0b11)


def encode_ldi(rx: int) -> int:
    """
    LDI Instruktionsbyte:
    [00][rx][op=00][cat=IMM=11]

    Beispiel:
      LDI R0, imm  -> 00000011 = 0x03
      LDI R1, imm  -> 00010011 = 0x13
      LDI R2, imm  -> 00100011 = 0x23
      LDI R3, imm  -> 00110011 = 0x33
    """
    return encode_instruction(CATEGORY["IMM"], IMM_OPS["LDI"], rx, 0b00)


# ============================================================
# Assembler
# ============================================================

def assemble_line(line: str):
    """
    Gibt IMMER 2 Bytes zurück:
      - normale Instruktionen -> [instr, 0x00]
      - LDI -> [instr, imm8]
    """
    line = strip_comment(line)
    if not line:
        return []

    parts = re.split(r"[,\s]+", line.strip())
    parts = [p for p in parts if p]

    mnemonic = parts[0].upper()

    # ---------- ALU ----------
    if mnemonic in ALU_OPS:
        if len(parts) != 3:
            raise ValueError(f"{mnemonic} erwartet: {mnemonic} Rx, Ry")

        rx = parse_register(parts[1])
        ry = parse_register(parts[2])

        instr = encode_instruction(CATEGORY["ALU"], ALU_OPS[mnemonic], rx, ry)
        return [instr, 0x00]

    # ---------- LOAD ----------
    if mnemonic == "LOAD":
        if len(parts) != 3:
            raise ValueError("LOAD erwartet: LOAD Rx, [Ry]")

        rx = parse_register(parts[1])
        ry = parse_memory_operand(parts[2])

        instr = encode_instruction(CATEGORY["MEM"], MEM_OPS["LOAD"], rx, ry)
        return [instr, 0x00]

    # ---------- STORE ----------
    if mnemonic == "STORE":
        if len(parts) != 3:
            raise ValueError("STORE erwartet: STORE Rx, [Ry]")

        rx = parse_register(parts[1])
        ry = parse_memory_operand(parts[2])

        instr = encode_instruction(CATEGORY["MEM"], MEM_OPS["STORE"], rx, ry)
        return [instr, 0x00]

    # ---------- Sprünge ----------
    if mnemonic in JMP_OPS:
        if len(parts) != 2:
            raise ValueError(f"{mnemonic} erwartet: {mnemonic} Rx")

        rx = parse_register(parts[1])

        instr = encode_instruction(CATEGORY["JMP"], JMP_OPS[mnemonic], rx, 0)
        return [instr, 0x00]

    # ---------- LDI ----------
    if mnemonic == "LDI":
        if len(parts) != 3:
            raise ValueError("LDI erwartet: LDI Rx, imm8")

        rx = parse_register(parts[1])
        imm = parse_immediate8(parts[2])

        instr = encode_ldi(rx)
        return [instr, imm]

    raise ValueError(f"Unbekannter Befehl: {mnemonic}")

def assemble_text(asm_text: str):
    machine_code = []

    for line_no, line in enumerate(asm_text.splitlines(), start=1):
        clean = strip_comment(line)
        if not clean:
            continue

        try:
            bytes_out = assemble_line(line)
            machine_code.extend(bytes_out)
        except Exception as e:
            raise ValueError(f"Fehler in Zeile {line_no}: {line}\n  -> {e}")

    return machine_code


# ============================================================
# Ausgabe
# ============================================================

def write_binary(machine_code, output_file):
    with open(output_file, "wb") as f:
        f.write(bytes(machine_code))

# ============================================================
# Main
# ============================================================

def main():
    if len(sys.argv) != 2:
        script = Path(sys.argv[0]).name
        print(f"Benutzung: python {script} <input.asm>", file=sys.stderr)
        print("Fehler: Es muss genau 1 Assembler-File angegeben werden.", file=sys.stderr)
        sys.exit(1)

    input_file = Path(sys.argv[1])

    if not input_file.exists():
        print(f"Fehler: Datei nicht gefunden: {input_file}", file=sys.stderr)
        sys.exit(1)

    if not input_file.is_file():
        print(f"Fehler: Kein gültiges File: {input_file}", file=sys.stderr)
        sys.exit(1)

    output_file = input_file.with_suffix(".bin")

    try:
        asm_text = input_file.read_text(encoding="utf-8")
        machine_code = assemble_text(asm_text)

        write_binary(machine_code, output_file)

        print(f"BIN-Datei erzeugt: {output_file}")

    except Exception as e:
        print(f"Assembler-Fehler:\n{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
