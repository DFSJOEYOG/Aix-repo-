"""CPU resizing and sharpening; does not synthesize AI detail."""
from io import BytesIO
from PIL import Image, ImageFilter, ImageOps


def read_photo(raw):
    try:
        with Image.open(BytesIO(raw)) as source:
            if source.format not in ("PNG", "JPEG"):
                raise ValueError("Choose a PNG or JPEG")
            if max(source.size) > 4096 or source.width * source.height > 16_000_000:
                raise ValueError("Photo exceeds 4096 pixels or 16 megapixels")
            source.load()
            return ImageOps.exif_transpose(source).convert("RGBA" if "A" in source.getbands() or "transparency" in source.info else "RGB")
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError("Photo could not be decoded") from exc


def enhance(raw, target, strength):
    photo = read_photo(raw)
    scale = target / max(photo.size)
    size = tuple(max(1, round(side * scale)) for side in photo.size)
    resized = photo.resize(size, Image.Resampling.LANCZOS)
    alpha = resized.getchannel("A") if resized.mode == "RGBA" else None
    result = resized.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.5, percent=round(strength * 200), threshold=0))
    if alpha is not None:
        result.putalpha(alpha)
    # Clear source metadata, including location and orientation.
    result.info.clear()
    output = BytesIO()
    result.save(output, format="PNG")
    return output.getvalue()
