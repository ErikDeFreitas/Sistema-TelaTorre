"""Declarações ctypes das funções do Windows usadas pelo TelaTorre."""

import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi")
gdi32 = ctypes.WinDLL("gdi32")

LONG_PTR = ctypes.c_ssize_t

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
MONITORENUMPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
)
WINEVENTPROC = ctypes.WINFUNCTYPE(
    None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND, wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD
)


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


def _decl(funcao, restype, *argtypes):
    funcao.restype = restype
    funcao.argtypes = argtypes
    return funcao


EnumWindows = _decl(user32.EnumWindows, wintypes.BOOL, WNDENUMPROC, wintypes.LPARAM)
IsWindow = _decl(user32.IsWindow, wintypes.BOOL, wintypes.HWND)
IsWindowVisible = _decl(user32.IsWindowVisible, wintypes.BOOL, wintypes.HWND)
IsIconic = _decl(user32.IsIconic, wintypes.BOOL, wintypes.HWND)
IsZoomed = _decl(user32.IsZoomed, wintypes.BOOL, wintypes.HWND)
IsHungAppWindow = _decl(user32.IsHungAppWindow, wintypes.BOOL, wintypes.HWND)
GetWindow = _decl(user32.GetWindow, wintypes.HWND, wintypes.HWND, wintypes.UINT)
GetWindowTextLengthW = _decl(user32.GetWindowTextLengthW, ctypes.c_int, wintypes.HWND)
GetWindowTextW = _decl(user32.GetWindowTextW, ctypes.c_int, wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
GetWindowThreadProcessId = _decl(user32.GetWindowThreadProcessId, wintypes.DWORD, wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
GetWindowRect = _decl(user32.GetWindowRect, wintypes.BOOL, wintypes.HWND, ctypes.POINTER(wintypes.RECT))
GetWindowLongPtrW = _decl(user32.GetWindowLongPtrW, LONG_PTR, wintypes.HWND, ctypes.c_int)
SetWindowLongPtrW = _decl(user32.SetWindowLongPtrW, LONG_PTR, wintypes.HWND, ctypes.c_int, LONG_PTR)
SetWindowPos = _decl(
    user32.SetWindowPos, wintypes.BOOL, wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT
)
GetClassNameW = _decl(user32.GetClassNameW, ctypes.c_int, wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
SendMessageTimeoutW = _decl(
    user32.SendMessageTimeoutW, ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
    wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)
)
ShowWindow = _decl(user32.ShowWindow, wintypes.BOOL, wintypes.HWND, ctypes.c_int)
PostMessageW = _decl(user32.PostMessageW, wintypes.BOOL, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
EnumDisplayMonitors = _decl(user32.EnumDisplayMonitors, wintypes.BOOL, wintypes.HDC, ctypes.c_void_p, MONITORENUMPROC, wintypes.LPARAM)
GetMonitorInfoW = _decl(user32.GetMonitorInfoW, wintypes.BOOL, wintypes.HMONITOR, ctypes.POINTER(MONITORINFO))
SetWinEventHook = _decl(
    user32.SetWinEventHook, wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, WINEVENTPROC, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD
)
UnhookWinEvent = _decl(user32.UnhookWinEvent, wintypes.BOOL, wintypes.HANDLE)
SetProcessDpiAwarenessContext = _decl(user32.SetProcessDpiAwarenessContext, wintypes.BOOL, ctypes.c_void_p)
GetThreadDpiAwarenessContext = _decl(user32.GetThreadDpiAwarenessContext, ctypes.c_void_p)
GetAwarenessFromDpiAwarenessContext = _decl(user32.GetAwarenessFromDpiAwarenessContext, ctypes.c_int, ctypes.c_void_p)
FindWindowExW = _decl(user32.FindWindowExW, wintypes.HWND, wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR)
SetWindowRgn = _decl(user32.SetWindowRgn, ctypes.c_int, wintypes.HWND, wintypes.HRGN, wintypes.BOOL)
GetWindowRgn = _decl(user32.GetWindowRgn, ctypes.c_int, wintypes.HWND, wintypes.HRGN)
CreateRectRgn = _decl(gdi32.CreateRectRgn, wintypes.HRGN, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int)
GetRgnBox = _decl(gdi32.GetRgnBox, ctypes.c_int, wintypes.HRGN, ctypes.POINTER(wintypes.RECT))
DeleteObject = _decl(gdi32.DeleteObject, wintypes.BOOL, wintypes.HGDIOBJ)
DwmGetWindowAttribute = _decl(dwmapi.DwmGetWindowAttribute, ctypes.c_long, wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)

GW_OWNER = 4
GWL_STYLE = -16
GWL_EXSTYLE = -20
WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
WS_EX_TOOLWINDOW = 0x00000080
SW_RESTORE = 9
SW_MINIMIZE = 6
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020
SWP_SHOWWINDOW = 0x0040
SWP_NOSENDCHANGING = 0x0400
HWND_TOPMOST = -1
HWND_NOTOPMOST = -2
WM_CLOSE = 0x0010
WM_NULL = 0x0000
SMTO_ABORTIFHUNG = 0x0002
DWMWA_EXTENDED_FRAME_BOUNDS = 9
DWMWA_CLOAKED = 14
REGION_ERROR = 0
EVENT_SYSTEM_MOVESIZEEND = 0x000B
WINEVENT_OUTOFCONTEXT = 0x0000
WINEVENT_SKIPOWNPROCESS = 0x0002
