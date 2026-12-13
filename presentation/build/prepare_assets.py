#!/usr/bin/env python3
"""Prepare logo PNGs (trim only; upscale optional) and the artifact QR code; decode the QR to verify."""
from pathlib import Path
import sys
import cv2
import segno
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
DOI = "https://doi.org/10.5281/zenodo.23299224"


def trim_upscale(src, dst, factor, bg_white):
    im = Image.open(src).convert("RGBA")
    if bg_white:
        base = Image.new("RGBA", im.size, (255, 255, 255, 255))
        diff = ImageChops.difference(Image.alpha_composite(base, im).convert("RGB"), Image.new("RGB", im.size, (255, 255, 255)))
        bbox = diff.point(lambda v: 255 if v > 12 else 0).getbbox()
    else:
        bbox = im.getchannel("A").getbbox()
    pad = 2
    bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
    im = im.crop(bbox)
    im = im.resize((im.width * factor, im.height * factor), Image.LANCZOS)
    im.save(dst)
    return im.size


def main():
    L = ASSETS / "logos"
    print("uh1", trim_upscale(L / "source/uh1_hr.png", L / "uh1.png", 1, True))
    print("ensa", trim_upscale(L / "source/ensa_hr.png", L / "ensa_berrechid.png", 1, True))
    print("i2comsapp", trim_upscale(L / "source/i2comsapp_logo2.png", L / "i2comsapp.png", 2, False))
    q = segno.make(DOI, error='m')
    out = ASSETS / "qr" / "artifact_doi.png"
    q.save(out, scale=24, border=4, dark="#102A43", light="#FFFFFF")
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(out)))
    print("QR decodes to:", data)
    if data != DOI:
        sys.exit("QR mismatch")


if __name__ == "__main__":
    main()
