# Lab 25 — Bonus (NhomBaKhi)

Mọi số liệu dưới đây đến từ endpoint thật `Qwen/Qwen3-VL-4B-Instruct` (Colab T4). Trace nằm ở
`bonus/bonus_traces.jsonl` (8 lời gọi, hash chain riêng, tách khỏi `submission/raw_traces.jsonl`).
Kết quả thô: `bonus/zoom.json`. Chữ đúng: `bonus/bonus_gold.jsonl`. Ảnh crop do tool tạo ra: `bonus/zoom/`.

## B3 — Zoom-in tool agent

**Câu hỏi:** so với ca chữ viết tay ở Bước 6, zoom có đổi kết quả đọc không? Tốn thêm bao nhiêu latency?

**Thiết lập.** Hai ảnh main có chữ viết tay:
- `pod_01`: ca chữ viết tay ở mục 7 của report. Đọc chữ ký, gold "John Carter".
- `inv_01`: đọc dòng TOTAL viết tay, gold "TOTAL: 250,000 VND".

Mỗi ảnh chạy hai cấu hình:
- **Không zoom:** model trả lời trực tiếp.
- **Có zoom:** model được gọi `image_zoom_in_tool(bbox_2d)`, tối đa `max_steps=2` lần. Mỗi lần gọi tool, pipeline
  cắt vùng đó bằng `crop_norm1000`, phóng to để cạnh ngắn ≥ 448 px, rồi hỏi lại model trên ảnh crop.

### Kết quả (bảng tự sinh bởi `run_bonus.py`)

| image_id | use_zoom | answer | gold_text | exact | cer | cer_no_diacritics | diacritic_share |
|---|---|---|---|---|---|---|---|
| inv_01 | False | TOTAL: 250,000 VND | TOTAL: 250,000 VND | True | 0.0 | 0.0 | 0.0 |
| inv_01 | True | *(không có)* | TOTAL: 250,000 VND | False | 1.0 | 1.0 | 0.0 |
| pod_01 | False | John Carter | John Carter | True | 0.0 | 0.0 | 0.0 |
| pod_01 | True | *(không có)* | John Carter | False | 1.0 | 1.0 | 0.0 |

### Từng bước của agent và latency

| image_id | Cấu hình | Lời gọi | Model trả về ở từng bước | Ảnh model nhận (sau resize) | Tổng latency | trace_id |
|---|---|---|---|---|---|---|
| inv_01 | không zoom | 1 | `answer` đúng | 704×544 | **2 427 ms** | `ea66ec95951e4f71` |
| inv_01 | zoom | 3 | tool [543, 803, 934, 889] → tool [0, 0, 1000, 1000] → tool [0, 0, 1000, 1000] | 704×544 → 1536×256 → 1536×256 | **8 598 ms** (×3,5) | `7c2eb00faa144abb`, `3e7851ad35f142b7`, `114044eab749437a` |
| pod_01 | không zoom | 1 | `answer` đúng | 704×544 | **1 163 ms** | `97751b6a83554884` |
| pod_01 | zoom | 3 | tool [497, 737, 887, 899] → tool [71, 132, 729, 875] → tool [0, 0, 1000, 977] | 704×544 → 1120×352 → 1056×352 | **8 379 ms** (×7,2) | `0615602c13d44618`, `a472424ab5994772`, `9c8260efa92c420c` |

### Trả lời

**Zoom có đổi kết quả đọc không? Có, nhưng theo hướng xấu đi.** Không zoom, model đọc đúng nguyên văn cả hai
chuỗi (CER = 0). Có zoom, cả hai lần chạy đều **không trả ra đáp án** (CER = 1.0). Lỗi không nằm ở việc đọc chữ
mà ở **vòng điều khiển của agent**:

- *Lần zoom đầu tiên khoanh rất chính xác.* Box [543, 803, 934, 889] ôm đúng dòng TOTAL của `inv_01`; box
  [497, 737, 887, 899] ôm đúng ô chữ ký của `pod_01` (xem `bonus/zoom/*_zoom1.png`). Ảnh crop rõ nét, và vùng chữ
  được model nhìn ở độ phân giải cao hơn nhiều (dòng TOTAL chiếm toàn bộ khung 1536×256 thay vì một dải nhỏ trong
  khung 704×544).
- *Sau đó model không chịu chốt đáp án.* Trên ảnh đã zoom, model tiếp tục gọi tool với box gần như toàn ảnh
  ([0, 0, 1000, 1000]): đó là một lần "zoom" không phóng to thêm gì. Đến khi hết `max_steps = 2`, câu trả lời
  cuối vẫn là lời gọi tool, nên `answer = None`. Model 4B lượng tử 4-bit chưa biết khi nào nên dừng gọi tool,
  và prompt không nói rõ "sau khi zoom thì phải trả lời".

**Latency tăng thêm:** zoom tốn 3 lời gọi thay vì 1. Tổng latency tăng từ 2,4 s lên 8,6 s (`inv_01`, gấp 3,5 lần)
và từ 1,2 s lên 8,4 s (`pod_01`, gấp 7,2 lần), tức thêm khoảng **6–7 s mỗi ảnh**, mà không đổi lại độ chính xác.

**Liên hệ với Bước 6 (mục 7 của report).** Ở Bước 6, decision của `pod_01` đúng nhưng box khoanh cả tờ phiếu
(IoU 0.030). Ở bonus này, khi được hỏi riêng về chữ ký, lời gọi zoom đầu tiên lại khoanh **đúng** ô chữ ký. Đây
là thêm một bằng chứng cho giả thuyết ở mục 7: lỗi grounding ở Bước 6 đến từ chỉ dẫn mơ hồ ("the package or the
signature") chứ không phải do model không định vị được chữ ký. Hai lần chạy khác prompt, nên đây chỉ là gợi ý,
chưa phải phép thử có đối chứng.

**Kết luận.** Với hai ảnh rõ nét này, zoom **không cần thiết**: model đã đọc đúng ở độ phân giải mặc định. Zoom chỉ
có lợi khi chữ quá nhỏ ở độ phân giải gốc, và khi đó vẫn phải sửa vòng agent: ép trả lời ở bước cuối (không cho
gọi tool khi đã hết lượt), nói rõ trong prompt rằng sau khi zoom phải trả lời, hoặc chặn lời gọi tool có box gần
toàn ảnh. Nhóm **chưa chạy thử** các sửa đổi này.

**Giới hạn.** N = 2 ảnh, mỗi cấu hình chạy 1 lần. Hai ảnh đều sạch và chữ to, nên không đại diện cho ca chữ nhỏ /
mờ là nơi zoom được kỳ vọng có ích.

## BB — CER tiếng Việt có dấu (ghi chú)

Hàm `diacritic_cer` đã viết và test pass (lệnh `zoom` cần hàm này để tính CER), nhưng chữ viết tay trong bộ ảnh
của nhóm là tiếng Anh và chữ số ("John Carter", "TOTAL: 250,000 VND"), không có dấu. Vì vậy `diacritic_share`
luôn bằng 0 và **không trả lời được** câu hỏi của BB. Nhóm không nhận điểm BB.
