#let pins_pcie = csv("SXM2_1.tsv", delimiter: "\t")

#let hatch = tiling(size: (8pt, 8pt))[
	#place(line(stroke: gray, start: (-2%, 102%), end: (102%, -2%)))
]

#let color_pin(pin) = {
	if pin == "GND" { table.cell(fill: black, text(pin, fill: white)) }
	else if pin == "12V" { table.cell(fill: red, pin) }
	else if pin == "5V" { table.cell(fill: red.lighten(30%), pin) }
	else if "CLK" in pin { table.cell(fill: yellow.lighten(35%), "RF_" + pin) }
	else if "HSi" in pin { table.cell(fill: blue.lighten(45%), pin) }
	else if "HSo" in pin { table.cell(fill: green.lighten(45%), pin) }
	else if pin.at(0) == "J" { table.cell(fill: purple.lighten(45%), pin.slice(1)) }
	else if "RSV" in pin { table.cell(fill: hatch, pin) }
	else if pin == "TMPOV-" { table.cell(fill: orange, text(pin, fill: red.darken(40%))) }
	else { pin } // sideband
}
#let process_pins(pins) = pins.slice(1).enumerate(start: 1).map(
	irow => {
		let (row, pin_row) = irow
		(
			str(row),
			table.vline(stroke: rgb("4D4C5B")),
			..pin_row.map(color_pin)
		)
	}
)


= NVIDIA SXM2 Connector

#{
	set text(size: 10pt)
	show regex(".*-"): it => overline(it.text.slice(0,-1))
	show regex(".*\+"): it => it.text.slice(0,-1)
	table(
		columns: pins_pcie.first().len() + 1,
		stroke: none,
		align: center,
		table.header("", ..pins_pcie.first()),
		table.hline(stroke: rgb("4D4C5B")),
		..process_pins(pins_pcie).flatten()
	)
}
