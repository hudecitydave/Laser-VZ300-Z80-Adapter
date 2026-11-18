# Dead test for the BennVenn SD loader (cartridge version)

`deadtest_sdloader_v4.asm` is a port of **Rhys Weatherley's VZ200/VZ300 dead test** (MIT licence, header retained). It runs as a cartridge image at 4000H, burned into the 28C64 EEPROM of the BennVenn SD loader in place of VZDOS.

It adds:
- VSYNC frequency measurement,
- VZ200/VZ300 detection,
- detection of the memory layout and bank switching of the SD loader RAM.

**Important:** as a cartridge it only starts if the VZ system ROM gets that far, and the ROM needs working RAM at 7800H first. See [docs/diagnosis-notes.md](../../docs/diagnosis-notes.md).
For a machine without working program RAM, use the original dead test as the **system ROM**.

Assemble with `z80asm -o deadtest_sdloader.bin deadtest_sdloader_v4.asm`. The output is padded to 8192 bytes.
