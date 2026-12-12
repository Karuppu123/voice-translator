import zlib
import struct
import traceback
from logger_config import get_logger

logger = get_logger()

def generate_app_icon_png(size=192):
    try:
        target_size = 512 if size >= 512 else 192
        logger.info(f"Generating PWA app icon PNG ({target_size}x{target_size})")

        bg = (91, 92, 230)      # #5b5ce6 purple
        fg = (255, 255, 255)    # white microphone icon

        cx = target_size // 2
        cy = int(target_size * 0.42)
        mic_r = int(target_size * 0.14)
        stem_w = int(target_size * 0.05)
        stem_top = cy + mic_r
        stem_bot = int(target_size * 0.72)
        base_w = int(target_size * 0.24)
        base_h = int(target_size * 0.04)

        rows = []
        for y in range(target_size):
            row = bytearray([0])  # PNG filter type 0
            for x in range(target_size):
                dx = x - cx
                dy = y - cy
                in_head = (dx * dx + dy * dy) <= (mic_r * mic_r)
                in_stem = (abs(dx) <= stem_w) and (stem_top <= y <= stem_bot)
                in_base = (abs(dx) <= base_w // 2) and (stem_bot <= y <= stem_bot + base_h)

                if in_head or in_stem or in_base:
                    row.extend(fg)
                else:
                    row.extend(bg)
            rows.append(bytes(row))

        raw_data = b"".join(rows)

        def chunk(tag, data):
            return (
                struct.pack("!I", len(data))
                + tag
                + data
                + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        ihdr = struct.pack("!IIBBBBB", target_size, target_size, 8, 2, 0, 0, 0)
        png_bytes = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw_data))
            + chunk(b"IEND", b"")
        )
        logger.info(f"Generated PWA icon successfully ({len(png_bytes)} bytes)")
        return png_bytes

    except Exception as e:
        logger.error(f"Failed to generate PWA icon:\n{traceback.format_exc()}")
        raise
        
