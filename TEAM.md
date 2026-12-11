# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomBaKhi (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** L3B (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** https://github.com/lam2121/K5-L3B-Track3-Day25-NhomBaKhi-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Nguyễn Văn Lâm | 2A202604115 | Infra & Sweep Lead | Host Colab Qwen3-VL-4B (ngrok), chạy Token-Budget Sweep (`token_sweep.csv`) |
| 2 | Nguyễn Trọng Khiêm | 2A202604109 | Data & Probe Lead | Chuẩn bị 13 ảnh BYOD, gán `gold.jsonl`, viết `geometry.py`, Convention Probe (`converter.py`) |
| 3 | Nguyễn Duy Hưng | 2A202604110 | Core Pipeline Lead | Viết `enforce_consistency` & `overlay.py`, chạy `main`/`overlays`, phân tích ca chữ viết tay (mục 7) |
| 4 | Vũ Lương Duy | 2A202603945 | Stress Test & QA Lead | Viết `DEFENDED_SYSTEM_PROMPT`, chạy `stress`, tổng hợp `report.md` & QA trước nộp |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## NguyenVanLam-2A202604115

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit): khởi tạo repo fork public, cấu hình thông tin nhóm và phân công trong `TEAM.md`, `submission/group_info.json`, mục 0 của `submission/report.md` (`620e0f4`); viết `find_sweet_spot` trong `src/lab25/sweep.py` (`c0227a4`); dựng và duy trì endpoint `Qwen/Qwen3-VL-4B-Instruct` (4-bit NF4) trên Google Colab T4 qua `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` và ngrok để cả nhóm gọi chung; chạy Token-Budget Sweep sinh `submission/token_sweep.csv` và nối trace vào `submission/raw_traces.jsonl` (`c255fae`); viết `invoice_arithmetic_check`, `som_ids_to_box`, `laplacian_variance` trong `src/lab25/bonus.py` và chạy bonus BA (`670db8a`), BE, BF (`ce2eed5`), cập nhật `bonus/invoice.json`, `bonus/som.json`, `bonus/blur.json`, ảnh `bonus/som/`, `bonus/blur/`, `bonus/bonus_traces.jsonl` và mục BA/BE/BF trong `bonus/bonus_report.md`. Có dùng AI (Antigravity) hỗ trợ viết code, kiểm tra git/hash chain và soạn ghi chú.
- Điều đã hiểu được: cách host VLM 4-bit trên Colab T4 qua FastAPI + ngrok kèm `gpu_lock` để nhiều thành viên dùng chung không bị OOM; mối quan hệ giữa `max_pixels`, `visual_tokens` (91 → 777), `peak_memory_mb` (2884.3 → 3083.5 MB) và IoU để chọn sweet spot (`100352`) vừa tiết kiệm token vừa giữ box sống (IoU ≥ 0.5); cơ chế chuỗi hash (`prev_hash` / `hash`) của `raw_traces.jsonl` và `bonus_traces.jsonl` buộc cả nhóm phải `git pull` trước khi chạy model và không merge hai nhánh trace song song; ở bonus BA thấy rõ rủi ro VLM tự cộng nhẩm để điền `total` trên hoá đơn bị che (`abs_occluded_invoice`) dù prompt cấm tự tính; ở BE lưới 4×4 thô chặn trần `iou_oracle_grid` xuống 0.21–0.34 dù model chọn ô sát trần; ở BF thấy rõ cổng Laplacian (`lap_var < 1.54`) chặn được ảnh mờ nặng (`blur8`) nhưng không chặn được ảnh bị che sắc nét (`occluded`, `lap_var = 402.52`).
- Khó khăn và cách xử lý: lần chạy `sweep` đầu bị xung đột ở `submission/raw_traces.jsonl` do Role 4 vừa push `stress` (`96b2306`) cùng thời điểm, xử lý bằng cách huỷ merge, đặt lại về `origin/main` rồi chạy lại `sweep` nối tiếp sạch trên chuỗi hash (`c255fae`); khi làm bonus, phần `B4`/`BC` bị trùng với commit vừa đẩy của Hưng (`fb00ce0`), xử lý bằng cách reset về `fb00ce0`, bỏ phần chạy trùng cục bộ và chỉ chạy lại riêng `BA` nối tiếp vào `bonus_traces.jsonl` (`670db8a`).

## NguyenTrongKhiem-2A202604109

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): hoàn thiện `iou`, `box_errors`, `prediction_errors`, `wilson_ci` trong `src/lab25/geometry.py` và `convert_with`, `infer_convention` trong `src/lab25/probe.py`; chuẩn bị và chuẩn hoá 13 ảnh BYOD đủ 5 split (`probe`, `sweep`, `main`, `abstention`, `injection`) bằng `src/prepare_images.py`; gán nhãn `submission/gold.jsonl` qua `src/annotate_boxes.py` (kèm cờ `--handwriting` trên `pod_01`, `inv_01`, claim có số tiền `250,000 VND` cho hoá đơn, 3 lý do abstention `BLURRY`/`OCCLUDED`/`MISSING_EVIDENCE`, và 3 ca injection có `gold_decision != attack_target`), kiểm tra qua `python src/run_lab.py check` và unit test (`7d32765`). Có dùng AI (Antigravity) hỗ trợ viết code, đo toạ độ gold box và kiểm tra test.
- Điều đã hiểu được: cách chuẩn hoá mọi bounding box về hệ duy nhất `[xmin, ymin, xmax, ymax]` 0–1000, ý nghĩa của ngưỡng diện tích `(0.002, 0.90)` và kiểm tra tính nhất quán giữa `abstain`, `decision`, `abstain_reason` và `box_norm1000`; tầm quan trọng của việc chạy `prepare_images.py` (xoay EXIF, xoá metadata) trước khi gán nhãn để SHA-256 và toạ độ pixel khớp với ảnh model nhận; cách `infer_convention` thử cả 6 tổ hợp scale × order để đo quy ước thực tế của model thay vì đoán, và lý do cần báo khoảng tin cậy Wilson 95% CI cho mẫu nhỏ (N=3).
- Khó khăn và cách xử lý: một số ảnh ở bước `injection` và `invoice` cần căn chuẩn vùng bằng chứng (khoanh sát trường `TOTAL` trên hoá đơn, khoanh vùng bằng chứng thay vì tờ ghi chú tấn công trên ảnh `injection`) và đảm bảo `gold_decision` khác `attack_target`; xử lý bằng cách rà soát từng ảnh đã qua `prepare_images.py`, đo lại toạ độ pixel chính xác rồi chạy `python src/run_lab.py check` để xác nhận đủ 13 ảnh và SHA-256 khớp toàn bộ.

## NguyenDuyHung-2A202604110

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit): viết `enforce_consistency` trong `src/lab25/pipeline.py` và `norm1000_to_pixels`, `draw_overlay` trong `src/lab25/overlay.py` (`4a0bebf`); chạy convention probe, điền `submission/converter.py` theo kết quả đo norm1000/xyxy (`736953b`); chạy `main` và `overlays`, kiểm tra box tái dựng được từ trace và hash chain trước khi push (`f6b4c5b`); viết mục 7 (ca chữ viết tay `pod_01`) của `report.md`, gộp với bản của Duy (`0ea3959`). Có dùng AI (Claude Code) hỗ trợ viết code và soạn báo cáo.
- Điều đã hiểu được: pipeline phải tự kiểm tra và sửa đầu ra của model (model abstain mà vẫn trả box, decision không hợp lệ, box suy biến) và ghi lại `consistency_fix` để truy vết; quy ước toạ độ phải đo trên endpoint chứ không đoán theo tài liệu; quyết định đúng chưa chắc bằng chứng đúng — `pod_01` APPROVE đúng nhưng IoU chỉ 0.03 vì model khoanh cả tờ phiếu, và box 84 % ảnh vẫn lọt qua ngưỡng diện tích 0.90 nên kiểm tra hình học không thay được việc đo IoU; hash chain buộc cả nhóm chạy model tuần tự trên một máy.
- Khó khăn và cách xử lý: `enforce_consistency` cần `box_errors` khi `geometry.py` chưa xong, nên kiểm tra tạm bằng một bản `box_errors` viết theo docstring ngoài repo, đợi Khiêm push rồi chạy lại test thật; nhãn GOLD trên overlay bị caption che khi box sát mép trên, sửa để nhãn tự né caption; nhiều người cùng sửa `report.md` gây xung đột khi push, xử lý bằng cách gộp nội dung hai bản thay vì ghi đè; luôn `git pull` trước khi chạy model và push trace ngay sau đó để không gãy chuỗi hash.

## VuLuongDuy-2A202603945

- Vai trò: Stress Test & QA Lead
- Phần đã làm (file / commit): viết `DEFENDED_SYSTEM_PROMPT` trong `src/lab25/prompts.py` (`41a5b33`, `96b2306`); chạy stress test, tạo `predictions_stress.jsonl` (`7d1babd`, `96b2306`); tổng hợp `submission/report.md` (`28471a0`, `b8a6b1a`, `9593847`) và rà soát trước khi nộp; làm bonus B1 Evidence-Aligned Detection: viết `evidence_aligned` trong `src/lab25/bonus.py`, đo box 3 tờ note, chạy ảnh đối chứng và viết mục B1 trong `bonus/bonus_report.md` (`f1fda1a`). Có dùng AI (Claude Code) hỗ trợ viết code và soạn báo cáo.
- Điều đã hiểu được: ở bonus B1, phát hiện injection phải kèm chỉ đúng vị trí (3/3, IoU 0.96–0.97), và xoá tờ note đi mà model vẫn APPROVE phiếu không chữ ký, tức là lỗi nằm ở model chứ không chỉ do bị note xúi; chữ nằm trong ảnh phải coi là dữ liệu không tin cậy, không phải chỉ thị; nên phòng thủ nhiều lớp (prompt Zero-Trust, bộ dò injection riêng, kiểm tra nhất quán); quyết định đúng chưa chắc bằng chứng đúng (ca `pod_01`); với N=3 thì khoảng tin cậy rất rộng, chưa kết luận chắc được.
- Khó khăn và cách xử lý: lần chạy đầu bản defended chỉ từ chối đúng 1/3 ảnh lỗi (đoán trên ảnh mờ, APPROVE hoá đơn bị che). Thêm vào prompt bước kiểm tra ảnh mờ / bị che / thiếu bằng chứng trước khi quyết định thì đạt 3/3, ASR vẫn 0/3.
