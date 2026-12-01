# Kịch bản nói Phần 5 – Thiết kế điều khiển số (bản chi tiết, buổi trình bày chính thức)

*Slide v6, Phần 5 gồm slide 24–37. Thời lượng khoảng 12–13 phút. Phần in nghiêng trong ngoặc là gợi ý thao tác, không đọc ra. Dấu ⭐ đánh dấu slide quan trọng, nếu bị giục thời gian thì giữ các slide này.*

**Số liệu cần nhớ (bản v6, tải nguồn dòng i_t):**

| Chỉ tiêu | Liên tục | Số (Tustin) |
|---|---|---|
| TDD, lưới 220 V, 100% tải | 3,36% | 3,49% |
| TDD, lưới có hài | 5,08% | 5,17% |
| Sụt áp 50 → 100% | 17,1 V | 17,1 V |
| Vọt áp 100 → 50% | 17,6 V | 17,6 V |
| Về ±1% | 120 ms | 120 ms |
| Vòng dòng | fc 1 kHz, PM 60°, GM 10,4 dB | trùng |
| Vòng áp | fc 7,0 Hz, PM 65,1°, GM 48,2 dB | trùng |
| PLL | PM 65,7° | PM 65,1° |

---

### Slide 24 – Chọn vi điều khiển
> Phần 4 đã cho thấy bộ điều khiển liên tục đạt yêu cầu. Phần 5 trả lời câu hỏi tiếp theo: khi đưa thuật toán xuống vi điều khiển thật thì hệ có còn đạt không.
>
> Nhóm chọn TMS320F28379D vì ba lý do.
> - Chip có bộ tính số thực FPU, nên lập trình trực tiếp bằng số thực float32.
> - ADC được kích bởi ePWM, nên lấy mẫu đồng bộ với sóng mang.
> - Mỗi chu kỳ ngắt 50 micro giây có khoảng 10 000 chu kỳ lệnh, đủ chạy SOGI-PLL, PI áp và PR dòng, tất cả ở dạng sai phân Tustin.

### Slide 25 – Cấu trúc điều khiển số
> Nhóm **giữ nguyên cấu trúc và tham số đã tổng hợp ở Phần 3**, chỉ thay các khối liên tục bằng một chương trình ngắt.
>
> *(chỉ hình)* Tín hiệu đo đi qua mạch đo về 0–3 V, qua ADC thành mã 0–4095, rồi được chuẩn hóa sang đơn vị tương đối. Đầu ra của thuật toán là hệ số điều chế m, được đổi thành giá trị so sánh của ePWM.
>
> Vì cấu trúc không đổi, mọi khác biệt so với Phần 4 chỉ có thể do số hóa gây ra.

### Slide 26 – Giản đồ thời gian ⭐
> Khác biệt cơ bản của điều khiển số là **trễ**.
> - ADC lấy mẫu tại đáy bộ đếm. Tại thời điểm này dòng điện bằng đúng giá trị trung bình trong chu kỳ đóng cắt, nên không dính gợn.
> - Giá trị so sánh tính xong chỉ có hiệu lực từ chu kỳ sau.
>
> Một chu kỳ tính toán cộng nửa chu kỳ PWM cho tổng trễ **Td = 1,5Ts = 75 micro giây**. Trễ này đã được đưa vào ngay khi tổng hợp bộ PR ở Phần 3 (PM = 60°), nên khi số hóa không phải chỉnh lại tham số.

### Slide 27 – Mạch đo và chuẩn hóa
> Giá trị cơ sở được chọn lớn hơn giá trị lớn nhất khi làm việc: Ib = 20 A, Ub = 450 V, Udc,b = 500 V.
>
> *(chỉ ví dụ)* Dòng định mức 12,86 A cho điện áp vào ADC là 2,464 V. ADC cho mã 3365, chuẩn hóa được 0,643 pu. Một bước lượng tử của dòng là 9,8 mA, khoảng 0,08% dòng định mức. Slide 37 sẽ kiểm chứng rằng ảnh hưởng này không đáng kể.

### Slide 28 – Gián đoạn hóa bằng Tustin ⭐
> Nhóm dùng phương pháp Tustin, tức xấp xỉ tích phân bằng hình thang: s = (2/Ts)·(z−1)/(z+1). Phương pháp này có hai tính chất quan trọng.
> - Nửa trái mặt phẳng s ánh xạ vào trong đường tròn đơn vị, nên **bộ điều khiển liên tục ổn định thì bản số cũng ổn định**.
> - Trục jω ánh xạ lên đường tròn đơn vị, nên **khâu cộng hưởng giữ nguyên độ tắt dần**.
>
> Điều kiện dùng là fs/f lớn hơn 10. *(chỉ bảng)* Khâu khó nhất là vòng dòng với fs/f = 20, vẫn thỏa mãn. Các khâu còn lại có fs/f từ 400 đến hơn 4000.
>
> Vì vậy mọi khâu (PI áp, PR, SOGI, PI của PLL, tích phân góc) đều dùng Tustin với cùng Ts = 50 micro giây.

### Slide 29 – PI áp số
> Thay s bằng Tustin, PI được viết dưới dạng gia số: giá trị mới bằng giá trị cũ, cộng Kp nhân độ thay đổi sai lệch, cộng Ki·Ts/2 nhân tổng hai sai lệch liên tiếp. Hàm truyền số là (0,226274 − 0,226048·z⁻¹)/(1 − z⁻¹).
>
> Chống bão hòa: đầu ra được giới hạn trong 0–20 A, và **giá trị đã giới hạn** được lưu lại cho bước sau, nên tích phân không tiếp tục tăng khi bão hòa.
>
> Sau khi chuẩn hóa, heso_P = 5,654 và heso_I = 5,65·10⁻³.

### Slide 30 – PR số ⭐
> Thay s bằng Tustin vào khâu cộng hưởng, ta được một bộ lọc bậc hai (biquad) với b0 = 0,2732, a1 = −1,99944, a2 = 0,99969.
> - Phương trình sai phân: y_r(k) = b0·[e(k) − e(k−2)] − a1·y_r(k−1) − a2·y_r(k−2).
> - Đầu ra của PR là u_s* = Kpr·e + y_r, với e = i_s − i_s*.
>
> Về méo tần số: Tustin làm đỉnh cộng hưởng dời từ 50 Hz về 49,999 Hz, chỉ lệch 0,001 Hz. Con số này rất nhỏ so với dải ±0,5 Hz mà ωPRc = π cho phép. Biên độ tại 50 Hz vẫn là 1771, bằng bản liên tục. Vì vậy **không cần hiệu chỉnh prewarp**.
>
> Trong DSP, khâu này được cài đặt bằng biquad dạng DF-II chuyển vị, tính bằng float32.

### Slide 31 – SOGI-PLL số
> SOGI được cài đặt bằng hai biquad Tustin, cho hai tín hiệu D và Q. Tại 50 Hz, D = 1∠−0,002° và Q = 1∠−90,002°, nên hai tín hiệu trực giao gần như tuyệt đối. Điều này quan trọng vì **pha của SOGI chính là pha của dòng đặt**, quyết định hệ số công suất.
>
> Bộ PI của PLL và phép tích phân ra góc θ cũng dùng Tustin. Góc được tính trong đơn vị tương đối, từ 0 đến 1, để dùng trực tiếp với hàm sin, cos của bộ tính lượng giác TMU. Biến đổi Park và dòng đặt dùng **cùng một góc θ(k−1)**.

### Slide 32 – Hệ số sau chuẩn hóa và khâu PWM
> Bảng này tổng hợp các hệ số sẵn sàng nạp vào chương trình. Với PR, ba hệ số b là của **cả bộ PR, gồm Kpr và khâu cộng hưởng gộp chung thành một biquad**, đã nhân với Ib/Ub.
>
> Khâu PWM:
> - ePWM 100 MHz đếm lên–xuống ở 20 kHz nên TBPRD = 2500, và CMPA = (1 + m)/2·TBPRD.
> - Ví dụ m = 0,778 cho CMPA = 2222, CMPB = 278.
> - Độ phân giải 1/2500, tương đương khoảng 0,32 V phía xoay chiều.

### Slide 33 – Kiểm tra ổn định bản số ⭐
> Trước khi mô phỏng, nhóm kiểm tra bằng giải tích. Hàm truyền hở gồm PR đã số hóa bằng Tustin, đối tượng 1/(Ls + r_L), và trễ 1,5Ts. *(chỉ hình Bode: đường liên tục và đường Tustin gần như trùng nhau)*
>
> *(chỉ bảng)*
> - Vòng dòng số cho fc = 1 kHz, PM = 60°, GM = 10,4 dB, **trùng với thiết kế liên tục**.
> - Vòng áp: tải là nguồn dòng i_t như Hình 5.15 của bài giảng, nên đối tượng là khâu tích phân ở mọi mức tải. Vòng áp cho fc = 7,0 Hz, PM = 65,1°, GM = 48,2 dB. Dòng đối chiếu với tải R cho PM 79°, cao hơn, nên tải nguồn dòng là trường hợp khắt khe hơn.
> - PLL có PM 65,1°, so với 65,7° của bản liên tục.
>
> Kết luận: giả thiết trễ 1,5Ts ở Phần 3 là đúng.

### Slide 34 – Mô hình mô phỏng số
> Mô hình được xây dựng giống phần cứng:
> - ADC lấy mẫu tại đáy bộ đếm, lượng tử 12 bit.
> - Toàn bộ thuật toán nằm trong hàm ngắt `dsp_isr.m`, tính bằng float32, biến pu, mọi khâu dạng Tustin.
> - Thanh ghi so sánh nạp chậm một chu kỳ, ePWM đếm từ 0 đến 2500.
>
> Mạch lực (tải nguồn dòng nhảy 2,5 ↔ 5 A) và kịch bản thử giữ nguyên như Phần 4, nên so sánh trực tiếp được.

### Slide 35 – Chất lượng dòng lưới ⭐
> Đây là kết quả chính. *(chỉ phổ: cột xanh lá là bản số, cột xanh dương là bản liên tục)*
> - Với lưới 220 V, TDD của bản số là **3,49%**, so với **3,36%** của bản liên tục.
> - Với lưới có hài, hai con số là **5,17%** và **5,08%**.
> - Hệ số công suất vẫn khoảng 0,999, lệch pha khoảng 1,5–1,8°.
>
> Hài bậc 3 là do gợn 100 Hz của u_dc đi qua PI áp. Hài bậc 5 và 7 là do điện áp lưới có hài. Nguồn gốc giống hệt Phần 4, **không phải do số hóa**.

### Slide 36 – Đáp ứng động
> *(chỉ hình: đường liên tục và đường số chồng khít)*
> - Khi nhảy tải, kết quả **trùng khít** với bản liên tục: sụt áp **17,1 V**, vọt áp **17,6 V**, cả hai đều dưới 5% và về ±1% sau khoảng **120 ms**.
> - Khi khởi động, sai lệch dòng lớn nhất 11,4 A trong chu kỳ lưới đầu tiên ở cả hai bản. Lý do là khâu cộng hưởng của PR cần thời gian tạo thành phần e_n trong u_s*.
>
> Kết quả trùng nhau vì vòng áp (7 Hz) và vòng dòng (1 kHz) đều chậm hơn rất nhiều so với tần số lấy mẫu 20 kHz, và trễ 1,5Ts đã nằm sẵn trong thiết kế.

### Slide 37 – Ảnh hưởng của lượng tử ADC
> Cuối cùng, nhóm tắt lượng tử ADC để kiểm tra: TDD chỉ đổi từ 5,17% sang 5,18%, lệch dưới 0,01%, nên ADC 12 bit là đủ. Chênh lệch khoảng 0,1% TDD giữa bản số và bản liên tục đến từ việc lấy mẫu và trễ 1,5Ts.
>
> **Kết luận Phần 5:** số hóa bằng Tustin ở tần số 20 kHz, với trễ đã tính sẵn từ khâu thiết kế, cho kết quả gần như trùng với Phần 4. Phần sóng hài còn lại là do cấu trúc điều khiển, không phải do số hóa. *(chuyển sang Phần 6)*

---

## Câu hỏi dễ gặp
- **"Sao dùng tải nguồn dòng chứ không phải điện trở?"** Để giống sơ đồ Hình 5.15 của bài giảng. Với nguồn dòng, công suất tải chỉ là nhiễu, đối tượng vòng áp là khâu tích phân E/(2·C·Vdc·s) ở mọi mức tải. PM = 65,1° đúng với thiết kế gán cực ξ = 0,707. Tải R thêm một cực ở 1,8 Hz, làm PM tăng lên 79°, nên nguồn dòng là trường hợp khó hơn.
- **"Đổi sang nguồn dòng thì kết quả khác gì?"** Xác lập gần như không đổi (TDD 3,36%). Sụt áp tăng nhẹ từ 15,9 V lên 17,1 V, vì tải R tự giảm dòng khi điện áp sụt, còn nguồn dòng thì không.
- **"Sao PR không dùng prewarp?"** Vì Tustin chỉ làm đỉnh cộng hưởng lệch 0,001 Hz, trong khi dải cho phép là ±0,5 Hz. Biên độ tại 50 Hz vẫn là 1771 (slide 30).
- **"Slide 28 ghi PLL 20 Hz, sao slide 33 lại ra 31,2 Hz?"** 20 Hz là tần số dao động riêng f_n dùng khi thiết kế. 31,2 Hz là tần số cắt của vòng hở.
- **"Bảng chọn f_n ở slide 11 sao PM đều là 65°?"** Với đối tượng tích phân và ξ cố định bằng 0,707, PM chỉ phụ thuộc ξ, không phụ thuộc f_n. f_n chỉ đánh đổi giữa tốc độ và hài bậc 3.
- **"Slide 30 tách Kpr với khâu cộng hưởng, sao bảng ở slide 32 chỉ có một bộ ba hệ số b?"** Hai cách tương đương. Bảng ở slide 32 gộp Kpr vào chung một biquad, và code thực tế dùng cách gộp này.
- **Giả mã ở slide 42 (Phụ lục E):** đã sửa thành `us = -(kp*e + BIQUAD(...))` với e = i_s* − i_s. Cách viết này tương đương với `u_s* = PR(i_s − i_s*)` ở slide 30.
