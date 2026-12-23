"""Run a program on a Windows desktop that is never shown, so its window can't cover the owner's screen.

It draws on the graphics card as usual, and its window has the focus there, so a game doesn't pause. It
runs below normal priority. Everything it started ends when it does, or when this process ends. Each
run has a desktop of its own. Works for any program; `windowed_run.py` is how to use it.

One thing does cross over: a game that captures the mouse confines the owner's pointer to where its
window would be, and Windows can leave it confined afterwards. `_Pointer` sets it free again.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes as w
import os
import shutil
import subprocess
import sys

_DESKTOP_ACCESS = 0x10000000  # GENERIC_ALL
_SUSPENDED, _BELOW_NORMAL, _NO_CONSOLE_WINDOW = 0x4, 0x4000, 0x08000000
_USE_STD_HANDLES, _INHERIT = 0x100, 0x1
_JOB_EXTENDED_LIMITS, _KILL_ON_CLOSE = 9, 0x2000
_STILL_RUNNING, _FAILED = 0x102, 0xFFFFFFFF
_POLL_MS = 50
_WHOLE_SCREEN = (76, 77, 78, 79)  # left, top, width and height over every monitor
_EACH_WINDOW = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM) if os.name == "nt" else None


class _Startup(ctypes.Structure):
    _fields_ = [
        ("cb", w.DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR),
        ("dimensions", w.DWORD * 7), ("flags", w.DWORD), ("show", w.WORD), ("reserved_size", w.WORD),
        ("reserved_data", ctypes.c_void_p), ("std", w.HANDLE * 3),
    ]


class _Process(ctypes.Structure):
    _fields_ = [("process", w.HANDLE), ("thread", w.HANDLE), ("pid", w.DWORD), ("tid", w.DWORD)]


class _JobLimits(ctypes.Structure):
    _fields_ = [
        ("times", ctypes.c_int64 * 2), ("flags", w.DWORD), ("working_set", ctypes.c_size_t * 2),
        ("processes", w.DWORD), ("affinity", ctypes.c_size_t), ("priority", w.DWORD),
        ("scheduling", w.DWORD), ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4),
    ]


class _Pointer:
    """Undoes a confined pointer, but only one the hidden windows caused: the owner may be playing too."""

    def __init__(self, user: ctypes.WinDLL, desktop: int) -> None:
        self.user, self.desktop = user, desktop
        left, top, width, height = (user.GetSystemMetrics(number) for number in _WHOLE_SCREEN)
        self.screen = (left, top, left + width, top + height)
        self.hidden: set[tuple[int, ...]] = set()
        self.owners = self._area() or self.screen

    def _area(self) -> tuple[int, ...] | None:
        area = w.RECT()
        if not self.user.GetClipCursor(ctypes.byref(area)):
            return None
        return (area.left, area.top, area.right, area.bottom)

    def _inside(self, window: int | None) -> tuple[int, ...] | None:
        """The part of the screen a window draws in."""
        size, corner = w.RECT(), w.POINT()
        if not window or not self.user.GetClientRect(window, ctypes.byref(size)):
            return None
        if not size.right or not size.bottom or not self.user.ClientToScreen(window, ctypes.byref(corner)):
            return None
        left, top, right, bottom = self.screen
        return (max(corner.x, left), max(corner.y, top),
                min(corner.x + size.right, right), min(corner.y + size.bottom, bottom))

    def _note(self, window: int, _: int) -> bool:
        inside = self._inside(window)
        if inside:
            self.hidden.add(inside)
        return True

    def keep_free(self) -> None:
        self.user.EnumDesktopWindows(self.desktop, _EACH_WINDOW(self._note), 0)
        area = self._area()
        if area is None or area == self.owners:
            return
        theirs = self._inside(self.user.GetForegroundWindow())
        if any(_close(area, inside) for inside in self.hidden) and not (theirs and _close(area, theirs)):
            self.user.ClipCursor(ctypes.byref(w.RECT(*self.owners)))
        else:
            self.owners = area


def _close(one: tuple[int, ...], other: tuple[int, ...]) -> bool:
    """A full-screen game confines the pointer to a few pixels less than its window."""
    return all(abs(a - b) <= 4 for a, b in zip(one, other))


def run(command: list[str]) -> int:
    """The command's exit code, with its output going where this process's goes."""
    program = shutil.which(command[0])
    if program is None:
        raise FileNotFoundError(command[0])
    command = [os.path.abspath(program), *command[1:]]  # Windows doesn't find `build/game.exe` as written
    user = ctypes.WinDLL("user32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    user.CreateDesktopW.argtypes = [w.LPCWSTR, w.LPCWSTR, ctypes.c_void_p, w.DWORD, w.DWORD, ctypes.c_void_p]
    user.CreateDesktopW.restype = kernel.CreateJobObjectW.restype = kernel.GetStdHandle.restype = w.HANDLE
    user.EnumDesktopWindows.argtypes = [w.HANDLE, _EACH_WINDOW, w.LPARAM]
    user.GetForegroundWindow.restype = w.HWND
    user.GetClientRect.argtypes = [w.HWND, ctypes.POINTER(w.RECT)]
    user.ClientToScreen.argtypes = [w.HWND, ctypes.POINTER(w.POINT)]
    user.CloseDesktop.argtypes = kernel.CloseHandle.argtypes = kernel.ResumeThread.argtypes = [w.HANDLE]
    kernel.ResumeThread.restype = w.DWORD
    kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
    kernel.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    kernel.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    kernel.GetStdHandle.argtypes = [w.DWORD]
    kernel.SetHandleInformation.argtypes = [w.HANDLE, w.DWORD, w.DWORD]
    kernel.CreateProcessW.argtypes = [
        w.LPCWSTR, w.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, w.BOOL, w.DWORD, ctypes.c_void_p, w.LPCWSTR,
        ctypes.POINTER(_Startup), ctypes.POINTER(_Process),
    ]
    kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    kernel.WaitForSingleObject.restype = w.DWORD
    kernel.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
    kernel.TerminateProcess.argtypes = [w.HANDLE, w.UINT]

    def check(result: int) -> int:
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())
        return result

    desktop = job = pointer = None
    process = _Process()
    try:
        name = f"hidden_run_{os.getpid()}"
        desktop = check(user.CreateDesktopW(name, None, None, 0, _DESKTOP_ACCESS, None))
        job = check(kernel.CreateJobObjectW(None, None))
        limits = _JobLimits(flags=_KILL_ON_CLOSE)
        check(kernel.SetInformationJobObject(job, _JOB_EXTENDED_LIMITS, ctypes.byref(limits), ctypes.sizeof(limits)))

        startup = _Startup(cb=ctypes.sizeof(_Startup), desktop=name, flags=_USE_STD_HANDLES)
        for index, number in enumerate((-10, -11, -12)):
            handle = kernel.GetStdHandle(number & 0xFFFFFFFF)
            if handle:
                kernel.SetHandleInformation(handle, _INHERIT, _INHERIT)
            startup.std[index] = handle
        sys.stdout.flush()
        sys.stderr.flush()
        line = ctypes.create_unicode_buffer(subprocess.list2cmdline(command))
        flags = _SUSPENDED | _BELOW_NORMAL | _NO_CONSOLE_WINDOW
        check(kernel.CreateProcessW(None, line, None, None, True, flags, None, None,
                                    ctypes.byref(startup), ctypes.byref(process)))
        if not kernel.AssignProcessToJobObject(job, process.process):
            error = ctypes.get_last_error()
            kernel.TerminateProcess(process.process, 1)
            raise ctypes.WinError(error)
        pointer = _Pointer(user, desktop)
        check(kernel.ResumeThread(process.thread) != _FAILED)
        # In short waits, so Ctrl+C is heard too.
        while (state := kernel.WaitForSingleObject(process.process, _POLL_MS)) == _STILL_RUNNING:
            pointer.keep_free()
        check(state != _FAILED)
        code = w.DWORD()
        check(kernel.GetExitCodeProcess(process.process, ctypes.byref(code)))
        return code.value
    finally:
        for handle in (process.thread, process.process, job):  # closing the job ends what's still running
            if handle:
                kernel.CloseHandle(handle)
        if pointer:
            pointer.keep_free()
        if desktop:
            user.CloseDesktop(desktop)
