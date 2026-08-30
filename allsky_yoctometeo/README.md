# Allsky Yocto-Meteo Module

**Status:** Stable  
**Level:** Intermediate  
**Runs In:** Periodic  

This module reads **temperature**, **humidity** and **pressure** from a
[Yocto-Meteo](https://www.yoctopuce.com/EN/products/yocto-meteo) or
**Yocto-Meteo-V2** device connected via USB and makes the data available in
the Allsky overlay system.

---

## Settings

| Field | Description |
|---|---|
| **Delay** | How often (in seconds) the sensor is read. `0` = every periodic cycle. |
| **Device Target** | Serial number or logical name of the Yocto-Meteo device. Use `any` to auto-detect the first connected device. |
| **Temperature Units** | `metric` (°C) or `imperial` (°F). The global Allsky temperature setting is also respected. |
| **Extra Data Filename** | JSON file written for the overlay manager. Default: `allskyyoctometeo.json`. |

---

## Overlay Variables

The following variables are available in the Allsky overlay editor after the module runs:

| Variable | Description |
|---|---|
| `AS_YOCTOMETEO_TEMPERATURE` | Ambient temperature (°C or °F depending on unit setting) |
| `AS_YOCTOMETEO_HUMIDITY` | Relative humidity (%) |
| `AS_YOCTOMETEO_PRESSURE` | Atmospheric pressure (mbar / hPa) |
| `AS_YOCTOMETEO_DEWPOINT` | Dew point temperature |
| `AS_YOCTOMETEO_HEATINDEX` | Heat index temperature |

---

## Example Extra Data File

```json
{
    "AS_YOCTOMETEO_TEMPERATURE": "21.35",
    "AS_YOCTOMETEO_HUMIDITY": "58.20",
    "AS_YOCTOMETEO_PRESSURE": "1013.25",
    "AS_YOCTOMETEO_DEWPOINT": "12.83",
    "AS_YOCTOMETEO_HEATINDEX": "21.07"
}
```

---

## Hardware Setup

1. Connect your Yocto-Meteo to a USB port on the Raspberry Pi.
2. The device should be automatically recognised – no additional driver installation is required on Linux.
3. Set **Device Target** to `any` (default) or enter the serial number/logical name if you have multiple Yoctopuce devices attached.

---

## Changelog

### v1.0.0
- Initial release

