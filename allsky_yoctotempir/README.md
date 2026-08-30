# AllSky Yocto-Temperature-IR Cloud Cover Module

|             |               |
|-------------|---------------|
| **Status**  | Experimental  |
| **Level**   | Intermediate  |
| **Runs In** | Night, Day, Periodic |

This module determines cloud cover by measuring the sky temperature using a [Yocto-Temperature-IR](https://www.yoctopuce.com/EN/products/yocto-temperature-ir/doc.html) sensor. It reads both the ambient temperature and the infrared (sky) temperature and uses the difference to estimate cloud coverage.

## Description

The Yocto-Temperature-IR is a USB sensor that provides two temperature channels:
- **Channel 1** (`temperature1`) — ambient air temperature
- **Channel 2** (`temperature2`) — infrared (sky/object) temperature

A clear sky will have a significantly lower infrared temperature than the ambient temperature, while clouds will bring the two values closer together. The module supports both a simple threshold-based method and an advanced polynomial correction method (based on the Boltwood Cloud Sensor algorithm).

## Configuration

### Parameters

| Setting | Description | Required | Default |
|---------|-------------|----------|---------|
| `target` | Serial number or logical name of the Yocto-Temperature-IR device. Use `any` to auto-detect the first available device. | Optional | `any` |
| `clearbelow` | Sky temperature (°C) below which the sky is considered **Clear** | Optional | `-10` |
| `cloudyabove` | Sky temperature (°C) above which the sky is considered **Cloudy** | Optional | `5` |
| `advanced` | Enable advanced polynomial sky temperature correction | Optional | `false` |
| `k1` – `k7` | Coefficients for the advanced polynomial correction (see Notes) | Optional | See defaults |
| `extradatafilename` | Name of the JSON file written for the overlay manager | Required | `allskyyoctotempir.json` |

### Overlay Variables

The module saves the following variables to the extra data file for use in the AllSky overlay:

| Variable | Description |
|----------|-------------|
| `AS_CLOUDAMBIENT` | Ambient temperature in °C |
| `AS_CLOUDSKY` | Infrared sky temperature in °C |
| `AS_CLOUDCOVER` | Sky state: `Clear`, `Partial`, or `Cloudy` |
| `AS_CLOUDCOVERPERCENT` | Cloud cover percentage (0–100, advanced mode only) |

Example overlay usage:

```
Sky: {AS_CLOUDCOVER} ({AS_CLOUDCOVERPERCENT}%)
Sky Temp: {AS_CLOUDSKY}°C  Ambient: {AS_CLOUDAMBIENT}°C
```

## Hardware Setup

1. Plug the Yocto-Temperature-IR into a USB port on your Raspberry Pi.
2. Aim the infrared sensor at the sky (unobstructed view).
3. The sensor will be automatically detected if `target` is set to `any`.
4. To target a specific device, find its serial number using the [Yoctopuce VirtualHub](https://www.yoctopuce.com/EN/virtualhub.php) or the Yoctopuce command-line tools, and enter it in the `target` field.

## Installation

The module requires the `yoctopuce` Python library, which will be automatically installed when the module is installed through the AllSky module installer.

You can also install it manually:

```bash
pip install yoctopuce
```

## Advanced Mode

When **Advanced Mode** is enabled, a polynomial correction derived from the [Boltwood Cloud Sensor](http://www.cleardarksky.com/c/Boltwood_Cloud_Sensor.pdf) algorithm is applied to the raw sky temperature before comparing it to the `clearbelow`/`cloudyabove` thresholds. This compensates for variations in ambient temperature and improves accuracy.

The correction uses coefficients `k1` through `k7`. The default values are a reasonable starting point; refer to the Boltwood documentation or community resources to calibrate them for your specific environment.

## Notes

- The Yocto-Temperature-IR communicates over USB; no I2C bus configuration is required.
- Make sure the sensor has an unobstructed view of the sky for accurate infrared readings.
- In simple (non-advanced) mode, `AS_CLOUDCOVERPERCENT` will always be `0`; use `AS_CLOUDCOVER` for the sky state text.

## Troubleshooting

**No sensor found (`ERROR: No Yocto-Temperature-IR sensor found`):**
- Verify the USB cable and connection.
- Check that the `yoctopuce` library is installed.
- Try setting `target` to `any` to auto-detect the device.

**Sensor not online:**
- Ensure the serial number or logical name in `target` is correct.
- Try using `any` first to confirm the device is reachable.

**Unexpected cloud cover readings:**
- Adjust `clearbelow` and `cloudyabove` to match your local climate conditions.
- Consider enabling **Advanced Mode** and tuning the `k1`–`k7` coefficients.

## Version History

- **v1.0.0** — Initial release
  - Support for Yocto-Temperature-IR sensor via USB
  - Simple threshold-based and advanced polynomial cloud cover calculation
  - Overlay variables for sky temperature, ambient temperature, cloud cover state and percentage

