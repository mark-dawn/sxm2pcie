#! /bin/python

import os
import re

nvlink_regex = re.compile(r"NV([0-9]+)([i|o])([0-9]+)([+|-])")
pcie_regex = re.compile(r"HS([o|i])([0-9]+)([+|-])")

pins = []
for connector, pins_file in enumerate(("SXM2_1.tsv", "SXM2_2.tsv"), start=1):
    with open(os.path.join("docs", pins_file)) as pf:
        letters = pf.readline().rstrip().split("\t")
        pins.extend(
            [
                (f"{connector}{letter}{number}", name)
                for number, names in enumerate(pf, start=1)
                for name, letter in zip(names.rstrip().split("\t"), letters)
            ]
        )
out_csv = ",".join(
    (
        "Number",
        "Name",
        "Electrical Type",
        "Graphic Style",
        "Orientation",
        "Number Text Size",
        "Name Text Size",
        "Length",
        "X Position",
        "Y Position",
        "Visible",
        "Unit",
        "Body Style",
    )
)

units = {
    "Power/Sideband": "A",
    "pcie_1": "B",
    "pcie_2": "C",
    **{f"nvlink_{i}": u for i, u in enumerate("DEFGHI", start=1)}
}

unit_pos = {
    u: (0, 0) for u in "ABCDEFGHI"
}

nvlink_reorder = [3, 2, 5, 4, 1, 0]

def process_pin(num: str, name: str):
    stuff = "50","50","150"
    side = "Left"
    type = "Passive"
    unit = "A"
    xshift = 0
    if match := pcie_regex.match(name):
        direction, lane, sign = match.groups()
        unit = units[f"pcie_{int(lane) // 8 + 1}"]
        name = f"~{{{name}}}" if sign == '-' else name
        type = "Input" if direction == 'i' else "Output"
        graphic = "Inverted" if sign == '-' else "Line"
    elif match := nvlink_regex.match(name):
        channel, direction, lane, sign = match.groups()
        unit = units[f"nvlink_{int(channel) + 1}"]
        name = f"~{{{name}}}" if sign == '-' else name
        type = "Input" if direction == 'i' else "Output"
        graphic = "Inverted" if sign == '-' else "Line"
    elif name in ("12V", "5V"):
        xshift = -600 if len(name) > 2 else -1200
        unit_name = "Power/Sideband"
        type = "Power input"
        graphic = "Line"
        side = "Down"
        unit = units[unit_name]
    elif "CLK" in name:
        graphic = "Clock"
        if name[-1] == '-':
            graphic = "Inverted clock"
        elif name[:3] == "I2C":
            name = "I2C_" + name[3:]
        if "NV" in name:
            unit = "nvlink_1"
        elif "HS" in name:
            unit = "pcie_1"
        else:
            unit ="Power/Sideband"
        name = f"~{{{name}}}" if name[-1] == '-' else name
        unit = units[unit]
        type = "Input"
    elif name == "GND":
        xshift = 600
        side = "Up"
        graphic = "Line"
        if num[0] == '1' and int(num[2:]) > 14:
            type = "Power input"
        elif num[0] == '1' and int(num[2:]) <= 14:
            unit = units[f"pcie_{(1, 0)[int(num[2:]) // 8] + 1}"]
            type = "Passive"
        elif num[0] == '2':
            unit = units[f"nvlink_{nvlink_reorder[int(num[2:]) // 7] + 1}"]
            type = "Passive"
    else:
        if name[0] == "J":
            name = "JTAG_" + name[1:]
        elif name[:3] == "I2C":
            name = "I2C_" + name[3:]
        graphic = "Inverted" if name[-1] == '-' else "Line"
        name = f"~{{{name[:-1]}}}" if name[-1] == '-' else name
    x, y = unit_pos[unit]
    unit_pos[unit] = (x, y + 100)
    return ",".join(map(lambda str: f'"{str}"', (
        num,
        name,
        type,
        graphic,
        side,
        *stuff,
        str(x + xshift), str(y),
        "True",
        unit,
        "ALL"
    )))

with open("SXM2_pins.csv", 'w') as csv:
    csv.write("\n".join((out_csv, *map(lambda pin: process_pin(*pin), pins))))
