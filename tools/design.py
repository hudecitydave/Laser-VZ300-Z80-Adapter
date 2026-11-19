# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
# Single source of truth: parts, footprints, placement, netlist.
# Board-local coordinates: x to the right, y towards the REAR of the VZ300 (up in view).
# KiCad coordinates: X = 100 + x, Y = 100 + H - y  (KiCad Y grows downwards).

W, H = 74.0, 48.0
XMIN, YMIN = 3.0, 1.2   # left edge clears the ROM, front edge clears GA003
def K(x, y):
    return (100.0 + x, 100.0 + H - y)

FPL = "C:/Program Files/KiCad/9.0/share/kicad/footprints/"

Z80_PINS = {1:'A11',2:'A12',3:'A13',4:'A14',5:'A15',6:'CLK',7:'D4',8:'D3',9:'D5',10:'D6',
    11:'VCC',12:'D2',13:'D7',14:'D0',15:'D1',16:'nINT',17:'nNMI',18:'nHALT',19:'nMREQ',20:'nIORQ',
    21:'nRD',22:'nWR',23:'nBUSACK',24:'nWAIT',25:'nBUSRQ',26:'nRESET',27:'nM1',28:'nRFSH',29:'GND',
    30:'A0',31:'A1',32:'A2',33:'A3',34:'A4',35:'A5',36:'A6',37:'A7',38:'A8',39:'A9',40:'A10'}

SRAM_PINS = {1:'GND',2:'A12',3:'A7',4:'A6',5:'A5',6:'A4',7:'A3',8:'A2',9:'A1',10:'A0',
    11:'D0',12:'D1',13:'D2',14:'GND',15:'D3',16:'D4',17:'D5',18:'D6',19:'D7',20:'nRAMCE',
    21:'A10',22:'nRD',23:'A11',24:'A9',25:'A8',26:'A13',27:'nWR',28:'VCC'}

# 74HCT151: 1 I3 2 I2 3 I1 4 I0 5 Z 6 /Z 7 /E 8 GND 9 S2 10 S1 11 S0 12 I7 13 I6 14 I5 15 I4 16 VCC
MUX_PINS = {1:'AND_A12A11',2:'GND',3:'GND',4:'GND',5:None,6:'nRAMCE',7:'nMREQ',8:'GND',
    9:'A15',10:'A14',11:'A13',12:'GND',13:'GND',14:'NAND_A12A11',15:'VCC',16:'VCC'}

# 74HCT00: gate1 1,2->3  gate2 4,5->6  gate3 9,10->8  gate4 12,13->11
NAND_PINS = {1:'A12',2:'A11',3:'NAND_A12A11',4:'NAND_A12A11',5:'NAND_A12A11',6:'AND_A12A11',
    7:'GND',8:None,9:'GND',10:'GND',11:None,12:'GND',13:'GND',14:'VCC'}

# 74ACT163: 1 /SR 2 CP 3 P0 4 P1 5 P2 6 P3 7 CEP 8 GND 9 /PE 10 CET 11 Q3 12 Q2 13 Q1 14 Q0 15 TC 16 VCC
DIV5_PINS = {1:'VCC',2:'SYSCLK',3:'GND',4:'GND',5:'VCC',6:'VCC',7:'VCC',8:'GND',9:'DIV5_Q3',
    10:'VCC',11:'DIV5_Q3',12:None,13:'CPUCLK_RAW',14:None,15:None,16:'VCC'}
DIV4_PINS = {1:'VCC',2:'SYSCLK',3:'GND',4:'GND',5:'GND',6:'GND',7:'VCC',8:'GND',9:'VCC',
    10:'VCC',11:None,12:None,13:'PALCLK_RAW',14:None,15:None,16:'VCC'}

PARTS = [
 # ref, lib, footprint, x, y (pin-1 / centre, board-local), rot, pinmap, value
 ('P1','Package_DIP','DIP-40_W15.24mm', 5.87, 2.5, 90, Z80_PINS, 'Stecker 2x20 Praezision'),
 ('U1','Package_DIP','DIP-40_W15.24mm_Socket', 5.87, 5.04, 90, Z80_PINS, 'Z80 (Sockel DIP-40)'),
 ('U2','Package_DIP','DIP-28_W15.24mm_Socket', 5.87, 26.122, 90, SRAM_PINS, '62256 (Sockel DIP-28)'),
 ('U3','Package_DIP','DIP-16_W7.62mm', 42.192, 42.886, 0, MUX_PINS, '74HCT151'),
 ('U4','Package_DIP','DIP-14_W7.62mm', 52.86, 42.886, 0, NAND_PINS, '74HCT00'),
 ('U5','Package_DIP','DIP-16_W7.62mm', 63.528, 42.886, 0, DIV5_PINS, '74ACT163'),
 ('U6','Package_DIP','DIP-16_W7.62mm', 60.48, 20.534, 0, DIV4_PINS, '74ACT163'),
 ('C1','Capacitor_SMD','C_0805_2012Metric', 32.5, 23.15, 0, {1:'VCC',2:'GND'}, '100nF'),
 ('C2','Capacitor_SMD','C_0805_2012Metric', 6.5, 46.0, 0, {1:'VCC',2:'GND'}, '100nF'),
 ('C3','Capacitor_SMD','C_0805_2012Metric', 46.0, 46.0, 0, {1:'VCC',2:'GND'}, '100nF'),
 ('C4','Capacitor_SMD','C_0805_2012Metric', 56.67, 46.0, 0, {1:'VCC',2:'GND'}, '100nF'),
 ('C5','Capacitor_SMD','C_0805_2012Metric', 67.34, 46.0, 0, {1:'VCC',2:'GND'}, '100nF'),
 ('C6','Capacitor_SMD','C_0805_2012Metric', 58.0, 15.0, 90, {1:'VCC',2:'GND'}, '100nF'),
 ('C7','Capacitor_SMD','C_1206_3216Metric', 11.0, 46.0, 0, {1:'VCC',2:'GND'}, '10uF'),
 ('R1','Resistor_SMD','R_0805_2012Metric', 58.0, 19.0, 90, {1:'SYSCLK',2:'GND'}, '10k'),
 ('R2','Resistor_SMD','R_0805_2012Metric', 58.0, 11.0, 90, {1:'CPUCLK_RAW',2:'CLK'}, '33R'),
 ('R3','Resistor_SMD','R_0805_2012Metric', 58.0, 7.0, 90, {1:'PALCLK_RAW',2:'PALCLK'}, '33R'),
 ('J2','Connector_PinHeader_2.54mm','PinHeader_1x03_P2.54mm_Vertical', 71.402, 10.374, 0, {1:'SYSCLK',2:'PALCLK',3:'GND'}, 'Takt'),
]

POWER = {'VCC', 'GND'}
