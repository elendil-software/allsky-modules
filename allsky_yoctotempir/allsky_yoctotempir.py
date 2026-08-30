'''
allsky_yoctotempir.py

Part of allsky postprocess.py modules.
https://github.com/thomasjacquin/allsky

'''
import allsky_shared as s
import sys
import math
from yoctopuce.yocto_api import YAPI, YRefParam
from yoctopuce.yocto_temperature import YTemperature

metaData = {
    "name": "Yocto-Temperature-IR (cloud cover)",
    "description": "Determines cloud cover using a Yocto-Temperature-IR sensor",
    "module": "allsky_yoctotempir",
    "version": "v1.0.0",
    "events": [
        "night",
        "day",
        "periodic"
    ],
    "experimental": "false",
    "arguments": {
        "hub": "usb",
        "target": "any",
        "clearbelow": -10,
        "cloudyabove": 5,
        "advanced": "false",
        "k1": 33,
        "k2": 0,
        "k3": 4,
        "k4": 100,
        "k5": 100,
        "k6": 0,
        "k7": 0,
        "extradatafilename": "allskyyoctotempir.json"
    },
    "argumentdetails": {
        "hub": {
            "required": "false",
            "description": "Yocto Hub",
            "help": "Connection to the Yocto device: use 'usb' for a direct USB connection, or enter a network address (e.g. '192.168.1.10' or 'hostname') to connect via a YoctoHub.",
            "tab": "Sensor"
        },
        "target": {
            "required": "false",
            "description": "Yocto-Temperature-IR Target",
            "help": "The serial number or logical name of the Yocto-Temperature-IR device. Use 'any' to select the first available device.",
            "tab": "Sensor"
        },
        "clearbelow": {
            "required": "false",
            "description": "Clear Below &deg;C",
            "help": "When the sky temperature is below this value the sky is assumed to be clear",
            "tab": "Settings",
            "type": {
                "fieldtype": "spinner",
                "min": -60,
                "max": 10,
                "step": 1
            }
        },
        "cloudyabove": {
            "required": "false",
            "description": "Cloudy Above &deg;C",
            "help": "When the sky temperature is above this value the sky is assumed to be cloudy",
            "tab": "Settings",
            "type": {
                "fieldtype": "spinner",
                "min": -60,
                "max": 100,
                "step": 1
            }
        },
        "extradatafilename": {
            "required": "true",
            "description": "Extra Data Filename",
            "tab": "Advanced",
            "help": "The name of the file to create with the data for the overlay manager"
        },
        "advanced": {
            "required": "false",
            "description": "Use advanced mode",
            "help": "Provides a polynomial adjustment for the sky temperature",
            "tab": "Advanced",
            "type": {
                "fieldtype": "checkbox"
            }
        },
        "k1": {
            "required": "false",
            "description": "k1",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k2": {
            "required": "false",
            "description": "k2",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k3": {
            "required": "false",
            "description": "k3",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k4": {
            "required": "false",
            "description": "k4",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k5": {
            "required": "false",
            "description": "k5",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k6": {
            "required": "false",
            "description": "k6",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        },
        "k7": {
            "required": "false",
            "description": "k7",
            "tab": "Advanced",
            "type": {
                "fieldtype": "spinner",
                "min": 0,
                "max": 500,
                "step": 1
            }
        }
    },
    "enabled": "false",
    "changelog": {
        "v0.1.0" : [
            {
                "author": "Julien Tschäppät",
                "authorurl": "https://github.com/elendil-software",
                "changes": "Initial Release"
            }
        ]
    }
}


def getsign(d):
    if d < 0:
        return -1.0
    if d == 0:
        return 0.0
    return 1.0


def calculateSkyStateAdvanced(skyambient, skyobject, clearbelow, cloudyabove, params):
    k1 = int(params["k1"])
    k2 = int(params["k2"])
    k3 = int(params["k3"])
    k4 = int(params["k4"])
    k5 = int(params["k5"])
    k6 = int(params["k6"])
    k7 = int(params["k7"])

    if abs((k2 / 10.0 - skyambient)) < 1:
        t67 = getsign(k6) * getsign(skyambient - k2 / 10.) * abs((k2 / 10. - skyambient))
    else:
        t67 = k6 / 10. * getsign(skyambient - k2 / 10.) * (math.log(abs((k2 / 10. - skyambient))) / math.log(10) + k7 / 100)

    td = (k1 / 100.) * (skyambient - k2 / 10.) + (k3 / 100.) * pow((math.exp(k4 / 1000. * skyambient)), (k5 / 100.)) + t67

    tsky = skyobject - td
    if tsky < clearbelow:
        tsky = clearbelow
    elif tsky > cloudyabove:
        tsky = cloudyabove
    cloudcoverPercentage = ((tsky - clearbelow) * 100.) / (cloudyabove - clearbelow)
    cloudcover, percent = calculateSkyState(skyambient, skyobject, clearbelow, cloudyabove)
    return cloudcover, cloudcoverPercentage


def calculateSkyState(skyambient, skyobject, clearbelow, cloudyabove):
    cloudCover = 'Partial'

    if skyobject <= clearbelow:
        cloudCover = 'Clear'

    if skyobject >= cloudyabove:
        cloudCover = 'Cloudy'

    return cloudCover, 0


def yoctotempir(params, event):
    target = params.get("target", "any")
    clearbelow = int(params["clearbelow"])
    cloudyabove = int(params["cloudyabove"])
    extradatafilename = params['extradatafilename']
    advanced = params["advanced"]
    hub = params.get("hub", "usb").strip() or "usb"

    data = {}
    result = ""

    errmsg = YRefParam()
    if YAPI.RegisterHub(hub, errmsg) != YAPI.SUCCESS:
        result = f"ERROR: Yocto-Temperature-IR hub registration failed ({hub}) - {errmsg.value}"
        s.log(0, result)
        return result

    try:
        if target.lower() == "any":
            sensor = YTemperature.FirstTemperature()
            if sensor is None:
                result = "ERROR: No Yocto-Temperature-IR sensor found"
                s.log(0, result)
                return result
        else:
            sensor = YTemperature.FindTemperature(target + ".temperature1")

        if not sensor.isOnline():
            result = f"ERROR: Yocto-Temperature-IR sensor '{target}' is not online"
            s.log(0, result)
            return result

        # Retrieve the module serial number to access both channels
        serial = sensor.get_module().get_serialNumber()

        # Channel 1 = ambient temperature, Channel 2 = infrared (sky/object) temperature
        channel1 = YTemperature.FindTemperature(serial + ".temperature1")
        channel2 = YTemperature.FindTemperature(serial + ".temperature2")

        skyambient = channel1.get_currentValue()
        skyobject = channel2.get_currentValue()

        if advanced:
            cloudCover, percentage = calculateSkyStateAdvanced(skyambient, skyobject, clearbelow, cloudyabove, params)
        else:
            cloudCover, percentage = calculateSkyState(skyambient, skyobject, clearbelow, cloudyabove)

        data["AS_YOCTOTEMPIR_CLOUDAMBIENT"] = str(skyambient)
        data["AS_YOCTOTEMPIR_CLOUDSKY"] = str(skyobject)
        data["AS_YOCTOTEMPIR_CLOUDCOVER"] = cloudCover
        data["AS_YOCTOTEMPIR_CLOUDCOVERPERCENT"] = str(percentage)
        s.saveExtraData(extradatafilename, data)

        result = "Cloud state - {0} {1}. Sky Temp {2}, Ambient {3}".format(cloudCover, percentage, skyobject, skyambient)
        s.log(1, "INFO: {}".format(result))

    except Exception as e:
        eType, eObject, eTraceback = sys.exc_info()
        result = f"ERROR: Module yoctotempir failed on line {eTraceback.tb_lineno} - {e}"
        s.log(4, result)
    finally:
        YAPI.FreeAPI()

    return result


def yoctotempir_cleanup():
    moduleData = {
        "metaData": metaData,
        "cleanup": {
            "files": {
                "allskyyoctotempir.json"
            },
            "env": {}
        }
    }
    s.cleanupModule(moduleData)

