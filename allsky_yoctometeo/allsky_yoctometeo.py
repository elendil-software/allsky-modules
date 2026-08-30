'''
allsky_yoctometeo.py

Part of allsky postprocess.py modules.
https://github.com/thomasjacquin/allsky

Reads temperature, humidity and pressure from a Yocto-Meteo (or Yocto-Meteo-V2)
sensor connected via USB, and exposes the data to the Allsky overlay system.
'''
import allsky_shared as s
import sys
import time
from meteocalc import dew_point, heat_index
from yoctopuce.yocto_api import YAPI, YRefParam, YModule
from yoctopuce.yocto_humidity import YHumidity
from yoctopuce.yocto_temperature import YTemperature
from yoctopuce.yocto_pressure import YPressure


metaData = {
    "name": "Yocto-Meteo",
    "description": "Reads temperature, humidity and pressure from a Yocto-Meteo sensor connected via USB",
    "module": "allsky_yoctometeo",
    "version": "v1.0.0",
    "events": [
        "periodic"
    ],
    "experimental": "false",
    "arguments": {
        "frequency": "0",
        "hub": "usb",
        "target": "any",
        "units": "metric",
        "extradatafilename": "allskyyoctometeo.json"
    },
    "argumentdetails": {
        "frequency": {
            "required": "false",
            "description": "Delay",
            "help": "The delay between sensor reads in seconds. Zero will run the check every time the periodic jobs run.",
            "tab": "Sensor",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 1000,
                "step": 1
            }
        },
        "hub": {
            "required": "false",
            "description": "Yocto Hub",
            "help": "Connection to the Yocto device: use 'usb' for a direct USB connection, or enter a network address (e.g. '192.168.1.10' or 'hostname') to connect via a YoctoHub.",
            "tab": "Sensor"
        },
        "target": {
            "required": "false",
            "description": "Device Target",
            "help": "The serial number or logical name of the Yocto-Meteo device. Use 'any' to select the first available device.",
            "tab": "Sensor"
        },
        "units": {
            "required": "false",
            "description": "Temperature Units",
            "help": "Temperature units: metric (°C) or imperial (°F).",
            "tab": "Sensor",
            "type": {
                "fieldtype": "select",
                "values": "metric,imperial"
            }
        },
        "extradatafilename": {
            "required": "true",
            "description": "Extra Data Filename",
            "tab": "Misc",
            "help": "The name of the file to create with the sensor data for the overlay manager."
        }
    },
    "changelog": {
        "v0.1.0": [
            {
                "author": "Julien Tschäppät",
                "authorurl": "https://github.com/elendil-software",
                "changes": "Initial Release"
            }
        ]
    }
}


def readYoctoMeteo(params):
    """Connect to the Yocto-Meteo sensor and return (temperature, humidity, pressure)."""

    target = params.get("target", "any").strip()
    hub = params.get("hub", "usb").strip() or "usb"

    temperature = None
    humidity = None
    pressure = None

    errmsg = YRefParam()
    if YAPI.RegisterHub(hub, errmsg) != YAPI.SUCCESS:
        s.log(0, f"ERROR: Yocto-Meteo hub registration failed ({hub}) - {errmsg.value}")
        return temperature, humidity, pressure

    try:
        if target.lower() == "any":
            humSensor = YHumidity.FirstHumidity()
            if humSensor is None:
                s.log(0, "ERROR: No Yocto-Meteo sensor found")
                return temperature, humidity, pressure
            module = humSensor.get_module()
            target = module.get_serialNumber()
            s.log(4, f"INFO: Yocto-Meteo auto-detected device: {target}")
        else:
            module = YModule.FindModule(target)
            if not module.isOnline():
                s.log(0, f"ERROR: Yocto-Meteo device '{target}' is not online")
                return temperature, humidity, pressure

        humSensor = YHumidity.FindHumidity(target + ".humidity")
        tempSensor = YTemperature.FindTemperature(target + ".temperature")
        pressSensor = YPressure.FindPressure(target + ".pressure")

        if not humSensor.isOnline():
            s.log(0, f"ERROR: Yocto-Meteo humidity sensor on device '{target}' is not online")
            return temperature, humidity, pressure

        temperature = tempSensor.get_currentValue()
        humidity = humSensor.get_currentValue()
        pressure = pressSensor.get_currentValue()

        s.log(4, f"INFO: Yocto-Meteo raw readings - Temp: {temperature}°C, Humidity: {humidity}%, Pressure: {pressure} mbar")

    except Exception as e:
        eType, eObject, eTraceback = sys.exc_info()
        s.log(0, f"ERROR: Module readYoctoMeteo failed on line {eTraceback.tb_lineno} - {e}")
    finally:
        YAPI.FreeAPI()

    return temperature, humidity, pressure


def yoctometeo(params, event):
    result = ""
    extraData = {}

    extradatafilename = params["extradatafilename"]
    frequency = int(params.get("frequency", 0))
    units = params.get("units", "metric").lower()

    shouldRun, diff = s.shouldRun("allskyyoctometeo", frequency)

    if shouldRun:
        now = int(time.time())
        s.dbUpdate("allskyyoctometeo", now)

        temperature, humidity, pressure = readYoctoMeteo(params)

        if temperature is not None and humidity is not None:
            dewPoint = dew_point(temperature, humidity).c
            heatIdx = heat_index(temperature, humidity).c

            # Determine units - also respect the global Allsky temperature setting
            tempUnits = s.getSetting("temptype")
            useF = (units == "imperial") or (tempUnits == "F")

            if useF:
                temperature = (temperature * 9 / 5) + 32
                dewPoint = (dewPoint * 9 / 5) + 32
                heatIdx = (heatIdx * 9 / 5) + 32
                s.log(4, "INFO: Yocto-Meteo converted temperature values to °F")

            temperature = round(temperature, 2)
            humidity = round(humidity, 2)
            dewPoint = round(dewPoint, 2)
            heatIdx = round(heatIdx, 2)
            if pressure is not None:
                pressure = round(pressure, 2)

            extraData["AS_YOCTOMETEO_TEMPERATURE"] = str(temperature)
            extraData["AS_YOCTOMETEO_HUMIDITY"] = str(humidity)
            extraData["AS_YOCTOMETEO_DEWPOINT"] = str(dewPoint)
            extraData["AS_YOCTOMETEO_HEATINDEX"] = str(heatIdx)
            if pressure is not None:
                extraData["AS_YOCTOMETEO_PRESSURE"] = str(pressure)

            s.saveExtraData(extradatafilename, extraData)

            result = (
                f"Temperature: {temperature}, "
                f"Humidity: {humidity}%, "
                f"Dew Point: {dewPoint}, "
                f"Heat Index: {heatIdx}"
            )
            if pressure is not None:
                result += f", Pressure: {pressure} mbar"

            s.log(4, f"INFO: Yocto-Meteo - {result}")

        elif temperature is not None:
            # Temperature only (unlikely for Yocto-Meteo but handle gracefully)
            tempUnits = s.getSetting("temptype")
            useF = (units == "imperial") or (tempUnits == "F")
            if useF:
                temperature = (temperature * 9 / 5) + 32
            temperature = round(temperature, 2)

            extraData["AS_YOCTOMETEO_TEMPERATURE"] = str(temperature)
            if pressure is not None:
                extraData["AS_YOCTOMETEO_PRESSURE"] = str(round(pressure, 2))

            s.saveExtraData(extradatafilename, extraData)
            result = f"Temperature: {temperature}"
            s.log(4, f"INFO: Yocto-Meteo - {result}")

        else:
            s.deleteExtraData(extradatafilename)
            result = "ERROR: Failed to read Yocto-Meteo sensor"
            s.log(0, f"ERROR: {result}")

    else:
        result = f"Will run in {frequency - diff:.2f} seconds"
        s.log(1, f"INFO: {result}")

    return result


def yoctometeo_cleanup():
    moduleData = {
        "metaData": metaData,
        "cleanup": {
            "files": {
                "allskyyoctometeo.json"
            },
            "env": {}
        }
    }
    s.cleanupModule(moduleData)

