# ESP32 Firmware Documentation

Source file: `firmware_esp32.py.py`

## Firmware Purpose

The ESP32 firmware acts as an edge acquisition node for:

- ToF distance sensing.
- HB100 radar analog sampling via ADC.
- Lightweight filtering and normalized motion extraction.
- Serial streaming to Raspberry Pi 5.

## Hardware Configuration in Firmware

- I2C: SDA GPIO21, SCL GPIO22, 400 kHz.
- Radar ADC input: GPIO34.
- ADC width: 12-bit.
- ADC attenuation: 11 dB (extended input range).
- Serial output baud: 115200.

## Implemented Filters

- Median filter on ToF readings for outlier rejection.
- Exponential moving average (EMA) for distance smoothing with faster tracking response.
- Sliding-window RMS filter on radar ADC samples for motion intensity normalization.

## Loop Behavior

1. Read ToF distance.
2. Filter and validate distance; handle no-object sentinel (`-1`).
3. Oversample radar ADC and compute motion intensity.
4. Emit record over serial as `distance,motion_int`.
5. Maintain fixed loop interval (~20 Hz).

## Data Contract with Raspberry Pi 5

- Output frame: integer distance in millimeters and integer motion intensity.
- Header emitted once for parser alignment: `distance,motion_int`.
- Stream is newline-delimited for low-overhead transport.

## Embedded Design Rationale

- Keep ESP32 responsibilities deterministic and lightweight.
- Push computationally heavier analytics (FFT, ML classification) to Raspberry Pi 5.
- Maintain a simple and robust serial protocol for cross-platform integration.
