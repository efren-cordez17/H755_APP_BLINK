#!/usr/bin/env python3
"""Builds the bank 2 S7 test images and the matching S1 seed files.

Usage:  python make_s7_image.py [--v1 application.bin] [--v2 application2.bin]
                                [--v1-version 1] [--v2-version 2] [--hw-rev 1] [--out test_images]

Writes into the output folder, one pair per test:
  s7_<name>.bin   image for bank 2 S7: write at 0x081E0000
  s1_<name>.bin   64-byte S1 seed: the v1 app header + one IMAGE_READY record that names
                  that image (its header CRC and version): write at 0x08020000
plus s1_stale.bin, which pairs with s7_v2.bin but names a different CRC.

Layouts follow app_header.h (ota_image_hdr_t, app_header_t) and boot_flags.h (boot_flag_rec_t).
"""
import argparse
import os
import struct
import sys
import zlib

from make_header import app_header, APP_MAGIC, APP_MAX_SIZE

APP_START = 0x08040000
IMG_HDR_SIZE = 32
FLAG_REC_MARKER = 0x464C4147             # "FLAG"
STATE_IMAGE_READY = 0x01


def crc32(data):
    return zlib.crc32(data) & 0xFFFFFFFF


def image(payload, version, hw_rev):
    """32-byte image header (magic, version, size, crc, hw_rev, 12 x 0xFF) + payload."""
    hdr = struct.pack('<IIIII', APP_MAGIC, version, len(payload), crc32(payload), hw_rev) + b'\xFF' * 12
    return hdr + payload


def record(state, img_crc, img_version, detail=0):
    """One 32-byte flag record: marker, state, ~state, img_crc, img_version, detail, 8 x 0xFF."""
    return struct.pack('<IIIIIi', FLAG_REC_MARKER, state, ~state & 0xFFFFFFFF,
                       img_crc, img_version, detail) + b'\xFF' * 8


def reset_handler(payload):
    return struct.unpack_from('<I', payload, 4)[0]


def check_app(name, data):
    if len(data) == 0 or len(data) > APP_MAX_SIZE:
        sys.exit('%s is %d bytes; it must be 1..%d' % (name, len(data), APP_MAX_SIZE))
    rh = reset_handler(data)
    if not APP_START <= rh < APP_START + APP_MAX_SIZE:
        sys.exit('%s: reset handler 0x%08X is outside the app area: linked for another address?' % (name, rh))


def patched(data, offset, value):
    out = bytearray(data)
    struct.pack_into('<I', out, offset, value)
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description='Bank 2 S7 test images and S1 seed files')
    ap.add_argument('--v1', default='application.bin')
    ap.add_argument('--v2', default='application2.bin')
    ap.add_argument('--v1-version', type=int, default=1)
    ap.add_argument('--v2-version', type=int, default=2)
    ap.add_argument('--hw-rev', type=int, default=1)
    ap.add_argument('--out', default='test_images')
    a = ap.parse_args()

    v1 = open(a.v1, 'rb').read()
    v2 = open(a.v2, 'rb').read()
    check_app(a.v1, v1)
    check_app(a.v2, v2)
    if v1 == v2:
        print('Warning: %s and %s are the same binary; the update will show no difference' % (a.v1, a.v2))

    good = image(v2, a.v2_version, a.hw_rev)
    if len(good) <= 10000:
        sys.exit('%s is too small for the truncated variant (needs more than 9,968 bytes)' % a.v2)

    # The app linked for 0x08000000 instead of 0x08040000: every address 0x40000 lower
    wrong_link = patched(v2, 4, reset_handler(v2) - (APP_START - 0x08000000))

    flipped = bytearray(good)
    flipped[IMG_HDR_SIZE + len(v2) // 2] ^= 0x01        # one payload bit, after the CRC was taken

    tests = [
        ('v2',         good,                                        'installs; v2 boots'),
        ('bad_magic',  patched(good, 0x00, 0x12345678),             'refused -10 IMG MAGIC ERROR'),
        ('bad_size',   patched(good, 0x08, APP_MAX_SIZE + 1),       'refused -11 IMG SIZE ERROR'),
        ('bad_hwrev',  patched(good, 0x10, a.hw_rev + 1),           'refused -12 IMG HW REV ERROR'),
        ('bad_crc',    bytes(flipped),                              'refused -13 IMG CRC ERROR'),
        ('truncated',  good[:10000],                                'refused -13 IMG CRC ERROR (download cut off)'),
        ('bad_vector', image(wrong_link, a.v2_version, a.hw_rev),   'app accepts O; bootloader refuses -15 IMG VECTOR ERROR'),
    ]

    os.makedirs(a.out, exist_ok=True)
    s1_head = app_header(v1, a.v1_version)
    print('%-12s %-10s %-7s %-3s %s' % ('test', 'hdr crc', 'size', 'ver', 'expected (s7_<test>.bin + s1_<test>.bin)'))
    for name, s7, expect in tests:
        hdr_version, hdr_size, hdr_crc = struct.unpack_from('<III', s7, 4)
        open(os.path.join(a.out, 's7_%s.bin' % name), 'wb').write(s7)
        open(os.path.join(a.out, 's1_%s.bin' % name), 'wb').write(
            s1_head + record(STATE_IMAGE_READY, hdr_crc, hdr_version))
        print('%-12s 0x%08X %-7d %-3d %s' % (name, hdr_crc, hdr_size, hdr_version, expect))

    stale_crc = crc32(good[IMG_HDR_SIZE:]) ^ 0x00000001
    open(os.path.join(a.out, 's1_stale.bin'), 'wb').write(
        s1_head + record(STATE_IMAGE_READY, stale_crc, a.v2_version))
    print('%-12s 0x%08X %-7s %-3d %s' % ('stale', stale_crc, '-', a.v2_version,
                                        'refused -14 CRC MISMATCH (s7_v2.bin + s1_stale.bin)'))

    h = good[:20]
    print('\ns7_v2.bin header: magic %08X  version %08X  size %08X  crc %08X  hw_rev %08X'
          % struct.unpack('<IIIII', h))
    print('Files are in %s/. Write s7_* at 0x081E0000 and s1_* at 0x08020000.' % a.out)


if __name__ == '__main__':
    main()