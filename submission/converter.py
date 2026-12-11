"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Hai hằng số lấy từ convention_probe.json (đo trên endpoint của nhóm, không đoán).
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

# Kết quả thăm dò trên Qwen3-VL-4B: norm1000/xyxy cho mean IoU 0.876 trên 3 ảnh probe,
# giả thuyết đứng thứ hai (norm1000/yxyx) chỉ 0.275; relative01 và absolute_pixels gần 0.
INFERRED_SCALE = "norm1000"  # "norm1000" | "relative01" | "absolute_pixels"
INFERRED_ORDER = "xyxy"      # "xyxy" | "yxyx"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if raw_box is None or len(raw_box) != 4:
        raise ValueError(f"raw_box phải có đúng 4 số, nhận {raw_box!r}")
    a, b, c, d = (float(v) for v in raw_box)

    if INFERRED_ORDER == "xyxy":
        x1, y1, x2, y2 = a, b, c, d
    elif INFERRED_ORDER == "yxyx":
        y1, x1, y2, x2 = a, b, c, d
    else:
        raise ValueError(f"INFERRED_ORDER không hợp lệ: {INFERRED_ORDER!r}")

    if INFERRED_SCALE == "norm1000":
        sx = sy = 1.0
    elif INFERRED_SCALE == "relative01":
        sx = sy = 1000.0
    elif INFERRED_SCALE == "absolute_pixels":
        if not img_w or not img_h or img_w <= 0 or img_h <= 0:
            raise ValueError(f"img_w/img_h phải > 0, nhận {(img_w, img_h)}")
        sx, sy = 1000.0 / img_w, 1000.0 / img_h
    else:
        raise ValueError(f"INFERRED_SCALE không hợp lệ: {INFERRED_SCALE!r}")

    xmin, xmax = sorted((x1 * sx, x2 * sx))
    ymin, ymax = sorted((y1 * sy, y2 * sy))
    return [min(1000.0, max(0.0, v)) for v in (xmin, ymin, xmax, ymax)]
