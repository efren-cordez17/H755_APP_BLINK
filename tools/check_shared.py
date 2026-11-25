#!/usr/bin/env python3
"""Checks that the files shared by the bootloader and the blink app are the same in both projects.

Usage:  python check_shared.py <bootloader project folder> <app project folder>
Each folder is the one that holds CM7/, for example ...\\H755_BOOTLOADER\\H755_BOOTLOADER.
Line endings (Windows or Unix) are ignored; every other byte must match.
"""
import os
import sys

SHARED = [
    "Inc/flash_layout.h", "Inc/app_header.h", "Inc/board_cfg.h", "Inc/boot_flags.h",
    "Inc/bl_errors.h", "Inc/crc32.h", "Inc/flash_operations.h", "Inc/bl_image.h", "Inc/bl_log.h",
    "Src/crc32.c", "Src/flash_operations.c", "Src/boot_flags.c", "Src/bl_image.c", "Src/bl_log.c",
]


def read(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


if len(sys.argv) != 3:
    sys.exit(__doc__)

bad = 0
for name in SHARED:
    a = os.path.join(sys.argv[1], "CM7", "Core", name)
    b = os.path.join(sys.argv[2], "CM7", "Core", name)
    if not os.path.isfile(a):
        print("MISSING   " + name + "  (bootloader)")
        bad += 1
    elif not os.path.isfile(b):
        print("MISSING   " + name + "  (app)")
        bad += 1
    elif read(a) != read(b):
        print("DIFFERENT " + name)
        bad += 1
    else:
        print("same      " + name)

if bad:
    print("%d of %d shared files need copying from the bootloader again" % (bad, len(SHARED)))
    sys.exit(1)
print("OK: all %d shared files match" % len(SHARED))