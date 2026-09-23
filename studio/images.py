"""Bounded PNG/JPEG metadata parsing for user supplied starting images."""
import base64
import binascii
import struct


MAX_IMAGE_BYTES = 10 * 1024 * 1024


def decode_image(encoded):
    if not isinstance(encoded, str) or len(encoded) > 14_000_000:
        raise ValueError("Starting image must be base64 PNG or JPEG (10 MB maximum)")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Invalid base64 starting image") from exc
    if not raw or len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("Starting image exceeds 10 MB")
    width, height, extension = dimensions(raw)
    if not 1 <= width <= 4096 or not 1 <= height <= 4096 or width * height > 16_000_000:
        raise ValueError("Starting image dimensions exceed 4096 pixels or 16 megapixels")
    return raw, width, height, extension


def dimensions(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n") and len(raw) >= 33 and raw[12:16] == b"IHDR":
        width, height = struct.unpack(">II", raw[16:24])
        return width, height, ".png"
    if raw.startswith(b"\xff\xd8"):
        position = 2
        while position + 4 <= len(raw):
            if raw[position] != 0xff:
                break
            while position < len(raw) and raw[position] == 0xff:
                position += 1
            if position >= len(raw):
                break
            marker = raw[position]
            position += 1
            if marker in (0xd8, 0xd9, 0x01) or 0xd0 <= marker <= 0xd7:
                continue
            if position + 2 > len(raw):
                break
            length = struct.unpack(">H", raw[position:position + 2])[0]
            if length < 2 or position + length > len(raw):
                break
            if marker in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
                if length < 7:
                    break
                height, width = struct.unpack(">HH", raw[position + 3:position + 7])
                return width, height, ".jpg"
            position += length
    raise ValueError("Starting image must be a valid PNG or JPEG")
