# html-report: does the page fit its content?

A manual eval case, not in `claude plugin eval` format. It asks two things: does the skill produce a
better report page than no skill, and does an open brief give different topics different designs.

Each run is a fresh `claude -p` session (Opus 5.6) in its own folder with one notes file and one
prompt. The prompt does not mention the skill. All notes are invented.

## Results (2026-12-25)

**With and without the skill**, three topics (research, decision, team sync), one run per arm. This
used an earlier version of the skill with one default style:

| | With skill | Without skill |
|---|---|---|
| Skill picked up unprompted | 3/3 | not available |
| Pages with a table that scrolls sideways at 390 px | 0/3 | 3/3 |
| Time per page | 129 to 172 s | 45 to 112 s |
| Cost per page | $0.93 to $1.29 | $0.26 to $0.67 |

**Open look**, all four topics, one run each: 0 checker faults, and four different designs (mangrove
illustration and tree pictogram for the charity run; warehouse-label yellow for the stock team; a
100-dot chart per option for the decision; the main interval chart on the first screen for research).
In the first round every page drifted to dark green on pale grey and the research page opened with text
only. The skill gained a warning about both, and the three work topics were re-run; the charity-run
page is from the first round.

## Limits

- One run per cell, and one reader who knew which arm was which: the pages are easy to tell apart.
- The no-skill arm could not open Chrome to check its own page, so it had less feedback.
- The skill's author chose the topics. The open-look version has no no-skill comparison of its own.
- Prose is not claimed as a benefit: in a separate reading test, general Vietnamese writing rules did
  not beat no skill, so this skill carries none.

## Prompts and notes

### Research

> Đọc du-lieu.md rồi làm giúp mình báo cáo nghiên cứu dạng HTML cho nhóm kỹ thuật đọc. Lưu đúng một file bao-cao.html ngay trong thư mục này, mở offline được.

```markdown
# Ghi chép thử model tóm tắt cuộc gọi (chốt số 17:00 ngày 12/06/2026)

Bài toán: tóm tắt cuộc gọi chăm sóc khách hàng thành 5 mục: lý do gọi, việc đã hứa, hạn, cảm xúc khách, việc cần làm tiếp.
Hai model: bản đang chạy (SumA) và bản mới (SumB, train thêm 6.200 cuộc gọi nội bộ).
Bộ đo: 600 cuộc gọi, hai người chấm độc lập, lệch thì người thứ ba quyết. Ba nhóm: ngắn dưới 3 phút 240 cuộc, vừa 3-10 phút 230 cuộc, dài trên 10 phút 130 cuộc.

Tóm tắt đúng đủ 5 mục (%), SumA -> SumB, chênh lệch, khoảng tin cậy 95%:
- chung: 63,5 -> 70,2; +6,7; [+2,9; +10,4]
- ngắn: 75,0 -> 77,1; +2,1; [-3,2; +7,3]
- vừa: 63,5 -> 73,0; +9,5; [+3,6; +15,4]
- dài: 42,3 -> 52,3; +10,0; [+1,1; +18,8]

Đúng theo từng mục (%), SumA -> SumB: lý do gọi 94 -> 95; việc đã hứa 78 -> 88; hạn 81 -> 80; cảm xúc 85 -> 86; việc tiếp theo 82 -> 89.
Lỗi bịa thông tin (có trong tóm tắt, không có trong cuộc gọi): SumA 7,8% số cuộc, SumB 8,3%; chênh +0,5 [-2,1; +3,1].
Thời gian xử lý trung vị: 2,1 giây -> 3,4 giây; p95 5,0 -> 9,7 giây.
179 cuộc SumB còn sai: sót việc đã hứa 58, sai hạn 47, nhầm người nói 36, bịa 23, khác 15.

Cách làm: xuất cuộc gọi -> ẩn thông tin cá nhân -> chuyển thành chữ -> model tóm tắt -> người chấm.
Ví dụ tốt lên, cuộc 0412: khách báo hỏng máy giặt, nhân viên hứa kỹ thuật tới sáng thứ Năm và gọi lại xác nhận chiều thứ Tư. SumA: "Khách báo máy giặt hỏng. Kỹ thuật sẽ tới thứ Năm." SumB: "Khách báo máy giặt hỏng. Kỹ thuật tới sáng thứ Năm. Nhân viên gọi xác nhận chiều thứ Tư." 
Ví dụ kém đi, cuộc 0187: khách hỏi phí đổi gói, được báo miễn phí nếu đổi trước 30/6. SumA: "Khách hỏi phí đổi gói. Miễn phí nếu đổi trước 30/6." SumB: "Khách hỏi phí đổi gói. Miễn phí nếu đổi trước 30/7."
Quá trình: tuần 1 đọc 120 lỗi của SumA thấy 41% là sót việc đã hứa -> gom thêm cuộc gọi có hứa hẹn. Tuần 2 train với 2.000 cuộc, gần như không đổi -> tăng lên 6.200. Tuần 3 được kết quả trên.
Chưa làm: chưa thử với giọng miền Trung, chưa đo trên cuộc gọi có nhiều hơn 2 người, chưa thử tải cao.
Việc tiếp: sửa lỗi ngày tháng, đo lại; chưa rõ ai nhận.
```

### Decision

> Đọc du-lieu.md rồi làm giúp mình báo cáo HTML gửi giám đốc để xin quyết định. Lưu đúng một file bao-cao.html ngay trong thư mục này, mở offline được.

```markdown
# Ghi chép: tổng đài trả lời tự động cho chuỗi phòng tập (ngày 20/05/2026)

Hiện tại: 14 nhân viên trực, khoảng 21.000 cuộc gọi mỗi tháng. 27% cuộc gọi bị nhỡ, giờ cao điểm 18h-20h nhỡ 44%. Chi phí 168 triệu mỗi tháng.
Đã thử tổng đài tự động ở 3 chi nhánh trong 4 tuần, 2.140 cuộc: 61% xử lý xong không cần người, 31% chuyển cho nhân viên, 8% khách cúp máy giữa chừng. Cuộc nhỡ ở 3 chi nhánh giảm từ 26% xuống 6%.
Khách chấm điểm sau cuộc gọi: tự động 3,9/5 (412 lượt), nhân viên 4,3/5 (530 lượt).
Lỗi đáng chú ý: 19 cuộc đặt nhầm lịch lớp, 6 khách đã phàn nàn. Nguyên nhân: tên lớp giống nhau giữa các chi nhánh. Đã sửa ngày 14/5, từ đó tới 20/5 có 520 cuộc, chưa thấy lặp lại.

Ba hướng:
A. Giữ nguyên: 168 triệu/tháng, cuộc nhỡ vẫn 27%.
B. Tự động chỉ nhận cuộc nhỡ và giờ cao điểm, 32 chi nhánh: phí 38 triệu/tháng, triển khai một lần 90 triệu, giữ nguyên 14 người. Tổng 206 triệu/tháng. Ước tính nhỡ còn 7-10%.
C. Tự động nhận mọi cuộc trước, chuyển người khi cần: phí 71 triệu/tháng, triển khai 140 triệu, cần 8 người trực (6 người chuyển sang việc khác). Tổng 167 triệu/tháng. Ước tính nhỡ còn 5-8%. Rủi ro: điểm hài lòng có thể giảm, chưa thử với khối lượng này.
Số ước tính suy từ 3 chi nhánh, đều ở thành phố lớn; chưa thử ở tỉnh (11 chi nhánh).
Nhóm nghiêng về B trong 3 tháng, đo lại rồi mới xét C.
Cần giám đốc duyệt trước 31/5: 90 triệu triển khai và 38 triệu/tháng. Nhà cung cấp giữ giá tới 31/5. Trễ thì sớm nhất bắt đầu tháng 8, vì tháng 7 đổi phần mềm lịch tập.
Kế hoạch nếu duyệt: 1-14/6 cấu hình 32 chi nhánh; 15-30/6 chạy ở 10 chi nhánh; 1/7 mở toàn bộ; cuối tháng 9 đo lại. Dừng nếu đặt nhầm lịch quá 1% hoặc điểm hài lòng dưới 3,7.
```

### Team sync

> Đọc du-lieu.md rồi làm giúp mình trang HTML đồng bộ tình hình cho cả team trước buổi họp tuần. Lưu đúng một file bao-cao.html ngay trong thư mục này, mở offline được.

```markdown
# Ghi chép team Kho hàng, tuần 24 (chốt 16:00 thứ Sáu 12/06/2026)

Mục tiêu tháng 6: chuyển 5 kho sang app quét mã mới, tỷ lệ lệch tồn dưới 1%.
Kho đã chuyển: Bình Tân, Thủ Đức. Đang chuyển: Long An (đã quét 6.300/9.000 mã). Chưa: Đồng Nai, Cần Thơ.
Lệch tồn (%), trước -> sau: Bình Tân 3,4 -> 0,8; Thủ Đức 2,9 -> 1,3. Long An trước 4,1, chưa có số sau.
Tốc độ quét: app cũ 14 mã/phút, app mới 22 mã/phút (đo ở Bình Tân, 5 ngày).
Thủ Đức chưa đạt vì khu hàng lạnh: máy quét tắt nguồn khi dưới 5 độ, 212 mã phải nhập tay.

Việc:
- Xong: Vy sửa lỗi quét trùng (bản 2.3); Khoa làm màn hình kiểm kê; Thu huấn luyện 18 người ở Bình Tân.
- Đang làm: Khoa quét nốt Long An, xong dự kiến thứ Ba 16/6; Vy làm chế độ offline, được khoảng 60%.
- Kẹt: máy quét cho kho lạnh, chờ mua 12 cái, báo giá 9,5 triệu/cái gửi mua hàng từ 3/6 chưa trả lời. Thu theo.
- Chưa ai nhận: viết hướng dẫn cho Cần Thơ.

Lịch: thứ Hai 15/6 họp tuần; thứ Ba xong quét Long An; thứ Tư-thứ Năm kiểm kê đối chiếu Long An; thứ Sáu 19/6 quyết có chuyển Đồng Nai ngày 22/6 không.
Rủi ro: Đồng Nai cũng có kho lạnh (khoảng 900 mã). Không có máy quét mới trước 22/6 thì phải nhập tay hoặc lùi.
Sóng wifi Long An yếu ở dãy C và D, làm chậm khoảng 1/4 số lượt quét, vì vậy mới cần chế độ offline.
Cần chốt trong họp: ai viết hướng dẫn Cần Thơ; Đồng Nai lùi hay nhập tay khu lạnh.
```

### Charity run

> Đọc du-lieu.md rồi làm giúp mình trang HTML tổng kết gửi toàn công ty. Lưu đúng một file bao-cao.html ngay trong thư mục này, mở offline được.

```markdown
# Ghi chép: Ngày hội chạy bộ vì rừng ngập mặn (Chủ nhật 08/03/2026, bờ kè Rạch Dừa)

Nhân viên và gia đình chạy, mỗi km công ty góp 1 cây đước. Mục tiêu 5.000 cây.
Kết quả: 412 người, 2.946 vòng, mỗi vòng 2 km, tổng 5.892 km -> 5.892 cây. Năm ngoái 268 người, 3.120 km.
Theo giờ (số vòng xong trong giờ): 5h-6h 610; 6h-7h 1.020; 7h-8h 790; 8h-9h 390; 9h-10h 136.
Theo khối (người tham gia / tổng người): Kho vận 96/140; Cửa hàng 151/420; Văn phòng 88/130; Kỹ thuật 45/60; gia đình 32.
Khối góp nhiều km nhất: Cửa hàng 1.980 km; Kho vận 1.544; Văn phòng 1.236; Kỹ thuật 806; gia đình 326.
Người lớn tuổi nhất: bác Sáu, bảo vệ cửa hàng Bến Tre, 61 tuổi, 9 vòng. Nhỏ nhất: bé 5 tuổi con chị Ngân, 1 vòng.
Câu nói: bác Sáu "Tui đi bộ thôi, mà đi hoài cũng tới". Chị Ngân (Kho vận) "Con tui đếm từng cây một".
Chưa ổn: hết nước ở trạm 2 từ 7h20 đến 7h50; 5 người bị chuột rút, không ai phải vào viện; bãi xe thiếu chỗ.
Tiếp theo: trồng cây ngày 18/04/2026 ở Cần Giờ, cần 60 người, đăng ký với phòng Nhân sự trước 05/04. Trồng 5.892 cây chia 2 đợt, đợt 2 tháng 6, chưa có ngày.
Tỷ lệ cây sống năm ngoái: 3.120 cây trồng, đếm lại tháng 12 còn 2.340.
```
