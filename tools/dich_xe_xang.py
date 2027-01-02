"""Bảng dịch tiếng Anh cho các trang xe xăng (/xe-may/...). Được tools/build-en.py gọi.

Các trang này cùng một khuôn nên dịch theo 4 lớp, chạy lần lượt:
  1. NUT: nguyên một đoạn chữ giữa hai thẻ (nhãn thông số, tiện ích, tiêu đề).
  2. CAU: câu hoặc cụm nằm trong đoạn dài hơn, chuỗi dài chạy trước.
  3. MAU_CAU: câu theo mẫu có tên xe, giá.
  4. Tên phiên bản, tên màu, số đo và giá: ghép theo quy tắc.
build-en.py vẫn báo lỗi nếu còn sót chữ tiếng Việt.
"""
import re

# Trang tiếng Việt -> đường dẫn tiếng Anh
TRANG = {
    "xe-may/index.html": "honda-motorcycles",
    "xe-may/sh350i-2027/index.html": "honda-sh350i-2027",
    "xe-may/sh2027/index.html": "honda-sh-2027",
    "xe-may/sh-mode-2027/index.html": "honda-sh-mode-2027",
    "xe-may/vision/index.html": "honda-vision",
    "xe-may/lead/index.html": "honda-lead-125",
    "xe-may/air-blade/index.html": "honda-air-blade",
    "xe-may/vario125/index.html": "honda-vario-125",
    "xe-may/wave-alpha/index.html": "honda-wave-alpha-110",
    "xe-may/wave-rsx/index.html": "honda-wave-rsx",
    "xe-may/future-125/index.html": "honda-future-125",
    "xe-may/super-cub-125/index.html": "honda-super-cub-125",
    "xe-may/winner-r/index.html": "honda-winner-r",
}

PHIEN_BAN = {"Thể Thao": "Sport", "Đặc Biệt": "Special", "Cao Cấp": "Premium", "Tiêu Chuẩn": "Standard"}
# "Xanh" là xanh lá ở SH Mode và Winner R, xanh cổ vịt ở SH 350i, còn lại là xanh dương
XANH = {"sh-mode-2027": "Green", "winner-r": "Green", "sh350i-2027": "Teal"}
MAU_RIENG = {"Đen Nhám": "Matte Black", "Bạc Ánh Kim": "Metallic Silver", "Đen Aura Black": "Aura Black",
             "Trắng Ngọc Trai": "Pearl White", "Đen Vành Cam": "Black, orange wheels", "Đen Vành Trắng": "Black, white wheels"}
MAU_TU = {"Đen": "Black", "Đỏ": "Red", "Trắng": "White", "Xám": "Grey", "Bạc": "Silver", "Nâu": "Brown", "Xanh": "Blue"}

NUT = {
    # Khung trang
    "Chọn phiên bản và màu xe": "Choose an edition and colour",
    "Chọn dòng máy": "Choose an engine size",
    "So sánh màu sắc giữa các phiên bản": "Colours by edition",
    "Các phiên bản khác nhau chỗ nào?": "How do the editions differ?",
    "← Xem tất cả xe &amp; bảng giá": "← See all models &amp; prices",
    "Giá bán lẻ đề xuất của Honda Việt Nam, chưa gồm phí đăng ký, biển số và bảo hiểm.":
        "Honda Vietnam suggested retail price. Registration, number plate and insurance are extra.",
    "Giá bán lẻ đề xuất, chưa gồm phí đăng ký, biển số và bảo hiểm.":
        "Suggested retail price. Registration, number plate and insurance are extra.",
    "Giá tại cửa hàng từ 39 triệu đồng.": "Our store price starts from VND 39 million.",
    "Tiêu chuẩn khí thải Euro 4": "Euro 4 emissions standard",
    "Đạt chuẩn khí thải Euro 4": "Meets the Euro 4 emissions standard",
    "Trình duyệt của bạn không hỗ trợ video.": "Your browser does not support video.",
    "Xem thiết kế và tiện ích của xe. Có xe giao ngay ở cả hai chi nhánh.":
        "See the design and features. In stock at both stores.",
    "Thông số Super Cub 125": "Super Cub 125 specifications",
    "Thông số Wave Alpha 110": "Wave Alpha 110 specifications",
    "Chọn Air Blade 160 hay 125?": "Air Blade 160 or 125?",
    "Chọn SH 160i hay SH 125i?": "SH 160i or SH 125i?",
    "Chọn bản Street hay Đặc Biệt?": "Street or Special?",
    # Nhãn thông số
    "Bình xăng": "Fuel tank", "Công suất tối đa": "Maximum power", "Khoảng sáng gầm": "Ground clearance",
    "Khối lượng": "Weight", "Mô men cực đại": "Maximum torque", "Mức tiêu thụ nhiên liệu": "Fuel consumption",
    "Độ cao yên": "Seat height", "Động cơ": "Engine", "Chuẩn khí thải": "Emissions standard",
    "Phanh ABS bánh trước": "Front-wheel ABS", "Dài x rộng x cao": "Length x width x height",
    "Hộp số": "Gearbox", "Dung tích xi lanh": "Engine displacement", "Hộc đồ dưới yên": "Under-seat storage",
    "Khóa thông minh": "Smart key", "Vành xe": "Wheels", "Bánh trước": "Front wheel", "Phanh trước": "Front brake",
    "Phanh": "Brakes", "Phanh CBS": "CBS brakes", "Ghi đông": "Handlebar", "Kết nối Bluetooth My Honda+": "My Honda+ Bluetooth",
    "Phanh ABS 2 kênh": "Dual-channel ABS", "Màn hình LCD": "LCD display",
    # Giá trị thông số
    "Có": "Yes", "Không": "No", "4 số tròn": "4-speed rotary", "6 cấp": "6-speed",
    "Vành nan hoa": "Spoked wheels", "Vành đúc": "Cast wheels", "Phanh cơ": "Drum brake", "Phanh đĩa": "Disc brake",
    "Ghi đông trần": "Naked handlebar", "Ghi đông ốp kín": "Enclosed handlebar",
    "Phanh kết hợp CBS": "Combined Braking System (CBS)", "ABS bánh trước": "Front-wheel ABS",
    "Tìm xe, mở khóa từ xa": "Find your bike, remote unlock",
    "Tìm xe, mở khóa từ xa, báo động": "Find your bike, remote unlock, alarm",
    "Bản Thể Thao": "Sport edition", "Cả ba phiên bản": "All three editions",
    "ABS 2 kênh kèm kiểm soát lực kéo HSTC (bản Thể Thao, Đặc Biệt, Cao Cấp), CBS (bản Tiêu Chuẩn)":
        "Dual-channel ABS with HSTC traction control (Sport, Special, Premium); CBS (Standard)",
    "133 kg (bản Tiêu Chuẩn), 134 kg (các bản còn lại)": "133 kg (Standard), 134 kg (other editions)",
    "111 kg (bản Thể Thao), 110 kg (các bản còn lại)": "111 kg (Sport), 110 kg (other editions)",
    "eSP+ 4 van, 124,8 cm³, làm mát bằng chất lỏng": "eSP+ 4-valve, 124.8 cm³, liquid-cooled",
    "eSP+ 4 van, 1 xi lanh, làm mát bằng chất lỏng": "eSP+ 4-valve, single cylinder, liquid-cooled",
    "eSP+ 4 van, 4 kỳ, 1 xi lanh, làm mát bằng chất lỏng": "eSP+ 4-valve, 4-stroke, single cylinder, liquid-cooled",
    "eSP, PGM-FI, 125 cm³, làm mát bằng chất lỏng": "eSP, PGM-FI, 125 cm³, liquid-cooled",
    "eSP, 4 kỳ, 1 xi lanh, 109,5 cm³, làm mát bằng không khí": "eSP, 4-stroke, single cylinder, 109.5 cm³, air-cooled",
    "1 xi lanh, 124,9 cm³, làm mát bằng không khí": "Single cylinder, 124.9 cm³, air-cooled",
    "4 kỳ, 1 xi lanh, 109,2 cm³, làm mát bằng không khí": "4-stroke, single cylinder, 109.2 cm³, air-cooled",
    "PGM-FI, 1 xi lanh, 109,2 cm³, làm mát bằng không khí": "PGM-FI, single cylinder, 109.2 cm³, air-cooled",
    "PGM-FI, 1 xi lanh, 123,9 cm³, làm mát bằng không khí": "PGM-FI, single cylinder, 123.9 cm³, air-cooled",
    "DOHC 4 van, 149,2 cm³, làm mát bằng chất lỏng": "DOHC 4-valve, 149.2 cm³, liquid-cooled",
    # Tiện ích: tên
    "Khóa thông minh Smart Key": "Smart Key", "Cổng sạc USB-C": "USB-C charging port", "Cổng sạc USB-A": "USB-A charging port",
    "Màn hình màu TFT 4,2 inch": "4.2-inch colour TFT display", "Đèn LED Ánh Sáng Pha Lê": "Crystal Light LED headlight",
    "Đèn trước luôn sáng": "Always-on headlight", "Ổ khóa 4 trong 1": "4-in-1 lock", "Ổ khóa 3 trong 1": "3-in-1 lock",
    "Khí thải giảm khoảng 60%": "About 60% lower emissions", "Khí thải giảm khoảng 32%": "About 32% lower emissions",
    "Cốp 23,2 lít": "23.2-litre under-seat storage", "Cốp 18,5 lít": "18.5-litre under-seat storage",
    "Cốp 18 lít": "18-litre under-seat storage", "Cốp trên 37 lít": "Over 37 litres of under-seat storage",
    "Cốp dưới yên 28 lít": "28-litre under-seat storage", "Cốp dưới yên rộng": "Roomy under-seat storage",
    "Hộc trước sâu": "Deep front pocket", "Hộc trước có nắp": "Lidded front pocket",
    "Hộc trước có nắp và cổng USB-C": "Lidded front pocket with USB-C port",
    "Đồng hồ kim kết hợp màn hình số": "Analogue dial with digital display",
    "Đồng hồ kỹ thuật số âm bản": "Negative LCD digital dash", "Đèn pha LED": "LED headlight",
    "Đèn LED toàn bộ": "Full LED lighting", "Ngắt động cơ tạm thời": "Idling Stop",
    "Tiết kiệm xăng": "Fuel efficient", "Xe nhẹ 96 kg": "Light at 96 kg", "Phun xăng điện tử PGM-FI": "PGM-FI fuel injection",
    "Côn hỗ trợ và chống trượt hai chiều": "Assist and slipper clutch", "Xích O-Ring": "O-ring chain",
    # Tiện ích: mô tả
    "giúp xe khác dễ nhận ra bạn hơn.": "makes you easier for other road users to see.",
    "so với phiên bản trước, theo công bố của Honda.": "than the previous model, according to Honda.",
    "chiếu sáng rõ hơn khi đi đêm.": "for a clearer view at night.",
    "có trên cả ba phiên bản.": "on all three editions.",
    "gồm khóa điện, khóa từ, khóa cổ và khóa yên.": "ignition, magnetic shutter, steering lock and seat lock in one.",
    "gồm khóa điện, khóa cổ và khóa từ.": "ignition, steering lock and magnetic shutter in one.",
    "hiển thị rõ các thông số khi chạy.": "shows riding information clearly.",
    "có nắp chống nước, đặt trong cốp.": "with a waterproof cap, inside the under-seat storage.",
    "hiển thị quãng đường, mức xăng tiêu thụ và báo thay nhớt.": "shows trip distance, fuel consumption and oil-change reminders.",
    "để vừa 2 mũ bảo hiểm nửa đầu, có đèn soi và vách ngăn.": "fits 2 open-face helmets, with a light and a divider.",
    "sáng rõ khi đi đêm, tiết kiệm điện.": "bright at night and energy efficient.",
    "để vừa 1 mũ bảo hiểm cả đầu.": "fits 1 full-face helmet.",
    "để vừa 1 mũ bảo hiểm nửa đầu.": "fits 1 open-face helmet.",
    "để vừa 1 mũ bảo hiểm nửa đầu và đồ cá nhân.": "fits 1 open-face helmet and personal items.",
    "để vừa 2 mũ bảo hiểm cả đầu, có tấm chia ngăn.": "fits 2 full-face helmets, with a divider.",
    "để vừa chai nước 500 ml. Bản Đặc Biệt và Cao Cấp có cổng sạc USB-C.": "fits a 500 ml bottle. Special and Premium have a USB-C charging port.",
    "dễ xem khi chạy xe.": "easy to read while riding.",
    "có thêm cảnh báo quên tắt khóa điện.": "with an ignition-left-on warning.",
    "dưới yên xe.": "under the seat.", "kèm cổng sạc USB-C.": "with a USB-C charging port.",
    ", hộc trước có cổng sạc USB-C.": ", and a USB-C charging port in the front pocket.",
    "định vị xe, báo động chống trộm và cảnh báo quên tắt khóa điện.": "find your bike, anti-theft alarm and ignition-left-on warning.",
    "giúp hạn chế trượt bánh khi phanh gấp.": "helps prevent wheel lock under hard braking.",
    "tìm xe, báo động chống trộm và bật tắt điện từ xa.": "find your bike, anti-theft alarm and remote ignition.",
    "từ đèn pha, xi nhan đến đèn hậu.": "headlight, indicators and tail light.",
    "tìm xe, mở khóa từ xa và báo động chống trộm.": "find your bike, remote unlock and anti-theft alarm.",
    "đặt trong hộc trước.": "in the front pocket.",
    ", để vừa mũ bảo hiểm và đồ cá nhân.": ", fits a helmet and personal items.",
    "khi dừng quá 3 giây, vặn ga là nổ máy lại.": "cuts the engine after a 3-second stop and restarts when you twist the throttle.",
    "xác định vị trí xe và mở khóa từ xa.": "find your bike and unlock it remotely.",
    "để sạc điện thoại khi chạy xe.": "to charge your phone on the go.",
    "dễ dắt, dễ xoay trở trong hẻm.": "easy to push and manoeuvre in narrow lanes.",
    "khoảng 1,72 lít cho 100 km theo công bố của Honda.": "about 1.72 L/100 km, according to Honda.",
    "dễ đọc cả ban ngày lẫn ban đêm.": "easy to read day and night.",
    "sang số nhẹ, tránh khóa bánh khi về số gấp.": "lighter gear changes and no rear-wheel lock on hard downshifts.",
    "tìm xe và mở khóa từ xa, có trên cả ba phiên bản.": "find your bike and unlock it remotely, on all three editions.",
    # Trang danh sách xe
    "Xe tay ga": "Scooters", "Xe số": "Manual motorbikes", "Xe côn tay": "Clutch motorcycles",
    "Tay ga": "Scooter", "Côn tay": "Clutch motorcycle", "Xe mới": "New", "Xe mới nhất": "Newest",
    "Mua xe tại đâu?": "Where to buy", "Xem chi nhánh": "See this store", "Xem khuyến mãi tháng này": "See this month's promotions",
    "Điện thoại:": "Phone:", "HEAD Việt Thái Quân 1": "HEAD Viet Thai Quan 1", "HEAD Việt Thái Quân 2": "HEAD Viet Thai Quan 2",
    "Bảng giá xe máy Honda tại HEAD Việt Thái Quân": "Honda motorcycle prices at HEAD Viet Thai Quan",
    "Bảng giá xe máy Honda 2026 | HEAD Việt Thái Quân": "Honda Motorcycle Prices 2026 | HEAD Viet Thai Quan",
    "Tìm xe máy điện Honda ICON e:? Xem mục": "Looking for the Honda ICON e: electric scooter? See",
    "Giá hiển thị là giá tham khảo, chưa gồm chi phí đăng ký, biển số, bảo hiểm. Liên hệ cửa hàng để nhận":
        "Prices shown are for reference and exclude registration, number plate and insurance. Contact us for",
    "báo giá lăn bánh chính xác": "an exact on-the-road quote",
    "và ưu đãi trả góp mới nhất.": "and the latest instalment offers.",
    "Đầy đủ các dòng xe Honda chính hãng. Giá niêm yết và giá lăn bánh thay đổi theo tháng — gọi hoặc ghé cửa hàng để nhận báo giá và ưu đãi mới nhất.":
        "The full range of genuine Honda models. List and on-the-road prices change monthly — call or visit us for the latest quote and offers.",
}

CAU = {
    "Bảng giá xe máy Honda tại HEAD Việt Thái Quân: Vision, LEAD, SH Mode, SH, Air Blade, Vario, Wave, Future, Winner R. Xe điện ICON e: xem tại mục Xe điện. Hỗ trợ trả góp, có xe giao ngay.":
        "Honda motorcycle prices at HEAD Viet Thai Quan: Vision, LEAD, SH Mode, SH, Air Blade, Vario, Wave, Future, Winner R. Instalments available, bikes in stock in Ho Chi Minh City.",
    # Câu dưới tiêu đề
    "Chọn màu để xem xe theo từng phiên bản nha bà con.": "Choose a colour to see each edition.",
    "Mẫu SH mới nhất, đạt chuẩn khí thải Euro 4.": "The newest SH, meeting the Euro 4 emissions standard.",
    "Xe tay ga thể thao, máy 160cc hoặc 125cc.": "A sporty scooter with a 160cc or 125cc engine.",
    "Xe số 125cc lịch lãm, chỉ tốn 1,47 lít xăng cho 100 km.": "An elegant 125cc manual motorbike that uses just 1.47 L/100 km.",
    "Xe tay ga 125cc cốp rộng trên 37 lít.": "A 125cc scooter with over 37 litres of under-seat storage.",
    "Đạt chuẩn khí thải Euro 4, màn hình màu TFT 4,2 inch.": "Euro 4 emissions standard and a 4.2-inch colour TFT display.",
    "Dáng cổ điển, đạt chuẩn khí thải Euro 4.": "Classic styling, meeting the Euro 4 emissions standard.",
    "Dáng thể thao đường phố, đạt chuẩn khí thải Euro 4.": "Sporty street styling, meeting the Euro 4 emissions standard.",
    "Đạt chuẩn khí thải Euro 4.": "Meets the Euro 4 emissions standard.",
    "Xe tay ga 110cc nhỏ gọn, tiết kiệm xăng.": "A compact, fuel-efficient 110cc scooter.",
    "Xe số 110cc bền bỉ, giá mềm nhất trong các dòng xe số.": "A durable 110cc manual motorbike, the most affordable in the range.",
    "Xe số 110cc phun xăng điện tử, dáng thể thao.": "A sporty 110cc manual motorbike with fuel injection.",
    "Xe côn tay 150cc, 6 cấp số, dáng siêu mô tô.": "A 150cc, 6-speed clutch motorcycle with supersport styling.",
    # Câu dưới mục so sánh màu
    "Gọi trước để cửa hàng báo màu đang có và thời gian nhận xe.": "Call ahead and we will tell you which colours are in stock and when you can collect.",
    "Air Blade 125 có thêm hai bản giới hạn Marvel Spider-Man và Marvel Venom.": "The Air Blade 125 also comes in two limited editions, Marvel Spider-Man and Marvel Venom.",
    "Bản Đặc Biệt có ba màu, hai bản còn lại mỗi bản một màu.": "The Special edition comes in three colours; the other two in one colour each.",
    "Mỗi dòng máy có bốn phiên bản.": "Each engine size comes in four editions.",
    "Bản Thể Thao có hai màu, bản Đặc Biệt và Cao Cấp mỗi bản một màu.": "The Sport edition comes in two colours; Special and Premium in one colour each.",
    "Bản Đặc Biệt có màu Đen, bản Tiêu Chuẩn có hai màu mới.": "The Special edition comes in Black; the Standard edition in two new colours.",
    "Bản Street có hai màu, bản Đặc Biệt có ba màu.": "The Street edition comes in two colours; the Special edition in three.",
    "Bản Thể Thao có ba màu, các bản còn lại mỗi bản một màu.": "The Sport edition comes in three colours; the others in one colour each.",
    "Bản Đặc Biệt có màu Đen Nhám, bản Tiêu Chuẩn có ba màu.": "The Special edition comes in Matte Black; the Standard edition in three colours.",
    "Bản Thể Thao có ba màu, bản Đặc Biệt một màu, bản Tiêu Chuẩn hai màu.": "Sport comes in three colours, Special in one and Standard in two.",
    "Bản Thể Thao một màu, bản Đặc Biệt bốn màu, bản Tiêu Chuẩn hai màu.": "Sport comes in one colour, Special in four and Standard in two.",
    # Câu trên bảng thông số
    "Air Blade 160 mạnh hơn và có phanh ABS trên cả ba phiên bản. Air Blade 125 giá mềm hơn, có phanh ABS ở bản Thể Thao.":
        "The Air Blade 160 is more powerful and has ABS on all three editions. The Air Blade 125 costs less and has ABS on the Sport edition.",
    "Ba phiên bản cùng động cơ, cùng kích thước. Bản Đặc Biệt và Cao Cấp dùng vành đúc, bản Tiêu Chuẩn dùng vành nan hoa.":
        "All three editions share the same engine and dimensions. Special and Premium have cast wheels; Standard has spoked wheels.",
    "Bản Đặc Biệt có phanh ABS bánh trước, giúp hạn chế trượt bánh khi phanh gấp. Động cơ và kích thước chính của ba bản giống nhau.":
        "The Special edition has front-wheel ABS, which helps prevent wheel lock under hard braking. All three share the same engine and main dimensions.",
    "Bản Thể Thao, Đặc Biệt và Cao Cấp có phanh ABS bánh trước, bản Tiêu Chuẩn dùng phanh CBS. Động cơ của bốn bản giống nhau.":
        "Sport, Special and Premium have front-wheel ABS; Standard has CBS brakes. All four share the same engine.",
    "Hai dòng cùng kích thước, cùng độ cao yên. SH 160i mạnh hơn và có kết nối Bluetooth với điện thoại, SH 125i giá mềm hơn. Ba bản Thể Thao, Đặc Biệt và Cao Cấp có phanh ABS 2 kênh, bản Tiêu Chuẩn dùng phanh CBS.":
        "Both have the same dimensions and seat height. The SH 160i is more powerful and connects to your phone by Bluetooth; the SH 125i costs less. Sport, Special and Premium have dual-channel ABS; Standard has CBS brakes.",
    "SH 350i 2027 đáp ứng tiêu chuẩn khí thải Euro 4 trên cả ba phiên bản Thể Thao, Đặc Biệt và Cao Cấp.":
        "The SH 350i 2027 meets the Euro 4 emissions standard on all three editions: Sport, Special and Premium.",
    "Hai phiên bản cùng động cơ, cùng kích thước, khác nhau ở màu và giá.": "Both editions share the same engine and dimensions; only the colours and prices differ.",
    "Bản Street có ghi đông trần, vành màu cam hoặc trắng, dáng cá tính hơn. Bản Đặc Biệt dùng sơn nhám, trông gọn và trầm hơn. Động cơ của hai bản giống nhau.":
        "The Street edition has a naked handlebar and orange or white wheels for a bolder look. The Special edition has matte paint and a cleaner, more understated look. Both share the same engine.",
    "Bản Thể Thao dùng bánh trước 16 inch nên yên và gầm cao hơn. Ba bản còn lại yên thấp 761 mm, dễ chống chân hơn. Động cơ của bốn bản giống nhau.":
        "The Sport edition has a 16-inch front wheel, so its seat and ground clearance are higher. The other three have a low 761 mm seat that makes it easier to reach the ground. All four share the same engine.",
    "Ba phiên bản cùng động cơ, khác nhau ở phanh trước và vành xe.": "All three editions share the same engine; the front brake and wheels differ.",
    "Bản Thể Thao và Đặc Biệt có phanh ABS bánh trước, cổng sạc USB và xích O-Ring bền hơn. Động cơ của ba bản giống nhau.":
        "Sport and Special have front-wheel ABS, a USB charging port and a more durable O-ring chain. All three share the same engine.",
    # Thẻ meta, JSON-LD riêng
    "Honda SH 350i 2027 mới nhất, chuẩn khí thải Euro 4. Xem 4 màu của bản Thể Thao, Đặc Biệt, Cao Cấp, giá từ 153,89 triệu tại HEAD Việt Thái Quân TP.HCM.":
        "The newest Honda SH 350i 2027, Euro 4 emissions standard. See all 4 colours of the Sport, Special and Premium editions, from VND 153.89 million at HEAD Viet Thai Quan, Ho Chi Minh City.",
    "Mẫu SH mới nhất. Chọn màu theo phiên bản, giá từ 153,89 triệu. Nhận báo giá lăn bánh tại 2 chi nhánh TP.HCM.":
        "The newest SH. Choose a colour by edition, from VND 153.89 million. Get an on-the-road quote at our two stores in Ho Chi Minh City.",
    "Xe tay ga Honda SH 350i 2027 đạt chuẩn khí thải Euro 4, có 3 phiên bản Thể Thao, Đặc Biệt, Cao Cấp với 4 màu, bán chính hãng tại HEAD Việt Thái Quân.":
        "Honda SH 350i 2027 scooter, Euro 4 emissions standard, in 3 editions (Sport, Special, Premium) and 4 colours, sold by HEAD Viet Thai Quan, an authorised Honda dealer.",
    "Honda SH 350i 2027 bản Cao Cấp màu Xanh Đen trước tòa nhà ốp đồng": "Honda SH 350i 2027 Premium edition in Teal/Black in front of a copper-clad building",
    "Honda SH 2027 gồm SH 160i và SH 125i, chuẩn khí thải Euro 4. Xem màu và giá từng phiên bản, từ 76,7 triệu, tại HEAD Việt Thái Quân TP.HCM. Có trả góp.":
        "Honda SH 2027 in SH 160i and SH 125i versions, Euro 4 emissions standard. See colours and prices for each edition, from VND 76.7 million, at HEAD Viet Thai Quan, Ho Chi Minh City. Instalments available.",
    "Xe tay ga Honda SH 2027 gồm SH 160i và SH 125i, động cơ eSP+ 4 van đạt chuẩn khí thải Euro 4, 4 phiên bản mỗi dòng, bán chính hãng tại HEAD Việt Thái Quân.":
        "Honda SH 2027 scooter in SH 160i and SH 125i versions, eSP+ 4-valve engine meeting the Euro 4 emissions standard, 4 editions each, sold by HEAD Viet Thai Quan, an authorised Honda dealer.",
    "Xe tay ga Honda Vision 2026 động cơ eSP 110cc, 4 phiên bản Thể Thao, Đặc Biệt, Cao Cấp, Tiêu Chuẩn với 6 màu, bán chính hãng tại HEAD Việt Thái Quân.":
        "Honda Vision 2026 scooter with an eSP 110cc engine, in 4 editions (Sport, Special, Premium, Standard) and 6 colours, sold by HEAD Viet Thai Quan, an authorised Honda dealer.",
    "Honda Vision 2026 động cơ eSP 110cc,": "Honda Vision 2026 with an eSP 110cc engine,",
    "Honda Air Blade 2026, máy 160cc và 125cc.": "Honda Air Blade 2026 with 160cc and 125cc engines.",
    "Xe tay ga Honda Air Blade 2026, máy 160cc và 125cc, bán chính hãng tại HEAD Việt Thái Quân.":
        "Honda Air Blade 2026 scooter with 160cc and 125cc engines, sold by HEAD Viet Thai Quan, an authorised Honda dealer.",
    "Bảng thông số các phiên bản Honda Vision 2026": "Honda Vision 2026 specifications by edition",
    "Bảng thông số Honda SH 160i và SH 125i 2027": "Honda SH 160i and SH 125i 2027 specifications",
    "Honda SH 2027 màu đen nhám tại HEAD Việt Thái Quân": "Honda SH 2027 in matte black at HEAD Viet Thai Quan",
    "Honda SH 350i 2027 màu Xám Đen tại HEAD Việt Thái Quân": "Honda SH 350i 2027 in Grey/Black at HEAD Viet Thai Quan",
    "Honda Super Cub 125 2026 màu xám đen tại HEAD Việt Thái Quân": "Honda Super Cub 125 2026 in grey/black at HEAD Viet Thai Quan",
    'Phiên bản Tiêu Chuẩn - <span>phanh CBS</span>': 'Standard edition - <span>CBS brakes</span>',
    'Phiên bản Cao Cấp - <span>phanh CBS</span>': 'Premium edition - <span>CBS brakes</span>',
    'Phiên bản Đặc Biệt - <span>phanh CBS</span>': 'Special edition - <span>CBS brakes</span>',
    "Phiên bản Tiêu Chuẩn - phanh CBS": "Standard edition - CBS brakes",
    "Tiêu Chuẩn - phanh CBS": "Standard - CBS brakes",
    "– hỗ trợ trả góp lãi suất ưu đãi</span>": "– low-interest instalments available</span>",
    "<span>Có xe Vario 125 giao ngay": "<span>Vario 125 in stock",
    "<span>Giá xe cập nhật tại cửa hàng – gọi để nhận báo giá lăn bánh</span>": "<span>Prices updated in store – call for an on-the-road quote</span>",
    "– Giá, màu sắc &amp; trả góp | Việt Thái Quân</title>": "– Price, Colours &amp; Instalments | Viet Thai Quan</title>",
    '"name": "Xe máy"': '"name": "Motorcycles"',
    '"category": "Xe tay ga"': '"category": "Scooter"', '"category": "Xe số"': '"category": "Manual motorbike"',
    '"category": "Xe côn tay"': '"category": "Clutch motorcycle"',
    "Tiêu chuẩn khí thải Euro 4": "Euro 4 emissions standard",
    "Phiên bản &amp; màu</label>": "Edition &amp; colour</label>",
    "<option>Trả thẳng</option>": "<option>Pay in full</option>",
    '<strong><span class="vi-only">Xe điện</span><span class="en-only notranslate" translate="no">EV-Bike</span></strong>': "<strong>Electric scooters</strong>",
    '<span class="cat">Manual motorbikes</span>': '<span class="cat">Manual motorbike</span>',
    '<a href="/xe-may/" class="active">Xe máy</a>': '<a href="/xe-may/" class="active">Motorcycles</a>',
    '"name": "Trang chủ", "item": "https://headvietthaiquan.vn/"': '"name": "Home", "item": "https://headvietthaiquan.vn/en/"',
    "Bốn phiên bản với tám lựa chọn màu.": "Four editions and eight colour choices.",
    "Ba phiên bản với sáu lựa chọn màu.": "Three editions and six colour choices.",
    "<title>Honda SH 2027 (SH 160i, 125i) – Giá &amp; màu | Việt Thái Quân</title>": "<title>Honda SH 2027 (SH 160i, 125i) – Price &amp; Colours | Viet Thai Quan</title>",
    "– SH 160i và SH 125i, chuẩn Euro 4": "– SH 160i and SH 125i, Euro 4",
    ", chuẩn Euro 4\"": ", Euro 4\"",
    "– máy 160cc và 125cc\"": "– 160cc and 125cc engines\"",
    "<span>Honda SH 350i 2027 mới nhất –": "<span>The newest Honda SH 350i 2027 –",
}

LOAI = {"tay ga": "scooter", "số": "manual motorbike", "côn tay": "clutch motorcycle"}


def so(s):
    """Đổi dấu số kiểu Việt (1.234,5) sang kiểu Anh (1,234.5)."""
    return s.translate(str.maketrans(".,", ",."))


def trieu(m):
    return "VND %s million" % so(m[1])


def dich(out, vi_file):
    ten = vi_file.split("/")[1]
    xanh = XANH.get(ten, "Blue")

    def mau(s):
        s = s.strip()
        if s in MAU_RIENG: return MAU_RIENG[s]
        return "/".join(xanh if w == "Xanh" else MAU_TU[w] for w in s.split())

    # 1. Nguyên đoạn chữ giữa hai thẻ
    def nut(m):
        t = m[2].strip()
        return m[1] + m[2].replace(t, NUT[t]) + m[3] if t in NUT else m[0]
    out = re.sub(r"(>)([^<>]+)(<)", nut, out)
    # 2. Câu, cụm: dài trước
    for vi in sorted(CAU, key=len, reverse=True):
        out = out.replace(vi, CAU[vi])
    # 4. Phiên bản và màu
    pb = "|".join(PHIEN_BAN) + r"|Street|Marvel Spider-Man|Marvel Venom"
    _t = r"(?:Đen|Đỏ|Trắng|Xám|Bạc|Nâu|Xanh|Vành|Cam|Nhám|Ánh Kim|Aura Black|Ngọc Trai)"
    tu = _t + r"(?: " + _t + r")*"
    en = lambda p: PHIEN_BAN.get(p, p)
    out = re.sub(r" phiên bản (%s) màu (%s)" % (pb, tu), lambda m: ", %s edition in %s" % (en(m[1]), mau(m[2])), out)
    out = re.sub(r"(%s) \(phanh (ABS|CBS)\) – (%s)" % (pb, tu), lambda m: "%s (%s) – %s" % (en(m[1]), m[2], mau(m[3])), out)
    out = re.sub(r"(%s) – (%s)" % (pb, tu), lambda m: "%s – %s" % (en(m[1]), mau(m[2])), out)
    out = re.sub(r"Phiên bản (%s)" % pb, lambda m: en(m[1]) + " edition", out)
    out = re.sub(r"(>|\"|')(%s)(?=<|\"|')" % "|".join(PHIEN_BAN), lambda m: m[1] + en(m[2]), out)
    out = re.sub(r"(>)(%s)(?=<)" % tu, lambda m: m[1] + mau(m[2]), out)
    # 3. Câu theo mẫu
    out = re.sub(r"Để lại thông tin, nhân viên cửa hàng sẽ gọi lại trong giờ làm việc để báo giá lăn bánh, mức trả trước và ưu đãi đang áp dụng cho (.+?)\.<",
                 r"Leave your details and our staff will call you back during opening hours with the on-the-road price, down payment and current offers for the Honda \1.<", out)
    out = re.sub(r"Chọn màu theo phiên bản, giá (đề xuất )?từ ([\d,]+) triệu\. Nhận báo giá lăn bánh tại 2 chi nhánh TP\.HCM\.",
                 lambda m: "Choose a colour by edition, %sfrom VND %s million. Get an on-the-road quote at our two stores in Ho Chi Minh City."
                 % ("suggested price " if m[1] else "", so(m[2])), out)
    out = re.sub(r"Xem màu và giá từng phiên bản, từ ([\d,]+) triệu, tại HEAD Việt Thái Quân TP\.HCM\. Có hỗ trợ trả góp\.",
                 lambda m: "See colours and prices for each edition, from VND %s million, at HEAD Viet Thai Quan, Ho Chi Minh City. Instalments available." % so(m[1]), out)
    out = re.sub(r"Xe (tay ga|số|côn tay) (Honda [^,\"]+), (.+?), bán chính hãng tại HEAD Việt Thái Quân\.",
                 lambda m: "%s %s, %s, sold by HEAD Viet Thai Quan, an authorised Honda dealer." % (m[2], LOAI[m[1]], m[3]), out)
    out = re.sub(r"Bảng thông số (Honda [^\"<]+)", r"\1 specifications", out)
    out = re.sub(r"Xem bài viết giới thiệu ([^<]+)", r"Read our article about the \1", out)
    out = re.sub(r"(Honda [^\"<]+?) tại HEAD Việt Thái Quân", r"\1 at HEAD Viet Thai Quan", out)
    out = out.replace("chuẩn khí thải Euro 4", "Euro 4 emissions standard")
    out = re.sub(r"(\d+) phiên bản", r"\1 editions", out)
    out = re.sub(r"(\d+) màu", r"\1 colours", out)
    for vp, slug in ((("/" + f[:-len("index.html")]), sl) for f, sl in TRANG.items()):
        for dau in ('"item": "', '"url": "', 'property="og:url" content="'):
            out = out.replace(dau + "https://headvietthaiquan.vn" + vp + '"', dau + "https://headvietthaiquan.vn/en/" + slug + '/"')
    out = re.sub(r"Từ ([\d,]+) triệu", lambda m: "From " + trieu(m), out)
    # 5. Giá và số đo
    out = re.sub(r"(\d{1,3}(?:\.\d{3})+) đ(?![\w])", lambda m: "VND " + so(m[1]), out)
    out = re.sub(r"([\d.,]+) (kW|Nm) tại ([\d.]+) vòng/phút", lambda m: "%s %s at %s rpm" % (so(m[1]), m[2], so(m[3])), out)
    out = re.sub(r"([\d,]+) lít/100 km", lambda m: so(m[1]) + " L/100 km", out)
    out = re.sub(r"([\d,]+) lít", lambda m: so(m[1]) + " litres", out)
    out = re.sub(r"(?<![\d.,])(\d\.\d{3}|\d+,\d+)(?= x | (?:mm|kg|cm³|inch)\b)", lambda m: so(m[1]), out)
    return out
