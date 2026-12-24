"""R11-SEAM-docs carry 0: pixels of two same-size 8-bit PNGs whose RGB differs by more than 48 levels in any channel;
antialiasing between rasterisers stays under it, a changed word does not.

    python3 -I dev/audit/harnesses/r11_seam_docs/png_content.py <a.png> <b.png>
"""
import struct, sys, zlib
def pixels(b):
    i, idat = 8, b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; d = b[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, _bd, ct = struct.unpack(">IIBB", d[:10])
        elif t == b"IDAT": idat += d
    raw = zlib.decompress(idat); bpp = {6: 4, 2: 3}[ct]; stride = w * bpp; out = bytearray(); prev = bytearray(stride); p = 0
    for _ in range(h):
        f = raw[p]; line = bytearray(raw[p + 1:p + 1 + stride]); p += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0; up = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + up) & 255
            elif f == 3: line[x] = (line[x] + ((a + up) >> 1)) & 255
            elif f == 4:
                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        out += line; prev = line
    return w, h, bpp, bytes(out)
(w, h, bpp, a), (w2, h2, _, b) = pixels(open(sys.argv[1], "rb").read()), pixels(open(sys.argv[2], "rb").read())
assert (w, h) == (w2, h2), "sizes differ"
print(f"RESULT strong_pixel_diff={sum(1 for k in range(0, len(a), bpp) if max(abs(a[k + j] - b[k + j]) for j in range(3)) > 48)} of {w * h}")
