import zlib
import struct

def generate_app_icon_png(size=192):
    size = 512 if size >= 512 else 192
    bg_outer = (244, 245, 251)  # #f4f5fb soft background
    circle_bg = (91, 92, 230)   # #5b5ce6 royal purple
    wave_fg = (255, 255, 255)   # white 3-wave logo

    cx = size // 2
    cy = size // 2
    main_r = int(size * 0.44)

    # Three vertical ovals (small, medium, large from left to right)
    ovals = [
        (cx - int(size * 0.17), cy, int(size * 0.055), int(size * 0.11)),
        (cx - int(size * 0.03), cy, int(size * 0.075), int(size * 0.17)),
        (cx + int(size * 0.14), cy, int(size * 0.095), int(size * 0.23)),
    ]

    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            dx = x - cx
            dy = y - cy
            if (dx * dx + dy * dy) > (main_r * main_r):
                row.extend(bg_outer)
                continue

            in_wave = False
            for ox, oy, rx, ry in ovals:
                ndx = (x - ox) / rx
                ndy = (y - oy) / ry
                if (ndx * ndx + ndy * ndy) <= 1.0:
                    in_wave = True
                    break

            row.extend(wave_fg if in_wave else circle_bg)
        rows.append(bytes(row))

    raw_data = b"".join(rows)

    def chunk(tag, data):
        return (
            struct.pack("!I", len(data))
            + tag
            + data
            + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw_data))
        + chunk(b"IEND", b"")
    )
    
