""" 
Checks connections and pin assignments in the hardware config file. 
To be used before entering the main control loop.
"""

from config.constants import HARDWARE_CONFIG

MAX_DEVICES_SPI = 2

# 1. Check for overlapping pin assignments
def check_pins() -> None:
    """ Checks for overlapping pin assignments. Raises RuntimeError if conflict a is found. """
    taken_pins = {}

    for protocol in ("spi", "uart"):
        definitions = HARDWARE_CONFIG["definitions"].get(protocol, {})
        for bus in HARDWARE_CONFIG[f"{protocol}_buses"]:
            if bus not in definitions:
                raise RuntimeError(f"Undefined {protocol} bus: {bus}")
            for name, pin in definitions[bus]["pins"].items():
                if pin in taken_pins:
                    raise RuntimeError(f"Pin conflict on pin {pin}: {bus}.{name} and {taken_pins[pin]}")
                taken_pins[pin] = f"{bus}.{name}"

    for device in ("fsr", "emg"):
        pin = HARDWARE_CONFIG[f"{device}_cs_pin"]
        if pin is None:
            raise RuntimeError(f"Undefined CS pin for {device}")
        if pin in taken_pins:
            raise RuntimeError(f"Pin conflict on pin {pin}: {device}.cs and {taken_pins[pin]}")
        taken_pins[pin] = f"{device}.cs"

    # BMS
    # TODO: Once BMS is implemented

    print("Pin assignment checks passed")


# Check protocol + bus declarations against usage across hardware modules
def check_protocols() -> None:
    defined_protocols = set(HARDWARE_CONFIG["spi_buses"] + HARDWARE_CONFIG["uart_buses"])
    used_protocols = set()

    # 1. Check if protocols defined
    for device, protocol in (("emg", "spi"), ("fsr", "spi"), ("maestro", "uart")):
        bus = HARDWARE_CONFIG[f"{device}_{protocol}"]
        if bus not in HARDWARE_CONFIG[f"{protocol}_buses"] or bus not in HARDWARE_CONFIG["definitions"].get(protocol, {}):
            raise RuntimeError(f"Undefined {protocol} for {device}: {bus}")
        used_protocols.add(bus)
    # BMS
    # TODO: Once BMS is implemented

    # 2. Check for any unused declared protocols
    if used_protocols != defined_protocols:
        raise RuntimeError(f"Unused protocol(s) declared in hardware config: {defined_protocols - used_protocols}")

    # 3. Check for overlapping cs pins for SPI
    for device in ("emg", "fsr"):
        bus = HARDWARE_CONFIG[f"{device}_spi"]
        cs = HARDWARE_CONFIG[f"{device}_cs"]
        if cs not in HARDWARE_CONFIG["definitions"]["spi"][bus].get("cs_pins", {}):
            raise RuntimeError(f"Invalid SPI CS assignment for {device}: {bus}.{cs}")
    if HARDWARE_CONFIG["emg_cs_pin"] == HARDWARE_CONFIG["fsr_cs_pin"]:
        raise RuntimeError(f"EMG and FSR conflict on pin {HARDWARE_CONFIG["emg_cs_pin"]}")
    
    print("Protocol setup checks passed")


# 3. Check safety constraints

# 4. Check communication rates for each module

if __name__ == "__main__":
    check_protocols()
    check_pins()
