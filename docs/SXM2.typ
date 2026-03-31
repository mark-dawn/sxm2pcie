#let pins_pcie = csv("SXM2_1.tsv", delimiter: "\t")
#let pins_nvlk = csv("SXM2_2.tsv", delimiter: "\t")

#let hatch(linecolor, bgcolor) = tiling(size: (8pt, 8pt))[
	#place(square(fill: bgcolor, width: 102%, height: 102%))
	#place(line(stroke: linecolor, start: (-2%, 102%), end: (102%, -2%)))
]

#let color_pin(pin) = {
	if pin == "GND" { table.cell(fill: black, text(pin, fill: white)) }
	else if pin == "12V" { table.cell(fill: red, pin) }
	else if pin == "5V" { table.cell(fill: red.lighten(30%), pin) }
	else if "I2C" in pin { table.cell(fill: purple.lighten(65%), pin.slice(3)) }
	else if "CLK" in pin { table.cell(fill: yellow.lighten(35%), pin) }
	else if pin.contains(regex("(NV\d|HS)i.*")) {
		let (type, lane) = pin.match(regex("(NV|HS)\d?i([0-9]+)[+-]")).captures
		let maxlane = if type == "NV" { 8 } else { 16 }
		table.cell(fill: blue.lighten(9% * (1 + 10 * float(lane) / maxlane)), pin)
	}
	else if pin.contains(regex("(NV\d|HS)o.*")) {
		let (type, lane) = pin.match(regex("(NV|HS)\d?o([0-9]+)[+-]")).captures
		let maxlane = if type == "NV" { 8 } else { 16 }
		table.cell(fill: green.lighten(9% * (1 + 10 * float(lane) / maxlane)), pin)
	}
	else if pin.at(0) == "J" { table.cell(fill: hatch(gray, purple.lighten(85%)), pin.slice(1)) }
	else if "RSV" in pin { table.cell(fill: hatch(gray, white), pin) }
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
== Connector 1
#{
	set text(size: 9pt)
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

== Connector 2
#{
	set text(size: 9pt)
	show regex(".*-"): it => overline(it.text.slice(0,-1))
	show regex(".*\+"): it => it.text.slice(0,-1)
	table(
		columns: pins_nvlk.first().len() + 1,
		stroke: none,
		align: center,
		table.header("", ..pins_nvlk.first()),
		table.hline(stroke: rgb("4D4C5B")),
		..process_pins(pins_nvlk).flatten()
	)
}
