"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    x1, x2 = sorted((x1, x2))
    y1, y2 = sorted((y1, y2))

    def _px(v: float, size: int) -> int:
        return int(round(min(1000.0, max(0.0, v)) * size / 1000.0))

    return [_px(x1, img_w), _px(y1, img_h), _px(x2, img_w), _px(y2, img_h)]


def _font(size: int):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def _label_size(draw: ImageDraw.ImageDraw, text: str, font, pad: int) -> tuple[int, int]:
    l, t, r, b = draw.textbbox((0, 0), text, font=font)
    return r - l + 2 * pad, b - t + 2 * pad


def _label(draw: ImageDraw.ImageDraw, xy, text: str, font, fg, bg, pad: int) -> list[int]:
    """Nhãn chữ trên nền màu đặc, góc trên trái tại xy, luôn nằm trong ảnh. Trả về rect đã vẽ."""
    l, t, _, _ = draw.textbbox((0, 0), text, font=font)
    w, h = _label_size(draw, text, font, pad)
    W, H = draw.im.size
    x = min(max(0, xy[0]), max(0, W - w))
    y = min(max(0, xy[1]), max(0, H - h))
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    draw.text((x + pad - l, y + pad - t), text, font=font, fill=fg)
    return [x, y, x + w, y + h]


def _overlaps(a, b) -> bool:
    return a is not None and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as src:
        im = ImageOps.exif_transpose(src).convert("RGB")
    W, H = im.size
    draw = ImageDraw.Draw(im)
    width = max(3, round(min(W, H) / 200))
    font = _font(max(12, round(min(W, H) / 30)))
    pad = max(2, width // 2)

    boxes = [(norm1000_to_pixels(box, W, H), color, name)
             for box, color, name in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")) if box]
    for (x1, y1, x2, y2), color, _ in boxes:
        draw.rectangle([x1, y1, x2, y2], outline=color, width=width)

    cap_rect = _label(draw, (0, 0), caption, font, (255, 255, 255), (0, 0, 0), pad) if caption else None

    # Nhãn đặt sát cạnh trên của box (GOLD bên trái, PRED bên phải để không đè nhau khi hai box gần
    # trùng); nếu chạm mép ảnh hoặc caption thì chuyển vào trong box, cuối cùng đẩy xuống dưới caption.
    for (x1, y1, x2, y2), color, name in boxes:
        lw, lh = _label_size(draw, name, font, pad)
        lx = min(max(0, x1 if name == "GOLD" else x2 - lw), max(0, W - lw))
        for ly in (y1 - lh, y1 + width, cap_rect[3] if cap_rect else 0):
            if ly >= 0 and not _overlaps(cap_rect, [lx, ly, lx + lw, ly + lh]):
                break
        _label(draw, (lx, ly), name, font, (255, 255, 255), color, pad)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG")
    return out_path
