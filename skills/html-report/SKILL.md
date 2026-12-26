---
name: html-report
description: "Design and build a Vietnamese HTML report page (báo cáo HTML, báo cáo R&D, benchmark, báo cáo cho sếp, trang tổng hợp cho team): one standalone file whose look and layout fit its content and readers. Brings optional components, starting styles, a build script and a layout checker. Not for chat replies, messages, tickets or plain documents."
---

# Báo cáo HTML

Đích đến: nội dung được trình bày hiệu quả bằng hình thức hợp với nó, bố cục tốt, lời văn rõ. **Bạn toàn quyền quyết định cách làm:** tham khảo template, phối lại, hay tự thiết kế từ đầu đều được, không cần xin phép và không có cách nào là mặc định. Phần 1 và 2 để suy nghĩ, phần 3 là sàn không được thủng, còn lại là đồ nghề, dùng hay không tùy trang.

Đường dẫn `assets/`, `scripts/` tính từ thư mục của skill này. Cần `python3`; bước kiểm giao diện cần thêm `uv` và Chrome.

## 1. Hiểu nội dung trước

Trả lời trong đầu: ai đọc, đọc trong hoàn cảnh nào (họp, điện thoại, in ra), đọc xong phải biết hay quyết điều gì, và **thứ đáng nhìn nhất trong dữ liệu này là gì**. Một chênh lệch lớn, một dòng thời gian, một lựa chọn giữa ba phương án, một tấm bản đồ, vài câu nói của khách: chính thứ đó nên làm xương sống của trang, chiếm chỗ lớn nhất.

Rồi chọn hình thức theo nó. Trang có thể là bản xin duyệt gọn trong hai màn hình, bài kể chuyện bằng số, bảng tình hình dày thông tin, hay một hình lớn kèm chú giải. Ít nội dung thì làm trang ngắn, đừng kéo cho đủ phần.

## 2. Chọn cách trình bày

Nghĩ ra hai ba hướng khác hẳn nhau, chọn hướng hợp nhất, và tự nói được một câu vì sao hợp với chủ đề và người đọc. Cân nhắc cả màu, chữ, độ dày thông tin, bố cục và kiểu hình. Đừng lấy lại kiểu của trang trước theo quán tính, cũng đừng cố khác cho lạ.

Màu và hình nên gợi từ chính chủ đề: kho hàng, y tế, tài chính, một buổi chạy bộ không cần trông giống nhau. Nói được "màu này vì…" bằng một chi tiết của nội dung. Để tự nhiên thì tay hay trôi về cùng một kiểu: xanh lục hoặc xanh ngọc đậm trên nền xám nhạt, thẻ trắng viền mảnh. Chỉ dùng kiểu đó khi chủ đề thật sự gọi tới nó.

**Báo cáo nghiêm túc cũng phải có hình để nhìn.** Báo cáo số liệu và nghiên cứu hay bị làm thành trang văn bản xếp dọc, đúng nhưng khô. Màn hình đầu nên có một thứ thị giác lớn bên cạnh chữ: biểu đồ chính vẽ to, con số chính kèm hình so sánh, hoặc tranh vẽ đúng chủ đề. Dưới đó dùng hết bề ngang và đổi nhịp: chỗ hình lớn, chỗ hai cột, chỗ dải màu, chỗ ví dụ thật.

Ba cách làm, chọn cách nào cũng được:

- **Dùng style có sẵn:** `<meta name="skin" content="google">` (nền sáng, khối bo lớn, mảng màu nhạt, nhiều màu), `apple` (tiêu đề rất lớn, nhiều khoảng trống, ít màu), `ink` (trắng, navy, hợp để in).
- **Tự phối trên khung có sẵn:** `skin` là `none` hoặc một style gần ý, rồi viết `<style>` ở đầu thân bài. Nó được áp cuối cùng nên đè được mọi thứ. Đổi các biến là cả trang đổi theo: `--bg --surface --ink --head --sub --line --row --tint` (nền và chữ), `--accent --accent-soft --base` (thứ đang bàn và mốc so sánh), `--c1`…`--c5` (biểu đồ), `--good --bad --warn`, `--hero --hero2 --artb --artg` (đầu trang và tranh). Đổi thêm font, bo góc, đường kẻ, bề rộng, bố cục đầu trang tùy ý. Nền tối cũng được, nhớ đặt lại đủ các biến.
- **Viết HTML từ đầu** khi khung có sẵn không hợp. Vẫn một file độc lập, không tải gì từ mạng, vẫn chạy bước kiểm.

Ba template `assets/template-research.html`, `template-executive.html`, `template-team.html` là **ví dụ cách ghép thành phần**, số trong đó là bịa. Mở để xem cú pháp; không cần theo cấu trúc, thứ tự phần hay style của chúng. Tranh đầu trang, dãy ô số, số thứ tự phần đều là tùy chọn: chỉ dùng khi giúp người đọc.

Kinh nghiệm để trang không nhìn rẻ hay chán: phủ mảng lớn bằng màu bão hòa dễ rẻ tiền; cả trang một màu tối và chỉ có chữ thì buồn ngủ; mọi khối cùng một kiểu thẻ thì không biết nhìn đâu. Nên có một điểm nhấn rõ, cỡ chữ chênh nhau đủ mạnh, nhịp dày thưa thay đổi, và màu nào cũng có việc của nó. Font lạ thì kiểm dấu tiếng Việt có hiện đúng không.

## 3. Sàn chất lượng, trang nào cũng phải đạt

**Đúng**
- Không bịa số, tên người, nguyên nhân, lựa chọn. Thiếu thì ghi là chưa có. Số tự tính thì nói cách tính.
- Số có đơn vị và mốc so sánh. Chênh lệch mà khoảng tin cậy còn chứa 0 thì ghi "chưa kết luận". Không so hai số đo khác cách mà không nói.
- Tranh, icon và màu không được gợi điều dữ liệu không nói. Xanh lá và đỏ mang nghĩa tốt lên, kém đi thì chỉ dùng khi có bằng chứng.
- Không đưa dữ liệu cá nhân hay dữ liệu bệnh nhân vào ví dụ.

**Dễ hiểu**
- Màn hình đầu tự đủ: kết luận bằng lời thường, con số chính, điều bất lợi lớn nhất, việc cần người đọc làm nếu có.
- Trang là **một mạch dọc đầy đủ**, không chia cả trang thành tab. Tab chỉ nằm trong một khung để đổi giữa các bản của cùng một ví dụ (trước, sau, đáp án), và kết quả so sánh vẫn ghi ở ngoài.
- Mỗi hình, mỗi bảng trả lời một câu hỏi và nhìn 5 giây là hiểu. Tên hình nên là chính câu hỏi đó: "Cứ 100 từ thì đọc sai bao nhiêu từ?" thay cho "WER theo nhóm, trước và sau". Phải giải thích từng cột thì sửa bảng.
- Tên riêng và mã nội bộ được giải thích ở lần đầu, hoặc thay bằng tên người đọc hiểu. Chi tiết tra cứu để cuối trang.

**Không vỡ**
- Đọc được ở 1440px và 390px, không tràn ngang; chữ từ 13px, đủ tương phản; mở offline được.

## 4. Chọn hình theo câu hỏi

So vài giá trị: thanh ngang. Trước và sau: chấm nối. Chênh lệch kèm sai số: biểu đồ khoảng. Thay đổi theo thời gian: đường. Phần của một tổng: donut hoặc thanh chồng, 3 đến 6 phần. Nhiều nhóm × nhiều hệ thống: bảng tô nhiệt. Quy trình thẳng: các bước. Hệ thống có nhánh: sơ đồ. Lịch: gantt. Việc của team: bảng cột. Chọn phương án: các thẻ cùng thứ tự mục. Tra số chính xác: bảng. Có hình khác kể chuyện tốt hơn thì tự vẽ bằng SVG.

- Có đầu ra thật (câu trả lời, ảnh, văn bản) thì đưa một hai ví dụ, có cả ví dụ kém đi.
- Đặt lời giải thích cạnh hình của nó. Bảng ít cột đừng kéo giãn hết trang. Một dữ liệu không vẽ hai lần.
- Số nhiều hoặc sẽ cập nhật lại thì cho script đọc từ file nguồn, đừng chép tay.

## 5. Bộ khung, dùng khi thấy hợp

`python3 scripts/build_report.py body.html out.html` nhúng CSS, font, icon, mục lục và sơ đồ vào một file. `<meta name="nav" content="numbered|plain|none">` chọn mục lục có đánh số, chỉ mục lục, hoặc không có gì.

| Cần | Dùng |
|---|---|
| Một phần của trang | `<section class="part" id="ket-qua" data-nav="Kết quả"><h2>…</h2>`; mục lục và số thứ tự tự sinh. Phần đầu không cần `h2` |
| Hai hình cùng loại cạnh nhau | `.duo` trong một `figure` |
| Mỗi đối tượng một thẻ, mục nào cũng theo cùng thứ tự | `.cards` với `.cd`: `.hd` (tên và `.pill`), mô tả, `.nums`, `p.lim` nói giới hạn |
| Nhãn trạng thái ngắn | `.pill.ok`, `.pill.wait`, `.pill.no-go` |
| Vài điểm chính đánh số | `ol.points`, tối đa 5, mỗi điểm một câu |
| Tab để đổi giữa các bản của một ví dụ | `<div class="switch"><div data-title="Trước">…</div><div data-title="Sau">…</div></div>` |
| Khung | `figure` cho hình và bảng, `.card` cho chữ, `.cols` để đặt cạnh nhau; đoạn chữ dài trải hết trang thì `.card.two` chia hai cột |
| Bảng rộng trên điện thoại | thêm lớp `wide` cho bảng nào checker báo `TABLE SCROLLS`, kể cả `table.fit` |
| Chú thích | `<figcaption><b>Hình 1.</b> Câu hỏi?<small>Cách đọc.</small></figcaption>` |
| Icon | `{icon:tên}`; tên có trong `assets/icons.json` |
| Sơ đồ | khối JSON `<script type="application/json" class="diagram">`; cú pháp ở đầu `build_report.py`. Lỗi chữ dài hoặc mũi tên đè ô thì script dừng và nói chỗ sai |
| Tỷ trọng kèm chú giải | `.dn` bọc `.donut` và `ul.legend` |
| Hơn kém so với mốc, không cần khoảng sai số | `.dvs` với các `.dv.good`, `.dv.bad` |
| Tiến độ một việc đang chạy | `.prog` |
| Điều kiện, việc cần kiểm | `ul.ck` có icon |
| So từng từ giữa hai bản | `.words`, từ khác thêm lớp `w` |
| Trang tài liệu thu nhỏ | `.doc` với các `<i style="--x;--y;--w;--h;--c">`, tọa độ 0–1000 |

Trong tranh SVG đầu trang (`.art`), các lớp `p a b g s l` và `fill="var(--c1)"` tự đổi màu theo style.

## 6. Kiểm trước khi đưa

1. `uv run scripts/check_report.py out.html --shots DIR` chụp cả trang ở hai cỡ màn hình và báo lỗi. Chạy được với mọi trang HTML. Sửa hết lỗi; dòng `WARN` chỉ là gợi ý, bỏ qua được nếu có lý do.
2. **Mở từng ảnh ra xem bằng mắt người thiết kế.** Mắt có biết nhìn đâu trước không? Có chỗ trống vô nghĩa, chữ đè, hai màn hình liền nhau giống hệt nhau không? Màn hình đầu có gì để nhìn ngoài chữ không? Trang này trông có đúng là về chủ đề này không, hay thay chữ là thành báo cáo khác? Chưa ổn thì sửa rồi chụp lại.
3. Đối chiếu số trên trang với nguồn.

Nhiều bản cho người dùng chọn thì gom vào một trang có nút chuyển, đừng mở hàng loạt file. Không mở được trình duyệt thì nói thẳng là chưa xem được giao diện.
