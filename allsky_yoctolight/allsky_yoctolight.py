'''
allsky_yoctolight.py

Part of allsky postprocess.py modules.
https://github.com/thomasjacquin/allsky


'''
import allsky_shared as s
import sys
import math
from yoctopuce.yocto_api import YAPI, YRefParam
from yoctopuce.yocto_lightsensor import YLightSensor


metaData = {
    "name": "Yocto-Light",
    "description": "Estimates sky brightness using a Yocto-Light V5 sensor",
    "module": "allsky_yoctolight",
    "version": "v0.1.0",
    "events": [
        "periodic"
    ],
    "experimental": "false",
    "arguments":{
        "hub": "usb",
        "yoctolighttarget": "any",
        "yoctolightmeasuretype": "High Resolution",
        "extradatafilename": "allskyyoctolight.json"
    },
    "argumentdetails": {
        "hub": {
            "required": "false",
            "description": "Yocto Hub",
            "help": "Connection to the Yocto device: use 'usb' for a direct USB connection, or enter a network address (e.g. '192.168.1.10' or 'hostname') to connect via a YoctoHub."
        },
        "yoctolighttarget": {
            "required": "false",
            "description": "Yocto-Light Target",
            "help": "The serial number or logical name of the Yocto-Light device. Use 'any' to select the first available device."
        },
        "yoctolightmeasuretype": {
            "required": "false",
            "description": "Yocto-Light Measure Type",
            "help": "The type of light measurement performed by the Yocto-Light sensor.",
            "type": {
                "fieldtype": "select",
                "values": "Human Eye,High Resolution",
                "default": "High Resolution"
            }
        },
        "extradatafilename": {
            "required": "true",
            "description": "Extra Data Filename",
            "tab": "Advanced",
            "help": "The name of the file to create with the data for the overlay manager"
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

def readYoctoLight(params):

    target = params.get("yoctolighttarget", "any")
    measureTypeName = params.get("yoctolightmeasuretype", "High Resolution")
    hub = params.get("hub", "usb").strip() or "usb"

    errmsg = YRefParam()
    if YAPI.RegisterHub(hub, errmsg) != YAPI.SUCCESS:
        s.log(0, f"ERROR: Yocto-Light hub registration failed ({hub}) - {errmsg.value}")
        return None

    try:
        if target.lower() == "any":
            sensor = YLightSensor.FirstLightSensor()
            if sensor is None:
                s.log(0, "ERROR: No Yocto-Light sensor found")
                return None
        else:
            sensor = YLightSensor.FindLightSensor(target + ".lightSensor")

        if not sensor.isOnline():
            s.log(0, f"ERROR: Yocto-Light sensor '{target}' is not online")
            return None

        measureTypeMap = {
            "Human Eye": YLightSensor.MEASURETYPE_HUMAN_EYE,
            "High Resolution": YLightSensor.MEASURETYPE_HIGH_RESOLUTION,
        }
        if measureTypeName in measureTypeMap:
            sensor.set_measureType(measureTypeMap[measureTypeName])

        lux = sensor.get_currentValue()
        raw = sensor.get_currentRawValue()

        return lux, raw

    except Exception as e:
        eType, eObject, eTraceback = sys.exc_info()
        s.log(0, f"ERROR: Module readYoctoLight failed on line {eTraceback.tb_lineno} - {e}")
        return None
    finally:
        YAPI.FreeAPI()

def yoctolight(params, event):
    result = ''


    extradatafilename = params['extradatafilename']
    lux, raw = readYoctoLight(params)

    if lux is not None:
        try:
            if lux <= 0:
                s.log(0, f"ERROR: Invalid lux value ({lux}), must be greater than 0 for SQM calculation")
                s.deleteExtraData(extradatafilename)
                return result
            sqm = math.log10(lux / 108000) / -0.45
            nelm = 7.93 - 5.0 * math.log10((pow(10, (4.316 - (sqm / 5.0))) + 1.0))

            extraData = {}
            extraData["AS_YOCTOLIGHT_RAW"] = str(raw)
            extraData["AS_YOCTOLIGHT_LUX"] = str(lux)
            extraData["AS_YOCTOLIGHT_NELM"] = str(nelm)
            extraData["AS_YOCTOLIGHT_SQM"] = str(sqm)
            s.saveExtraData(extradatafilename, extraData)
            result = f"Lux {lux}, NELM {nelm}, SQM {sqm}, raw {raw}"
            s.log(4, f"INFO: {result}")
        except Exception as e:
            eType, eObject, eTraceback = sys.exc_info()
            s.log(0, f"ERROR: Module light calculation failed on line {eTraceback.tb_lineno} - {e}")
            s.deleteExtraData(extradatafilename)
    else:
        s.deleteExtraData(extradatafilename)
        s.log(0, "ERROR: Error reading Yocto-Light sensor")

    return result

def yoctolight_cleanup():
    moduleData = {
        "metaData": metaData,
        "cleanup": {
            "files": {
                "allskyyoctolight.json"
            },
            "env": {}
        }
    }
    s.cleanupModule(moduleData)