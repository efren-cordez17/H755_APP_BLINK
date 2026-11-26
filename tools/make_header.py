#!/usr/bin/env python3
"""Builds the 32-byte S1 app header for an app .bin (written at 0x08020000).

Usage:  python make_header.py [app.bin] [version] [output]
Defaults: application.bin 1 app_header.bin

Layout = app_header_t in app_header.h: ota_flag, magic, size, crc, version, then 12 bytes 0xFF.
"""
import struct
import sys
import zlib

APP_MAGIC = 0xABCDEFAB
APP_MAX_SIZE = 128 * 1024 - 32          # 131,040: one 128 KB sector minus the 32-byte image header


def app_header(app, version):
    """S1 header for these app bytes. ota_flag is retired: always 0, as the bootloader writes it."""
    return struct.pack('<IIIII', 0, APP_MAGIC, len(app), zlib.crc32(app) & 0xFFFFFFFF, version) + b'\xFF' * 12


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else 'application.bin'
    version = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    out = sys.argv[3] if len(sys.argv) > 3 else 'app_header.bin'

    app = open(src, 'rb').read()
    if len(app) == 0 or len(app) > APP_MAX_SIZE:
        sys.exit('%s is %d bytes; it must be 1..%d' % (src, len(app), APP_MAX_SIZE))
    open(out, 'wb').write(app_header(app, version))
    print('%s: %d bytes, crc 0x%08X, version %d -> %s (write at 0x08020000)'
          % (src, len(app), zlib.crc32(app) & 0xFFFFFFFF, version, out))