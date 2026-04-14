; ============================================================
; Fibonacci mit Branches
; Stoppt beim ersten Overflow.
; Ergebnis:
;   R1 = 233 (0xE9)
;   R0 = 144 (0x90)
; ============================================================

; ---------- Initialisierung ----------
SUB R0, R0      ; 0x00  R0 = 0
LDI R1, 1       ; 0x01  R1 = 1

; ---------- loop: 0x03 ----------
SUB R2, R2      ; 0x03  R2 = 0
OR  R2, R0      ; 0x04  R2 = R0
ADD R2, R1      ; 0x05  R2 = R0 + R1

LDI R3, 0x10    ; 0x06  Adresse done
BCS R3          ; 0x08  wenn Overflow -> done

SUB R0, R0      ; 0x09  R0 = 0
OR  R0, R1      ; 0x0A  R0 = alter R1

SUB R1, R1      ; 0x0B  R1 = 0
OR  R1, R2      ; 0x0C  R1 = neuer Fib-Wert

LDI R3, 0x3    ; 0x0D  Adresse loop
JMP R3          ; 0x0F  zurück zu loop

; ---------- done: 0x10 ----------
OR  R0, R0      ; 0x10  NOP / Ende