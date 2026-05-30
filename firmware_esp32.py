# =============================================================================
# main.py — ESP32 EV Collision Warning: ToF + HB100 Radar Sensor Fusion
# =============================================================================
# Hardware:
#   VL53L0X  → I2C: SDA=GPIO21, SCL=GPIO22
#   HB100    → ADC: GPIO34 (via LM358 amplifier)
#
# Serial output format (115200 baud, newline-terminated):
#   distance,motion_int
#   - distance   : filtered ToF distance in mm  (integer, -1 = no object)
#   - motion_int : radar motion intensity scaled integer (0–2000)
#                  = int(normalised_motion * 2000)
#
# Changelog v1.1:
#   - Output format changed from float (0.0–1.0) to integer (0–2000)
#   - TOF_WINDOW_SIZE reduced from 7 → 5 for faster object detection
#   - RMS normalisation divisor reduced from ADC_MAX*0.5 → ADC_MAX*0.15
#     for improved sensitivity to small/slow movements
#   - RADAR_WINDOW_SIZE reduced from 32 → 20 for tighter temporal response
#   - EMA alpha increased from 0.35 → 0.45 for quicker distance tracking
#   - INVALID_THRESHOLD reduced from 5 → 3 for faster no-object declaration
# =============================================================================

import time
import math
from machine import I2C, Pin, ADC
import vl53l0x

# ═══════════════════════════════════════════════════════════════════════════════
# ── Configuration ─────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

# I2C
I2C_ID   = 0
SDA_PIN  = 21
SCL_PIN  = 22
I2C_FREQ = 400_000  # 400 kHz Fast Mode

# ADC (HB100 radar via LM358)
RADAR_PIN   = 34
ADC_ATTEN   = ADC.ATTN_11DB    # 0–3.6 V range
ADC_WIDTH   = ADC.WIDTH_12BIT  # 12-bit resolution (0–4095)
ADC_VREF_MV = 3300             # mV reference (ESP32 approx.)
ADC_MID     = 2048             # midpoint for AC-coupled signal

# Filtering
# Reduced from 7 → 5: faster spike rejection with acceptable stability
TOF_WINDOW_SIZE   = 5
# Reduced from 32 → 20: tighter RMS window for quicker motion response
RADAR_WINDOW_SIZE = 20

# Output scaling: motion float (0.0–1.0) → integer (0–2000)
MOTION_SCALE = 2000

# Timing
LOOP_PERIOD_MS = 50      # ~20 Hz loop rate
SERIAL_BAUD    = 115200

# Invalid distance sentinel
NO_OBJECT = -1


# ═══════════════════════════════════════════════════════════════════════════════
# ── Filters ───────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

class MedianFilter:
    """
    Sliding-window median filter.
    Rejects spike outliers (e.g. VL53L0X crosstalk bursts).
    None values are excluded from the window before computing median.
    Window size reduced to 5 for faster edge response.
    """
    def __init__(self, size):
        self._size = size
        self._buf  = [None] * size
        self._idx  = 0

    def update(self, value):
        """Push a new value (can be None) and return the filtered median."""
        self._buf[self._idx] = value
        self._idx = (self._idx + 1) % self._size

        valid = [v for v in self._buf if v is not None]
        if not valid:
            return None
        if len(valid) < 3:
            return valid[-1]  # not enough data yet, return latest

        valid.sort()
        mid = len(valid) // 2
        if len(valid) % 2 == 1:
            return valid[mid]
        else:
            return (valid[mid - 1] + valid[mid]) // 2


class EMAFilter:
    """
    Exponential Moving Average filter.
    alpha increased to 0.45 for quicker distance tracking while
    still smoothing out quantisation noise.
    alpha closer to 1 → faster response; closer to 0 → smoother output.
    """
    def __init__(self, alpha=0.45):
        self._alpha = alpha
        self._value = None

    def update(self, value):
        if value is None:
            return self._value  # hold last good value
        if self._value is None:
            self._value = value
        else:
            self._value = self._alpha * value + (1 - self._alpha) * self._value
        return int(round(self._value))


class RMSFilter:
    """
    Sliding-window RMS (Root Mean Square) of AC radar signal.
    AC-couples the signal by subtracting the window mean, then computes RMS.

    Sensitivity improvement:
      Normalisation changed from (adc_max * 0.5) → (adc_max * 0.15).
      The LM358 stage typically produces a Doppler AC swing well below
      50% of full-scale for typical vehicle/pedestrian velocities, so the
      previous divisor underscaled real-world motion. Using 15% of full-scale
      maps normal movement to meaningful output values without clipping on
      large signals (clamp is still applied).

    Output is scaled to integer 0–2000 by the caller via MOTION_SCALE.
    """
    def __init__(self, size, adc_max=4095):
        self._size    = size
        # Sensitivity divisor: lowered to 15% of ADC full-scale
        # (previously 50%). Adjust SENSITIVITY_DIVISOR if overdriving occurs.
        self._divisor = float(adc_max) * 0.15
        self._buf     = [ADC_MID] * size
        self._idx     = 0

    def update(self, raw_adc):
        self._buf[self._idx] = raw_adc
        self._idx = (self._idx + 1) % self._size

        # Remove DC offset (mean) to isolate the Doppler AC component
        mean   = sum(self._buf) / self._size
        rms_sq = sum((s - mean) ** 2 for s in self._buf) / self._size
        rms    = math.sqrt(rms_sq)

        # Normalise and clamp to 0.0–1.0
        normalised = min(1.0, rms / self._divisor)
        return normalised


# ═══════════════════════════════════════════════════════════════════════════════
# ── Hardware Init ─────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

def init_hardware():
    """
    Initialise I2C bus, VL53L0X sensor, and ADC for HB100.
    Returns (tof, adc) on success; raises on failure.
    """
    print("[INIT] Starting I2C bus...")
    i2c = I2C(I2C_ID, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=I2C_FREQ)

    devices = i2c.scan()
    print("[INIT] I2C devices found:", [hex(d) for d in devices])
    if 0x29 not in devices:
        raise RuntimeError("VL53L0X (0x29) not found on I2C bus! Check wiring.")

    print("[INIT] Initialising VL53L0X...")
    tof = vl53l0x.VL53L0X(i2c)
    tof.init()
    print("[INIT] VL53L0X ready.")

    print("[INIT] Initialising HB100 ADC on GPIO{}...".format(RADAR_PIN))
    adc = ADC(Pin(RADAR_PIN))
    adc.atten(ADC_ATTEN)
    adc.width(ADC_WIDTH)
    print("[INIT] HB100 ADC ready.")

    return tof, adc


# ═══════════════════════════════════════════════════════════════════════════════
# ── Main Loop ─────────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    print("=" * 60)
    print("  ESP32 EV Collision Warning — Sensor Fusion v1.1")
    print("  Output: distance(mm), motion_int(0-2000)")
    print("=" * 60)

    # ── Initialise hardware ──────────────────────────────────────────────────
    try:
        tof, adc = init_hardware()
    except Exception as e:
        print("[ERROR] Hardware init failed:", e)
        return

    # ── Initialise filters ───────────────────────────────────────────────────
    tof_median = MedianFilter(TOF_WINDOW_SIZE)
    tof_ema    = EMAFilter(alpha=0.45)
    rms_filter = RMSFilter(RADAR_WINDOW_SIZE)

    # Reduced from 5 → 3: declare "no object" after only 3 consecutive
    # invalid readings (~150 ms at 20 Hz) for faster departure detection.
    invalid_streak    = 0
    INVALID_THRESHOLD = 3

    last_valid_dist = None

    print("[RUN] Entering sensing loop at ~{}Hz...".format(1000 // LOOP_PERIOD_MS))
    print("distance,motion_int")  # header for Raspberry Pi parser

    loop_start = time.ticks_ms()

    while True:
        # ── 1. Read VL53L0X distance (mm) ────────────────────────────────────
        raw_dist = tof.read_distance()  # None = invalid / no object

        med_dist = tof_median.update(raw_dist)

        if med_dist is not None:
            invalid_streak  = 0
            filtered_dist   = tof_ema.update(med_dist)
            last_valid_dist = filtered_dist
            output_dist     = filtered_dist
        else:
            invalid_streak += 1
            if invalid_streak >= INVALID_THRESHOLD:
                tof_ema.update(None)    # hold EMA state without advancing
                last_valid_dist = None
                output_dist     = NO_OBJECT
            else:
                # Brief dropout: freeze last known distance to avoid flicker
                output_dist = last_valid_dist if last_valid_dist is not None else NO_OBJECT

        # ── 2. Read HB100 radar ADC (Doppler signal) ──────────────────────────
        # Oversample 4× and average to reduce ADC quantisation noise
        adc_sum = 0
        for _ in range(4):
            adc_sum += adc.read()
        adc_val = adc_sum >> 2  # divide by 4

        # Compute normalised motion intensity (0.0–1.0)
        motion = rms_filter.update(adc_val)

        # Scale to integer output: 0–2000
        motion_int = int(motion * MOTION_SCALE)

        # ── 3. Serial output (integer format) ────────────────────────────────
        print("{},{}".format(output_dist, motion_int))

        # ── 4. Loop timing (maintain fixed period) ────────────────────────────
        elapsed = time.ticks_diff(time.ticks_ms(), loop_start)
        sleep   = LOOP_PERIOD_MS - elapsed
        if sleep > 0:
            time.sleep_ms(sleep)
        loop_start = time.ticks_ms()


# ═══════════════════════════════════════════════════════════════════════════════
# ── Entry Point ───────────────────────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════════

try:
    main()
except KeyboardInterrupt:
    print("[STOP] Loop interrupted by user.")
except Exception as e:
    import sys
    print("[FATAL]", e)
    sys.print_exception(e)
