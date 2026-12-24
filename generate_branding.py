#!/usr/bin/env python3
"""Draws the ROLLX mark (three rolls: one on top, two below, each with a centre
dot) and writes the PNGs used for the launcher icon and the native splash.

Geometry matches lib/widgets/rollx_logo.dart exactly, so the icon on the phone
is the same drawing as the logo inside the app.
"""
import math
import struct
import zlib

ROLL = (0xC2, 0x41, 0x0C)
BACKGROUND = (0xF4, 0xF2, 0xEE)

RADIUS = 0.155
DOT = 0.042
CENTRES = ((0.5, 0.30), (0.335, 0.665), (0.665, 0.665))


def _coverage(dist, radius):
    value = 0.5 + (radius - dist)
    if value <= 0.0:
        return 0.0
    if value >= 1.0:
        return 1.0
    return value


def render(size, scale, background=None, dot_holes=True):
    """Renders the mark into a size x size RGBA buffer."""
    buffer = bytearray(size * size * 4)
    if background is not None:
        for i in range(size * size):
            buffer[i * 4] = background[0]
            buffer[i * 4 + 1] = background[1]
            buffer[i * 4 + 2] = background[2]
            buffer[i * 4 + 3] = 255

    centre = size / 2.0
    box = size * scale
    unit = box
    radius = unit * RADIUS
    dot_radius = unit * DOT
    circles = [
        (centre - box / 2.0 + cx * box, centre - box / 2.0 + cy * box)
        for cx, cy in CENTRES
    ]

    for y in range(size):
        py = y + 0.5
        row = y * size * 4
        for x in range(size):
            px = x + 0.5
            alpha = 0.0
            for (cx, cy) in circles:
                dist = math.hypot(px - cx, py - cy)
                cov = _coverage(dist, radius)
                if cov > 0.0:
                    alpha = cov + alpha * (1.0 - cov)
            if alpha <= 0.0:
                continue
            if dot_holes:
                hole = 0.0
                for (cx, cy) in circles:
                    dist = math.hypot(px - cx, py - cy)
                    cov = _coverage(dist, dot_radius)
                    if cov > 0.0:
                        hole = cov + hole * (1.0 - cov)
                alpha *= (1.0 - hole)
                if alpha <= 0.0:
                    continue
            i = row + x * 4
            dest_a = buffer[i + 3] / 255.0
            out_a = alpha + dest_a * (1.0 - alpha)
            if out_a <= 0.0:
                continue
            for c in range(3):
                src = ROLL[c] / 255.0
                dst = buffer[i + c] / 255.0
                buffer[i + c] = int(round(((src * alpha) + (dst * dest_a * (1.0 - alpha))) / out_a * 255.0))
            buffer[i + 3] = int(round(out_a * 255.0))
    return buffer


def write_png(path, size, buffer):
    raw = bytearray()
    stride = size * 4
    for y in range(size):
        raw.append(0)
        raw.extend(buffer[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    header = struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', header)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as handle:
        handle.write(png)
    print(f'{path}  {size}x{size}  {len(png)} bytes')


if __name__ == '__main__':
    base = 'assets/branding'
    write_png(f'{base}/app_icon.png', 1024, render(1024, 0.62, background=BACKGROUND))
    write_png(f'{base}/app_icon_foreground.png', 1024, render(1024, 0.56, background=None))
    write_png(f'{base}/splash_logo.png', 1152, render(1152, 0.58, background=None))
    write_png(f'{base}/logo_mark.png', 512, render(512, 0.92, background=None))
