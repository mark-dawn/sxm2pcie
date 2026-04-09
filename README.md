# SXM2 to PCIe adaper with modular NVLink

Thanks to some recent reverse engineering efforts from chinese hackers we have better pinouts of the SXM2 connector used on eneterprise pasal and volta cards, which tend to be cheaper than other offerings by being end of support.
However most adapter boards on the merket that have NVLink use a motherboard approach with a fixed layout in some weird form factor.

I wanted to make an adapter board in standard pcie form factor that breaks out the NVlink connections over some pci-compatible connector (which should match the rquirements for impedance and signal integrity of nvlink) on the back bracket to experiment with topology and multiple cards easily, dusting off my schematic and pcb skills while also providing some up to date information for the anglophone side of the world.

## Pinout

The pinout is available in two tsv files in `docs/`, which can be compiled in a pdf with nice tables using [typst](https://typst.app/). In the future I might host the docs as a static page.

## I2C comms and cooling

The videocard also exposes a I2C interface as device, from which i suspect a uC controller could get and set fan and power information. Reverse engineering how to talk to it would be cool and useful to have proper fan control and potentially other cool management info. Hopefully by sniffing the same bus on a TITAN V (which uses the same GV100 core) could prove useful. Potentially othe rleads for fan control and configuration could be found by comparing the firmware of the different cards that use the GV100