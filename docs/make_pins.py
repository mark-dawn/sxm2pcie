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
                (f"{connector}_{letter}{number}", name)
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

def process_pin(num, name):
    stuff = "50","50","150"
    x, y = "0", "0"
    if match := pcie_regex.match(name):
        direction, lane, sign = match.groups()
        unit = units[f"pcie_{int(lane) // 8 + 1}"]
        definition = (num, f"~{{{name}}}" if sign == '-' else name, "Input" if direction == 'i' else "Output", "Inverted" if sign == '-' else "Line", *stuff, x, y, "True", unit, "ALL")
    elif match := nvlink_regex.match(name):
        channel, direction, lane, sign = match.groups()
        unit = units[f"nvlink_{int(channel) + 1}"]
        definition = (num, f"~{{{name}}}" if sign == '-' else name, "Input" if direction == 'i' else "Output", "Inverted" if sign == '-' else "Line", *stuff, x, y, "True", unit, "ALL")
    elif name in ("12V", "5V"):
        unit_name = "Power/Sideband"
        definition = (num, name, "Power input", "Line", "Down", *stuff, x, y, "True", units[unit_name], "ALL")
    if "CLK" in name:
        graphic = "Clock"
        if name[-1] == '-':
            graphic = "Inverted " + graphic
        elif name[:3] == "I2C":
            name = "I2C_" + name[3:]
        if "NV" in name:
            unit = "nvlink_1"
        elif "HS" in name:
            unit = "pcie_1"
        else:
            unit ="Power/Sideband"
        definition = (num, f"~{{{name}}}" if name[-1] == '-' else name, "Input", graphic, *stuff, x, y, "True", units[unit], "ALL")
    else:
        if name[0] == "J":
            name = "JTAG_" + name[1:]
        elif name[:3] == "I2C":
            name = "I2C_" + name[3:]
        graphic = ""
        if name[-1] == '-':
            graphic += "Inverted"
        definition = (num, f"~{{{name[:-1]}}}" if name[-1] == '-' else name, "Passive",  graphic if graphic else "Line", "Left", *stuff, x, y, "True", "A", "ALL")
    return ",".join(definition)


print("\n".join((out_csv, *map(lambda pin: process_pin(*pin), pins))))
