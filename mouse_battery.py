import ctypes
import sys
import time
from ctypes import wintypes


LOGITECH_VID = 0x046D
BATTERY_FEATURES = (0x1004, 0x1000)
HIDP_STATUS_SUCCESS = 0x00110000
HIDPP_SOFTWARE_ID = 0x0A
STATUS_TEXT = {
    0: "使用中/放电中",
    1: "充电中",
    2: "慢速充电",
    3: "已充满",
    4: "充电异常",
}
LEVEL_TEXT = {
    0x01: "严重低电量",
    0x02: "低电量",
    0x04: "良好",
    0x08: "满电",
}

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
setupapi = ctypes.WinDLL("setupapi", use_last_error=True)
hid = ctypes.WinDLL("hid", use_last_error=True)

INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
FILE_FLAG_OVERLAPPED = 0x40000000
WAIT_OBJECT_0 = 0
WAIT_TIMEOUT = 0x102
ERROR_IO_PENDING = 997
DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wintypes.ULONG),
        ("VendorID", wintypes.USHORT),
        ("ProductID", wintypes.USHORT),
        ("VersionNumber", wintypes.USHORT),
    ]


class HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", wintypes.USHORT),
        ("UsagePage", wintypes.USHORT),
        ("InputReportByteLength", wintypes.USHORT),
        ("OutputReportByteLength", wintypes.USHORT),
        ("FeatureReportByteLength", wintypes.USHORT),
        ("Reserved", wintypes.USHORT * 17),
        ("NumberLinkCollectionNodes", wintypes.USHORT),
        ("NumberInputButtonCaps", wintypes.USHORT),
        ("NumberInputValueCaps", wintypes.USHORT),
        ("NumberInputDataIndices", wintypes.USHORT),
        ("NumberOutputButtonCaps", wintypes.USHORT),
        ("NumberOutputValueCaps", wintypes.USHORT),
        ("NumberOutputDataIndices", wintypes.USHORT),
        ("NumberFeatureButtonCaps", wintypes.USHORT),
        ("NumberFeatureValueCaps", wintypes.USHORT),
        ("NumberFeatureDataIndices", wintypes.USHORT),
    ]


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.c_void_p),
    ]


class SP_DEVICE_INTERFACE_DETAIL_DATA_W(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("DevicePath", wintypes.WCHAR * 1024)]


class OVERLAPPED(ctypes.Structure):
    _fields_ = [
        ("Internal", ctypes.c_void_p),
        ("InternalHigh", ctypes.c_void_p),
        ("Offset", wintypes.DWORD),
        ("OffsetHigh", wintypes.DWORD),
        ("hEvent", wintypes.HANDLE),
    ]


hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
hid.HidD_GetAttributes.argtypes = [wintypes.HANDLE, ctypes.POINTER(HIDD_ATTRIBUTES)]
hid.HidD_GetAttributes.restype = wintypes.BOOLEAN
hid.HidD_GetPreparsedData.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_void_p)]
hid.HidD_GetPreparsedData.restype = wintypes.BOOLEAN
hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDP_CAPS)]
hid.HidP_GetCaps.restype = wintypes.LONG
hid.HidD_GetProductString.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_GetProductString.restype = wintypes.BOOLEAN
hid.HidD_FlushQueue.argtypes = [wintypes.HANDLE]
hid.HidD_FlushQueue.restype = wintypes.BOOLEAN

setupapi.SetupDiGetClassDevsW.argtypes = [
    ctypes.POINTER(GUID),
    wintypes.LPCWSTR,
    wintypes.HWND,
    wintypes.DWORD,
]
setupapi.SetupDiGetClassDevsW.restype = wintypes.HANDLE
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    ctypes.POINTER(GUID),
    wintypes.DWORD,
    ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),
]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),
    ctypes.POINTER(SP_DEVICE_INTERFACE_DETAIL_DATA_W),
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.c_void_p,
]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [wintypes.HANDLE]
setupapi.SetupDiDestroyDeviceInfoList.restype = wintypes.BOOL

kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.HANDLE,
]
kernel32.CreateFileW.restype = wintypes.HANDLE
kernel32.ReadFile.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.POINTER(OVERLAPPED),
]
kernel32.ReadFile.restype = wintypes.BOOL
kernel32.WriteFile.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.POINTER(OVERLAPPED),
]
kernel32.WriteFile.restype = wintypes.BOOL
kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateEventW.restype = wintypes.HANDLE
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.GetOverlappedResult.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(OVERLAPPED),
    ctypes.POINTER(wintypes.DWORD),
    wintypes.BOOL,
]
kernel32.GetOverlappedResult.restype = wintypes.BOOL
kernel32.CancelIo.argtypes = [wintypes.HANDLE]
kernel32.CancelIo.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


def open_handle(path, access=0, overlapped=False):
    flags = FILE_FLAG_OVERLAPPED if overlapped else 0
    handle = kernel32.CreateFileW(
        path,
        access,
        FILE_SHARE_READ | FILE_SHARE_WRITE,
        None,
        OPEN_EXISTING,
        flags,
        None,
    )
    if handle == INVALID_HANDLE_VALUE:
        return None
    return handle


def close_handle(handle):
    if handle and handle != INVALID_HANDLE_VALUE:
        kernel32.CloseHandle(handle)


def get_product_string(handle):
    buf = ctypes.create_unicode_buffer(126)
    if hid.HidD_GetProductString(handle, buf, ctypes.sizeof(buf)):
        return buf.value
    return ""


def get_caps(handle):
    prep = ctypes.c_void_p()
    if not hid.HidD_GetPreparsedData(handle, ctypes.byref(prep)):
        return None
    try:
        caps = HIDP_CAPS()
        if hid.HidP_GetCaps(prep, ctypes.byref(caps)) == HIDP_STATUS_SUCCESS:
            return caps
        return None
    finally:
        hid.HidD_FreePreparsedData(prep)


def enumerate_hid_devices():
    guid = GUID()
    hid.HidD_GetHidGuid(ctypes.byref(guid))
    info = setupapi.SetupDiGetClassDevsW(
        ctypes.byref(guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE
    )
    if info == INVALID_HANDLE_VALUE:
        return []

    devices = []
    try:
        index = 0
        while True:
            data = SP_DEVICE_INTERFACE_DATA()
            data.cbSize = ctypes.sizeof(data)
            if not setupapi.SetupDiEnumDeviceInterfaces(info, None, ctypes.byref(guid), index, ctypes.byref(data)):
                break

            detail = SP_DEVICE_INTERFACE_DETAIL_DATA_W()
            detail.cbSize = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
            needed = wintypes.DWORD()
            if setupapi.SetupDiGetDeviceInterfaceDetailW(
                info, ctypes.byref(data), ctypes.byref(detail), ctypes.sizeof(detail), ctypes.byref(needed), None
            ):
                path = detail.DevicePath
                handle = open_handle(path)
                if handle:
                    attrs = HIDD_ATTRIBUTES()
                    attrs.Size = ctypes.sizeof(attrs)
                    if hid.HidD_GetAttributes(handle, ctypes.byref(attrs)):
                        caps = get_caps(handle)
                        if caps:
                            devices.append(
                                {
                                    "path": path,
                                    "vid": attrs.VendorID,
                                    "pid": attrs.ProductID,
                                    "version": attrs.VersionNumber,
                                    "usage_page": caps.UsagePage,
                                    "usage": caps.Usage,
                                    "input_len": caps.InputReportByteLength,
                                    "output_len": caps.OutputReportByteLength,
                                    "feature_len": caps.FeatureReportByteLength,
                                    "product": get_product_string(handle),
                                }
                            )
                    close_handle(handle)
            index += 1
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(info)
    return devices


def overlapped_transfer(handle, fn, payload, timeout_ms):
    event = kernel32.CreateEventW(None, True, False, None)
    if not event:
        raise OSError("CreateEvent failed")
    ov = OVERLAPPED()
    ov.hEvent = event
    done = wintypes.DWORD(0)
    buf = (ctypes.c_ubyte * len(payload)).from_buffer_copy(payload)
    try:
        ok = fn(handle, buf, len(payload), ctypes.byref(done), ctypes.byref(ov))
        if not ok:
            err = ctypes.get_last_error()
            if err != ERROR_IO_PENDING:
                raise OSError(err, "HID transfer failed")
            wait = kernel32.WaitForSingleObject(event, timeout_ms)
            if wait == WAIT_TIMEOUT:
                kernel32.CancelIo(handle)
                raise TimeoutError("HID timeout")
            if wait != WAIT_OBJECT_0:
                raise OSError("WaitForSingleObject failed")
            if not kernel32.GetOverlappedResult(handle, ctypes.byref(ov), ctypes.byref(done), False):
                raise OSError(ctypes.get_last_error(), "GetOverlappedResult failed")
        return bytes(buf[: done.value])
    finally:
        kernel32.CloseHandle(event)


def write_report(handle, report, report_len, timeout_ms=250):
    payload = bytes(report[:report_len]).ljust(report_len, b"\x00")
    overlapped_transfer(handle, kernel32.WriteFile, payload, timeout_ms)


def read_report(handle, report_len, timeout_ms=250):
    payload = b"\x00" * report_len
    return overlapped_transfer(handle, kernel32.ReadFile, payload, timeout_ms)


def make_fap_report(device_index, feature_index, command_id, params):
    msg = bytearray(20)
    msg[0] = 0x11
    msg[1] = device_index
    msg[2] = feature_index
    msg[3] = (command_id & 0xF0) | HIDPP_SOFTWARE_ID
    msg[4 : 4 + len(params)] = bytes(params)
    return msg


def request_fap(device, device_index, feature_index, command_id, params=(), timeout_ms=700):
    handle = open_handle(device["path"], GENERIC_READ | GENERIC_WRITE, overlapped=True)
    if not handle:
        raise OSError("无法打开 HID 读写句柄")
    try:
        hid.HidD_FlushQueue(handle)
        out_len = max(device["output_len"], 20)
        in_len = max(device["input_len"], 20)
        request = make_fap_report(device_index, feature_index, command_id, params)
        write_report(handle, request, out_len, timeout_ms)
        deadline = time.monotonic() + timeout_ms / 1000.0
        while time.monotonic() < deadline:
            left = max(30, int((deadline - time.monotonic()) * 1000))
            response = read_report(handle, in_len, left)
            if len(response) >= 7 and response[0] == 0x11 and response[1] == device_index:
                if response[2] == 0xFF:
                    code = response[6] if len(response) > 6 else 0xFF
                    raise RuntimeError(f"HID++ 错误 0x{code:02X}")
                if response[2] == feature_index and (response[3] & 0xF0) == (command_id & 0xF0):
                    return response
        raise TimeoutError("没有收到匹配的 HID++ 响应")
    finally:
        close_handle(handle)


def get_feature_index(device, device_index, feature_id):
    response = request_fap(
        device,
        device_index,
        feature_index=0x00,
        command_id=0x00,
        params=(feature_id >> 8, feature_id & 0xFF),
    )
    feature_index = response[4]
    if feature_index == 0:
        raise RuntimeError(f"不支持特性 0x{feature_id:04X}")
    return feature_index


def read_battery(device, device_index):
    tried = []
    for feature_id in BATTERY_FEATURES:
        attempts = 3 if feature_id == 0x1004 else 1
        for attempt in range(attempts):
            try:
                feature_index = get_feature_index(device, device_index, feature_id)
                if feature_id == 0x1004:
                    caps = request_fap(device, device_index, feature_index, command_id=0x00)
                    response = request_fap(device, device_index, feature_index, command_id=0x10)
                    percent = response[4]
                    level = response[5]
                    status = response[6]
                    has_percent = bool(caps[5] & 0x02)
                    return {
                        "percent": percent if has_percent and percent <= 100 else None,
                        "level": LEVEL_TEXT.get(level, f"等级码 {level}"),
                        "status": STATUS_TEXT.get(status, f"状态码 {status}"),
                        "feature": feature_id,
                    }
                response = request_fap(device, device_index, feature_index, command_id=0x00)
                percent = response[4]
                next_percent = response[5]
                status = response[6]
                if status == 3:
                    percent = 100
                return {
                    "percent": percent if percent <= 100 else None,
                    "next_percent": next_percent if next_percent <= 100 else None,
                    "status": STATUS_TEXT.get(status, f"状态码 {status}"),
                    "feature": feature_id,
                }
            except Exception as exc:
                message = str(exc)
                if "不支持特性" in message:
                    tried.append(f"0x{feature_id:04X}: {message}")
                    break
                if attempt + 1 >= attempts:
                    tried.append(f"0x{feature_id:04X}: {message}")
                else:
                    time.sleep(0.05)
        if feature_id == 0x1004 and tried and "不支持特性" not in tried[-1]:
            raise RuntimeError("; ".join(tried))
    raise RuntimeError("; ".join(tried))


def candidate_device_indexes(device):
    path = device["path"].lower()
    pid = device["pid"]
    if pid == 0xC547:
        return range(1, 7)
    if "mi_02" in path or pid == 0xC094:
        return (0xFF, 1, 0)
    return (0xFF, 1, 0, 2, 3, 4, 5, 6)


def is_likely_hidpp(device):
    if device["vid"] != LOGITECH_VID:
        return False
    if device["output_len"] < 20 or device["input_len"] < 20:
        return False
    if device["usage_page"] == 0xFF00 and device["usage"] in (1, 2, 4):
        return True
    return device["pid"] in (0xC094, 0xC547)


def find_battery(debug=False):
    devices = enumerate_hid_devices()
    if debug:
        for dev in devices:
            if dev["vid"] == LOGITECH_VID:
                print(
                    f"VID_{dev['vid']:04X}&PID_{dev['pid']:04X} "
                    f"UP=0x{dev['usage_page']:04X} U=0x{dev['usage']:04X} "
                    f"in/out={dev['input_len']}/{dev['output_len']} {dev['product']}"
                )
                print(f"  {dev['path']}")

    errors = []
    for device in devices:
        if not is_likely_hidpp(device):
            continue
        for device_index in candidate_device_indexes(device):
            try:
                result = read_battery(device, device_index)
                result["device"] = device
                result["device_index"] = device_index
                return result
            except Exception as exc:
                errors.append(
                    f"PID_{device['pid']:04X} idx 0x{device_index:02X}: {exc}"
                )
    if debug and errors:
        print("\n调试错误：")
        for line in errors:
            print("  " + line)
    return None


def main():
    debug = "--debug" in sys.argv
    print("Logitech G Pro X Superlight 电量检测")
    print("-----------------------------------")
    result = find_battery(debug=debug)
    if not result:
        print("没有读取到电量。")
        print("建议：确认鼠标已开机并连接 LIGHTSPEED 接收器；如果 G HUB 正在占用设备，退出后再试。")
        if not debug:
            print("需要看设备细节时运行：python mouse_battery.py --debug")
        return 1

    percent = result["percent"]
    device = result["device"]
    print(f"设备：{device['product'] or 'Logitech HID++ device'}")
    print(f"连接：PID_{device['pid']:04X}, device index 0x{result['device_index']:02X}")
    if percent is None:
        print(f"电量：未知（{result['status']}）")
    else:
        print(f"电量：{percent}%（{result['status']}）")
    print(f"协议：HID++ feature 0x{result['feature']:04X}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
