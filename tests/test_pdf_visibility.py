"""Visibility checks for shop thumbnails (pure fixtures, no network)."""

from __future__ import annotations

from PIL import Image, ImageDraw

from shopwatch import pdf


def _transparent(size=512):
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def _compose(rgba):
    composed = pdf.composite_rgba(rgba, pdf.DARK_TILE)
    return composed, rgba.split()[-1].getbbox()


def _thin_dark_render():
    """Dark, thin object on a transparent canvas, like the Benihime katana.

    Its luminance spread is small, so the standard-deviation test alone used
    to call it empty and the PDF showed "Imagen pendiente" for real art.
    """
    image = _transparent()
    draw = ImageDraw.Draw(image)
    draw.line([(70, 460), (440, 50)], fill=(64, 40, 46, 255), width=34)
    return image


def test_thin_dark_render_on_transparency_is_visible():
    composed, bbox = _compose(_thin_dark_render())
    assert pdf.is_visible(composed, bbox) is True


def test_fully_transparent_image_is_not_visible():
    composed, bbox = _compose(_transparent())
    assert pdf.is_visible(composed, bbox) is False


def test_single_tone_opaque_image_is_not_visible():
    flat = Image.new("RGB", (512, 512), (30, 30, 60))
    assert pdf.is_visible(flat) is False


def test_tiny_speck_is_not_visible():
    image = _transparent()
    ImageDraw.Draw(image).rectangle([240, 240, 260, 260], fill=(70, 45, 50, 255))
    composed, bbox = _compose(image)
    assert pdf.is_visible(composed, bbox) is False


def test_colourful_render_is_visible():
    image = Image.new("RGB", (256, 256), (240, 240, 240))
    draw = ImageDraw.Draw(image)
    draw.rectangle([40, 40, 120, 200], fill=(200, 40, 60))
    draw.ellipse([130, 90, 220, 190], fill=(30, 90, 200))
    assert pdf.is_visible(image) is True
