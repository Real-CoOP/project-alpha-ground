"""Save the image on the Windows clipboard (e.g. after ChatGPT's "Copy image") to a PNG.

Usage:
  python save_clipboard_image.py --clear                  # empty the clipboard; run BEFORE clicking Copy image
  python save_clipboard_image.py --out C:/proj/images/egg.png [--wait 15]
"""
import argparse
import ctypes
import os
import sys
import time
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32.GetClipboardData.restype = wintypes.HANDLE
user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalSize.restype = ctypes.c_size_t

CF_DIB = 8


def open_clipboard():
    for _ in range(20):
        if user32.OpenClipboard(None):
            return True
        time.sleep(0.1)
    return False


def read_format(fmt):
    handle = user32.GetClipboardData(fmt)
    if not handle:
        return None
    ptr = kernel32.GlobalLock(handle)
    try:
        return ctypes.string_at(ptr, kernel32.GlobalSize(handle))
    finally:
        kernel32.GlobalUnlock(handle)


def dib_to_bmp(dib):
    # A DIB is a BMP without its 14-byte file header.
    header_size = int.from_bytes(dib[0:4], "little")
    bit_count = int.from_bytes(dib[14:16], "little")
    colors = int.from_bytes(dib[32:36], "little") if header_size >= 40 else 0
    if bit_count <= 8 and not colors:
        colors = 1 << bit_count
    offset = 14 + header_size + colors * 4
    if header_size == 40 and int.from_bytes(dib[16:20], "little") == 3:  # BI_BITFIELDS masks
        offset += 12
    return b"BM" + (14 + len(dib)).to_bytes(4, "little") + b"\0\0\0\0" + offset.to_bytes(4, "little") + dib


def grab():
    if not open_clipboard():
        return None, None
    try:
        png = read_format(user32.RegisterClipboardFormatW("PNG"))
        if png:
            return png, ".png"
        dib = read_format(CF_DIB)
        if dib:
            return dib_to_bmp(dib), ".bmp"
        return None, None
    finally:
        user32.CloseClipboard()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--clear", action="store_true")
    p.add_argument("--out")
    p.add_argument("--wait", type=int, default=15)
    a = p.parse_args()

    if a.clear:
        if open_clipboard():
            user32.EmptyClipboard()
            user32.CloseClipboard()
        print("CLEARED")
        return
    if not a.out:
        sys.exit("ERROR: need --out (or --clear)")

    deadline = time.time() + a.wait
    while time.time() < deadline:
        data, ext = grab()
        if data:
            out = os.path.abspath(a.out)
            if ext == ".bmp":
                # No PNG on the clipboard: keep it as BMP rather than mislabel it.
                out = os.path.splitext(out)[0] + ".bmp"
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)
            print(f"SAVED: {out}")
            return
        time.sleep(0.5)
    sys.exit(f"ERROR: no image on the clipboard after {a.wait}s")


if __name__ == "__main__":
    main()
