# SPDX-License-Identifier: AGPL-3.0-only
# Additional terms: see NOTICE
"""What kind of picture some bytes are, from their first bytes alone.

Nothing here decodes: the page's container may import this module, and only the worker imports an
image library."""

from typing import Literal

Kind = Literal["jpeg", "png", "webp", "gif", "avif", "heic"]
# The kinds an owner's photo is taken as, in the order the page names them; a HEIC one is told so
TAKEN: tuple[Kind, ...] = ("jpeg", "png", "webp", "gif", "avif")

# The brands of an ISO base media file (its `ftyp` box: the major brand, then the compatible
# ones). AVIF and HEIC are both HEIF files and both may carry `mif1`, so an AVIF brand anywhere
# makes it AVIF; any other HEIF brand is HEIC (HEVC), which the worker cannot read.
_AVIF_BRANDS = frozenset((b"avif", b"avis"))
_HEIC_BRANDS = frozenset((b"heic", b"heix", b"heim", b"heis", b"hevc", b"hevx", b"mif1", b"msf1"))
_MOST_BRANDS = 64  # an ftyp box naming more is read only this far


def _brands(data: bytes) -> set[bytes]:
    """The brands of the `ftyp` box `data` starts with, none when it starts with no such box."""
    if data[4:8] != b"ftyp" or len(data) < 12:
        return set()
    size = int.from_bytes(data[:4], "big")
    end = min(size if size >= 16 else 12, len(data), 16 + 4 * _MOST_BRANDS)
    compatible = (data[i : i + 4] for i in range(16, end - 3, 4))
    return {data[8:12], *compatible}


def sniff(data: bytes) -> Kind | None:
    """`jpeg`, `png`, `webp`, `gif`, `avif` or `heic` by magic bytes, else None."""
    if data[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    brands = _brands(data)
    if brands & _AVIF_BRANDS:
        return "avif"
    if brands & _HEIC_BRANDS:
        return "heic"
    return None
