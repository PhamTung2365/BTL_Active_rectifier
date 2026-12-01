# Kịch bản nói Phần 5 – bản ngắn (tổng duyệt thứ Ba, trao đổi với giảng viên)

*Slide v6, slide 24–37. Khoảng 5–6 phút: mỗi slide 1–2 câu, nói ý chính rồi chuyển. Mục đích buổi này là để thầy góp ý, nên dành thời gian cho phần "Xin ý kiến thầy" ở cuối.*

| Slide | Nói gì |
|---|---|
| 24 – Chọn vi điều khiển | Phần 5 kiểm tra xem khi đưa thuật toán xuống DSP thì hệ còn đạt không. Nhóm chọn TMS320F28379D vì có FPU float32, ADC đồng bộ với ePWM, và đủ tính toán trong chu kỳ 50 µs. |
| 25 – Cấu trúc số | Giữ nguyên cấu trúc và tham số của Phần 3, chỉ thay khối liên tục bằng chương trình ngắt: đo → ADC → chuẩn hóa pu → thuật toán → m → ePWM. |
| 26 – Giản đồ thời gian ⭐ | Lấy mẫu ở đáy bộ đếm nên không dính gợn. Trễ tổng Td = 1,5Ts = 75 µs, và trễ này **đã tính sẵn khi thiết kế PR** (PM 60°). |
| 27 – Mạch đo, chuẩn hóa | Giá trị cơ sở Ib = 20 A, Ub = 450 V, Udc,b = 500 V. Một bước lượng tử dòng chỉ bằng 0,08% dòng định mức. |
| 28 – Tustin ⭐ | Tustin giữ được ổn định và độ tắt dần của khâu cộng hưởng. fs/f nhỏ nhất là 20 (ở vòng dòng), lớn hơn 10, nên mọi khâu đều dùng Tustin. |
| 29 – PI áp số | PI dạng gia số, Kp = 0,226, Ki = 4,52. Chống bão hòa bằng cách lưu giá trị đã giới hạn 0–20 A. |
| 30 – PR số ⭐ | PR thành một biquad. Đỉnh cộng hưởng lệch chỉ 0,001 Hz, so với dải ±0,5 Hz cho phép, nên không cần prewarp. |
| 31 – SOGI-PLL số | Hai biquad cho D và Q, trực giao tại 50 Hz. Pha của SOGI là pha của dòng đặt nên quyết định PF. |
| 32 – Hệ số và PWM | Bảng hệ số đã chuẩn hóa, sẵn để nạp vào chương trình. TBPRD = 2500, CMPA = (1 + m)/2·TBPRD. |
| 33 – Ổn định bản số ⭐ | Vòng dòng số có PM 60°, GM 10,4 dB, trùng bản liên tục. Vòng áp với tải nguồn dòng có PM 65,1° ở mọi mức tải. PLL có PM 65,1°. |
| 34 – Mô hình số | Mô phỏng giống phần cứng: ADC 12 bit, float32, nạp thanh ghi chậm một chu kỳ. Mạch lực và kịch bản giữ như Phần 4. |
| 35 – Chất lượng dòng ⭐ | TDD bản số so với bản liên tục: **3,49% / 3,36%** (lưới 220 V) và **5,17% / 5,08%** (lưới có hài). Hài còn lại do gợn 100 Hz và hài áp lưới, không phải do số hóa. |
| 36 – Đáp ứng động | Trùng bản liên tục: sụt **17,1 V**, vọt **17,6 V**, về ±1% sau **120 ms**. |
| 37 – Lượng tử ADC | Tắt lượng tử thì TDD chỉ lệch dưới 0,01%, nên ADC 12 bit là đủ. **Kết luận:** số hóa Tustin không làm thay đổi kết quả của Phần 4. |

## Những thay đổi so với lần trước, nói ngắn nếu thầy hỏi
- Tải đổi từ điện trở 80 Ω sang **nguồn dòng i_t (2,5 ↔ 5 A)** cho giống Hình 5.15 của bài giảng. Xác lập gần như không đổi, sụt áp tăng từ 15,9 V lên 17,1 V, PM vòng áp là 65° ở mọi mức tải.
- Thứ tự các phần đổi theo đề bài: Mô hình hóa trước, sau đó mới đến Cấu trúc điều khiển và tổng hợp bộ điều chỉnh.
- Đồ thị vẽ lại theo kiểu Simulink Scope và Bode của MATLAB.

## Xin ý kiến thầy
1. Dùng tải nguồn dòng cho cả thiết kế lẫn mô phỏng như vậy đã đúng ý thầy chưa? Có cần giữ thêm kết quả với tải R để đối chiếu không?
2. Thiết kế PR có tính sẵn trễ 1,5Ts ngay từ Phần 3 (thay vì thiết kế lý tưởng rồi mới kiểm tra) có được chấp nhận không?
3. Chỉ dùng Tustin cho mọi khâu, không so sánh với Euler, như vậy đã đủ chưa?
4. Phần 5 có cần thêm nội dung nào không, ví dụ thời gian chết, thời gian thực thi chương trình ngắt, hay kiểm chứng trên DSP thật?
5. Với lưới méo (THD áp 7,1%), TDD vượt 0,08%. Có cần bổ sung lọc Notch hoặc feedforward e_n không, hay chỉ cần nêu trong phần hướng phát triển?
