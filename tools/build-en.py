#!/usr/bin/env python3
"""
Sinh các trang tiếng Anh /en/ từ trang tiếng Việt tương ứng bằng bảng dịch.

Cách dùng:  python3 tools/build-en.py
Chạy lại mỗi khi sửa nội dung trang chủ hoặc trang chi nhánh. Script sẽ báo lỗi nếu
còn sót chữ tiếng Việt chưa dịch, hoặc nếu một chuỗi trong bảng dịch không còn tồn tại
(tức trang tiếng Việt đã đổi nội dung -> cần cập nhật bảng dịch bên dưới).

Các trang chưa có bản tiếng Anh riêng (xe máy, dịch vụ, khuyến mãi, tin tức) được link
qua Google Translate (headvietthaiquan-vn.translate.goog).
"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dich_xe_xang

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "https://headvietthaiquan.vn"
GT = "https://headvietthaiquan-vn.translate.goog{path}?_x_tr_sl=vi&amp;_x_tr_tl=en&amp;_x_tr_hl=en&amp;_x_tr_pto=wapp"
FOOTER_VI = (ROOT / "tools" / "footer.html").read_text(encoding="utf-8").rstrip("\n")
FOOTER_EN = (ROOT / "tools" / "footer-en.html").read_text(encoding="utf-8").rstrip("\n")

# Trang tiếng Việt -> trang tiếng Anh
PAGES = {
    "index.html": "en/index.html",
    "head-viet-thai-quan-1/index.html": "en/head-viet-thai-quan-1/index.html",
    "head-viet-thai-quan-2/index.html": "en/head-viet-thai-quan-2/index.html",
    "xe-dien/index.html": "en/honda-electric-scooters/index.html",
    "xe-dien/cuv-e/index.html": "en/honda-cuv-e/index.html",
    "xe-dien/uc3/index.html": "en/honda-uc3/index.html",
}
EN_PATH = {"index.html": "/en/", "head-viet-thai-quan-1/index.html": "/en/head-viet-thai-quan-1/",
           "head-viet-thai-quan-2/index.html": "/en/head-viet-thai-quan-2/",
           "xe-dien/index.html": "/en/honda-electric-scooters/",
           "xe-dien/cuv-e/index.html": "/en/honda-cuv-e/",
           "xe-dien/uc3/index.html": "/en/honda-uc3/"}
VI_PATH = {"index.html": "/", "head-viet-thai-quan-1/index.html": "/head-viet-thai-quan-1/",
           "head-viet-thai-quan-2/index.html": "/head-viet-thai-quan-2/",
           "xe-dien/index.html": "/xe-dien/", "xe-dien/cuv-e/index.html": "/xe-dien/cuv-e/",
           "xe-dien/uc3/index.html": "/xe-dien/uc3/"}

# Trang xe xăng: bảng dịch nằm ở tools/dich_xe_xang.py
for _vi, _slug in dich_xe_xang.TRANG.items():
    PAGES[_vi] = "en/%s/index.html" % _slug
    EN_PATH[_vi] = "/en/%s/" % _slug
    VI_PATH[_vi] = "/" + _vi[:-len("index.html")]

GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm7.9 9h-3.1a15.6 '
         '15.6 0 0 0-1.4-6A8 8 0 0 1 19.9 11ZM12 4c1.1 1.4 2.2 4 2.5 7h-5C9.8 8 10.9 5.4 12 4ZM4.1 13h3.1c.1 2.2.6 4.3 1.4 '
         '6A8 8 0 0 1 4.1 13Zm3.1-2H4.1a8 8 0 0 1 4.5-6c-.8 1.7-1.3 3.8-1.4 6ZM12 20c-1.1-1.4-2.2-4-2.5-7h5c-.3 3-1.4 '
         '5.6-2.5 7Zm3.4-1a15.6 15.6 0 0 0 1.4-6h3.1a8 8 0 0 1-4.5 6Z"/></svg>')

# ---- Bảng dịch dùng chung cho mọi trang (thứ tự có ý nghĩa: chuỗi dài đứng trước) ----
COMMON = [
    ('<html lang="vi">', '<html lang="en">'),
    # Header / logo
    ('<a class="logo" href="/"><img src="/logo-vtq-mark.png" alt="Logo Việt Thái Quân" width="253" height="96"><span class="logo-tx"><strong>HEAD Việt Thái Quân</strong><small>Cửa hàng Honda ủy nhiệm</small></span></a>',
     '<a class="logo" href="/en/"><img src="/logo-vtq-mark.png" alt="Viet Thai Quan logo" width="253" height="96"><span class="logo-tx"><strong>HEAD Viet Thai Quan</strong><small>Honda authorised dealer</small></span></a>'),
    ('<a href="/" class="active">Trang chủ</a>', '<a href="/en/" class="active">Home</a>'),
    ('<a href="/">Trang chủ</a>', '<a href="/en/">Home</a>'),
    ('<a href="/xe-may/">Xe máy</a>', '<a href="%s">Motorcycles</a>' % GT.format(path="/xe-may/")),
    ('<a href="/xe-dien/">Xe điện</a>', '<a href="/en/honda-electric-scooters/">Electric</a>'),
    ('<a href="/xe-da-qua-su-dung/">Xe cũ</a>', '<a href="%s">Used</a>' % GT.format(path="/xe-da-qua-su-dung/")),
    ('<a href="/dich-vu/">Dịch vụ</a>', '<a href="%s">Services</a>' % GT.format(path="/dich-vu/")),
    ('<a href="/khuyen-mai/">Khuyến mãi</a>', '<a href="%s">Promotions</a>' % GT.format(path="/khuyen-mai/")),
    ('<a href="/head-viet-thai-quan-1/" class="active">CN Bình Dương cũ</a>', '<a href="/en/head-viet-thai-quan-1/" class="active">Binh Duong Branch</a>'),
    ('<a href="/head-viet-thai-quan-1/">CN Bình Dương cũ</a>', '<a href="/en/head-viet-thai-quan-1/">Binh Duong Branch</a>'),
    ('<a href="/head-viet-thai-quan-2/" class="active">CN Quận 2 cũ</a>', '<a href="/en/head-viet-thai-quan-2/" class="active">District 2 Branch</a>'),
    ('<a href="/head-viet-thai-quan-2/">CN Quận 2 cũ</a>', '<a href="/en/head-viet-thai-quan-2/">District 2 Branch</a>'),
    ('<a href="/tin-tuc/">Tin tức</a>', '<a href="%s">News</a>' % GT.format(path="/tin-tuc/")),
    # Footer
    ('<h4>Liên kết</h4>', '<h4>Links</h4>'),
    ('<a href="/xe-may/">Bảng giá xe</a>', '<a href="%s">Models &amp; prices</a>' % GT.format(path="/xe-may/")),
    ('<a href="/dich-vu/">Dịch vụ</a>', '<a href="%s">Services</a>' % GT.format(path="/dich-vu/")),
    ('<a href="/khuyen-mai/">Khuyến mãi</a>', '<a href="%s">Promotions</a>' % GT.format(path="/khuyen-mai/")),
    ('<a href="/tin-tuc/">Tin tức</a>', '<a href="%s">News</a>' % GT.format(path="/tin-tuc/")),
    ('© 2026 <strong>Công ty TNHH Việt Thái Quân</strong> · Mã số doanh nghiệp (MST): <strong>0305778228</strong> do Phòng Đăng ký kinh doanh – Sở Tài chính TP.HCM cấp, đăng ký lần đầu ngày 06/06/2008.<br>Trụ sở chính: 111 Nguyễn Duy Trinh, phường Bình Trưng, TP.HCM · Đại lý Honda ủy nhiệm (HEAD).',
     '© 2026 <strong>Viet Thai Quan Co., Ltd</strong> · Business registration no. <strong>0305778228</strong> issued by the Business Registration Office – Ho Chi Minh City Department of Finance, first registered 06/06/2008.<br>Head office: 111 Nguyen Duy Trinh, Binh Trung Ward, Ho Chi Minh City · Authorised Honda dealer (HEAD).'),
    ('<a class="btn btn-red" href="/xe-may/">Xem bảng giá xe</a>', '<a class="btn btn-red" href="%s">See models &amp; prices</a>' % GT.format(path="/xe-may/")),
    # Callbar
    ('☎ Gọi ngay', '☎ Call now'),
    ('☎ Gọi chi nhánh 2', '☎ Call branch 2'),
    ('>Chat Zalo</a>', '>Chat on Zalo</a>'),
    # Google review card
    ('<span class="rv-stars" aria-label="5 sao">★★★★★</span><span>Google Review 5 sao</span>', '<span class="rv-stars" aria-label="5 stars">★★★★★</span><span>5-star Google review</span>'),
    # Địa chỉ
    ('<li><strong>Địa chỉ</strong> 53 QL1K, phường Đông Hòa, TP.HCM (khu vực Làng Đại Học, Dĩ An, Bình Dương cũ)</li>',
     '<li><strong>Address</strong> 53 National Route 1K (QL1K), Dong Hoa Ward, Ho Chi Minh City (University Village area, Di An, formerly Binh Duong)</li>'),
    ('<li><strong>Địa chỉ</strong> 111 Nguyễn Duy Trinh, phường Bình Trưng, TP.HCM (Quận 2 cũ, TP. Thủ Đức)</li>',
     '<li><strong>Address</strong> 111 Nguyen Duy Trinh, Binh Trung Ward, Ho Chi Minh City (formerly District 2, Thu Duc City)</li>'),
    ('53 QL1K, phường Đông Hòa, TP.HCM', '53 National Route 1K (QL1K), Dong Hoa Ward, Ho Chi Minh City'),
    ('111 Nguyễn Duy Trinh, phường Bình Trưng, TP.HCM', '111 Nguyen Duy Trinh, Binh Trung Ward, Ho Chi Minh City'),
    ('<h4>Chi nhánh Bình Dương cũ – phường Đông Hòa</h4>', '<h4>Binh Duong Branch – Dong Hoa Ward</h4>'),
    ('<h4>Chi nhánh Quận 2 cũ – phường Bình Trưng</h4>', '<h4>District 2 Branch – Binh Trung Ward</h4>'),
    ('<h4>Chi nhánh khác</h4>', '<h4>Other branch</h4>'),
    ('<a href="/head-viet-thai-quan-2/">HEAD Việt Thái Quân 2 – 111 Nguyễn Duy Trinh, phường Bình Trưng</a>', '<a href="/en/head-viet-thai-quan-2/">HEAD Viet Thai Quan 2 – 111 Nguyen Duy Trinh, Binh Trung Ward</a>'),
    ('<a href="/head-viet-thai-quan-1/">HEAD Việt Thái Quân 1 – 53 QL1K, phường Đông Hòa</a>', '<a href="/en/head-viet-thai-quan-1/">HEAD Viet Thai Quan 1 – 53 QL1K, Dong Hoa Ward</a>'),
    # Trang chi nhánh: khối thông tin & dịch vụ
    ('<h2 class="sec">Thông tin cửa hàng</h2>', '<h2 class="sec">Store information</h2>'),
    ('<li><strong>Điện thoại</strong>', '<li><strong>Phone</strong>'),
    ('<li><strong>Zalo</strong> <a href="https://zalo.me/1375768392800157726">HEAD Honda Việt Thái Quân QL 1K Đông Hòa</a></li>',
     '<li><strong>Zalo</strong> <a href="https://zalo.me/1375768392800157726">HEAD Honda Viet Thai Quan QL1K Dong Hoa</a></li>'),
    ('<li><strong>Zalo</strong> <a href="https://zalo.me/596730140125275087">HEAD Việt Thái Quân 111 Nguyễn Duy Trinh</a></li>',
     '<li><strong>Zalo</strong> <a href="https://zalo.me/596730140125275087">HEAD Viet Thai Quan 111 Nguyen Duy Trinh</a></li>'),
    ('<li><strong>Đánh giá</strong> <span class="stars">4.9★</span> (1.648 đánh giá Google)</li>', '<li><strong>Rating</strong> <span class="stars">4.9★</span> (1,648 Google reviews)</li>'),
    ('<li><strong>Đánh giá</strong> <span class="stars">4.7★</span> (1.955 đánh giá Google)</li>', '<li><strong>Rating</strong> <span class="stars">4.7★</span> (1,955 Google reviews)</li>'),
    ('<tr><th>Thứ 2 – Chủ nhật</th>', '<tr><th>Monday – Sunday</th>'),
    ('<iframe title="Bản đồ HEAD Việt Thái Quân 1" loading="lazy"', '<iframe title="Map of HEAD Viet Thai Quan 1" loading="lazy"'),
    ('<iframe title="Bản đồ HEAD Việt Thái Quân 2" loading="lazy"', '<iframe title="Map of HEAD Viet Thai Quan 2" loading="lazy"'),
    ('&output=embed"></iframe>', '&output=embed&hl=en"></iframe>'),
    ('<a class="btn btn-outline" href="https://zalo.me/1375768392800157726">💬 Chat Zalo</a>', '<a class="btn btn-outline" href="https://zalo.me/1375768392800157726">💬 Chat on Zalo</a>'),
    ('<a class="btn btn-outline" href="https://zalo.me/596730140125275087">💬 Chat Zalo</a>', '<a class="btn btn-outline" href="https://zalo.me/596730140125275087">💬 Chat on Zalo</a>'),
    ('>Chỉ đường Google Maps</a>', '>Directions on Google Maps</a>'),
    ('aria-label="Mạng xã hội chi nhánh 1"', 'aria-label="Binh Duong Branch social media"'),
    ('aria-label="Mạng xã hội chi nhánh 2"', 'aria-label="District 2 Branch social media"'),
    ('title="Facebook chi nhánh 1"', 'title="Binh Duong Branch on Facebook"'),
    ('title="Facebook chi nhánh 2"', 'title="District 2 Branch on Facebook"'),
    ('title="TikTok chi nhánh 1"', 'title="Binh Duong Branch on TikTok"'),
    ('title="TikTok chi nhánh 2"', 'title="District 2 Branch on TikTok"'),
    ('title="YouTube HEAD Việt Thái Quân"', 'title="HEAD Viet Thai Quan on YouTube"'),
    ('>Kênh YouTube HEAD Việt Thái Quân</a>', '>HEAD Viet Thai Quan YouTube channel</a>'),
    ('>HEAD Việt Thái Quân 1 trên Facebook</a>', '>HEAD Viet Thai Quan 1 on Facebook</a>'),
    ('>HEAD Việt Thái Quân 2 trên Facebook</a>', '>HEAD Viet Thai Quan 2 on Facebook</a>'),
    ('<div class="card"><h3>Bảo dưỡng &amp; sửa chữa</h3><p>Thay nhớt, bảo dưỡng định kỳ, sửa chữa với phụ tùng chính hãng ngay tại chỗ. Hỗ trợ cứu hộ tận nơi.</p></div>',
     '<div class="card"><h3>Servicing &amp; repairs</h3><p>Oil changes, scheduled maintenance and repairs with genuine parts, done on site. Roadside assistance available.</p></div>'),
    ('<div class="card"><h3>Bảo dưỡng &amp; sửa chữa</h3><p>Thay nhớt, bảo dưỡng định kỳ với phụ tùng chính hãng. Hỗ trợ cứu hộ tận nơi khi xe gặp sự cố.</p></div>',
     '<div class="card"><h3>Servicing &amp; repairs</h3><p>Oil changes and scheduled maintenance with genuine parts. Roadside assistance if your bike breaks down.</p></div>'),
    # JSON-LD chung
    ('"alternateName": "Xe Máy HEAD Việt Thái Quân 1"', '"alternateName": "Xe Máy HEAD Việt Thái Quân 1"'),
    ('"addressLocality": "Phường Đông Hòa"', '"addressLocality": "Dong Hoa Ward"'),
    ('"addressLocality": "Phường Bình Trưng"', '"addressLocality": "Binh Trung Ward"'),
    ('"addressRegion": "Thành phố Hồ Chí Minh"', '"addressRegion": "Ho Chi Minh City"'),
    ('"addressRegion": "TP.HCM"', '"addressRegion": "Ho Chi Minh City"'),
    ('    "name": "HEAD Việt Thái Quân",\n    "url": "https://headvietthaiquan.vn/"', '    "name": "HEAD Viet Thai Quan",\n    "url": "https://headvietthaiquan.vn/en/"'),
]

# ---- Bảng dịch chung cho landing page xe điện (CUV e:, UC3) ----
LANDING_DIEN = [
    ('content="vi_VN"',
     'content="en_US"'),
    ('"name": "Trang chủ",\n      "item": "https://headvietthaiquan.vn/"',
     '"name": "Home",\n      "item": "https://headvietthaiquan.vn/en/"'),
    ('"name": "Xe điện",\n      "item": "https://headvietthaiquan.vn/xe-dien/"',
     '"name": "Electric scooters",\n      "item": "https://headvietthaiquan.vn/en/honda-electric-scooters/"'),
    ('"category": "Xe máy điện"',
     '"category": "Electric scooter"'),
    ('"name": "HEAD Việt Thái Quân"',
     '"name": "HEAD Viet Thai Quan"'),
    ('Tại HEAD Việt Thái Quân, cửa hàng Honda ủy nhiệm ở TP.HCM: 53 QL1K, phường Đông Hòa (điện thoại 0274 3779 889, mở cửa 07:30–18:00) và 111 Nguyễn Duy Trinh, phường Bình Trưng (điện thoại 028 7772 6789, mở cửa 07:30–19:30). Bạn gọi trước để cửa hàng báo màu đang có và giữ xe.',
     'At HEAD Viet Thai Quan, an authorised Honda dealer with two stores in Ho Chi Minh City: 111 Nguyen Duy Trinh, Binh Trung Ward, formerly District 2 (028 7772 6789, open 07:30–19:30) and 53 QL1K, Dong Hoa Ward (0274 3779 889, open 07:30–18:00). For English, call 083 456 7001 first and we will tell you which colours are available.'),
    ('Có. Chọn \\"Trả góp\\" trong form trên trang hoặc gọi 028 7772 6789 để nhân viên báo mức trả trước, kỳ hạn và hồ sơ theo ngân hàng đối tác tại thời điểm mua.',
     'Yes. Choose Instalments in the form on this page or call 083 456 7001 for the down payment, terms and paperwork required by our partner banks at the time of purchase.'),
    ('Có. Chọn "Trả góp" trong form trên trang hoặc gọi 028 7772 6789 để nhân viên báo mức trả trước, kỳ hạn và hồ sơ theo ngân hàng đối tác tại thời điểm mua.',
     'Yes. Choose Instalments in the form on this page or call 083 456 7001 for the down payment, terms and paperwork required by our partner banks at the time of purchase.'),
    ('<a href="tel:+842877726789"><img class="ico-xe" src="/icon-xe-may.svg" alt="" width="18" height="18">028 7772 6789</a>',
     '<a href="tel:+84834567001"><img class="ico-xe" src="/icon-xe-may.svg" alt="" width="18" height="18">English hotline 083 456 7001</a>'),
    ('<a class="btn s350-goi" href="tel:+842877726789">☎ 028 7772 6789</a>',
     '<a class="btn s350-goi" href="tel:+84834567001">☎ 083 456 7001</a>'),
    ('<a class="call" href="tel:+842877726789">',
     '<a class="call" href="tel:+84834567001">'),
    ('<a href="/xe-dien/" class="active">Xe điện</a>',
     '<a href="/en/honda-electric-scooters/" class="active">Electric</a>'),
    ('Chọn màu xe',
     'Choose a colour'),
    ('Trắng Ngọc Trai',
     'Pearl White'),
    ('Nhận báo giá màu này',
     'Get a quote for this colour'),
    ('kết nối điện thoại để xem chỉ đường, nghe gọi và phát nhạc.',
     'connect your phone for navigation, calls and music.'),
    ('<strong>Ba chế độ lái:</strong> Tiêu chuẩn, Thể thao, Tiết kiệm, có thêm chế độ lùi.',
     '<strong>Three riding modes:</strong> Standard, Sport and Econ, plus a reverse mode.'),
    ('Đăng ký nhận báo giá lăn bánh',
     'Request an on-the-road quote'),
    ('Nhận báo giá lăn bánh',
     'Get an on-the-road quote'),
    ('Họ và tên <span',
     'Full name <span'),
    ('Số điện thoại <span',
     'Phone number <span'),
    ('placeholder="Nguyễn Văn A"',
     'placeholder="John Smith"'),
    ('Hình thức mua</label>',
     'How you want to buy</label>'),
    ('<option>Trả góp</option>',
     '<option>Instalments</option>'),
    ('Chưa quyết định',
     'Not decided yet'),
    ('Chi nhánh muốn nhận xe',
     'Preferred store'),
    ('Chi nhánh Bình Dương cũ – 53 QL1K, phường Đông Hòa',
     'Binh Duong Branch – 53 QL1K, Dong Hoa Ward'),
    ('Chi nhánh Quận 2 cũ – 111 Nguyễn Duy Trinh, phường Bình Trưng',
     'District 2 Branch – 111 Nguyen Duy Trinh, Binh Trung Ward'),
    ('Chi nhánh nào cũng được',
     'Either store'),
    ('Ghi chú</label>',
     'Notes</label>'),
    ('Thời gian tiện nhận cuộc gọi…',
     'Best time to call…'),
    ('Gửi thông tin',
     'Send'),
    ('Thông tin chỉ dùng để cửa hàng liên hệ tư vấn mua xe, không chia sẻ cho bên thứ ba. Cần gấp? Gọi <a href="tel:+842877726789"><strong>028 7772 6789</strong></a>.',
     'We only use your details to contact you about your purchase and never share them with third parties. Urgent? Call <a href="tel:+84834567001"><strong>083 456 7001</strong></a>.'),
    ('Xem xe trực tiếp tại 2 chi nhánh',
     'Visit one of our two stores'),
    ('HEAD Việt Thái Quân 1 – Làng Đại Học',
     'HEAD Viet Thai Quan 1 – University Village'),
    ('HEAD Việt Thái Quân 2 – Bình Trưng',
     'HEAD Viet Thai Quan 2 – Binh Trung'),
    ('href="/head-viet-thai-quan-1/">Xem chi nhánh 1',
     'href="/en/head-viet-thai-quan-1/">See branch 1'),
    ('href="/head-viet-thai-quan-2/">Xem chi nhánh 2',
     'href="/en/head-viet-thai-quan-2/">See branch 2'),
    ('href="/xe-dien/">← Xem tất cả xe điện',
     'href="/en/honda-electric-scooters/">← See all electric scooters'),
    ("'Đang xem: '",
     "'Now showing: '"),
    ("'Vui lòng nhập họ và tên.'",
     "'Please enter your name.'"),
    ("'Số điện thoại chưa đúng. Vui lòng nhập 10 số, ví dụ 0909 642 049.'",
     "'That phone number does not look right. Please enter a 10-digit Vietnamese number, e.g. 0909 642 049.'"),
    ("'Cảm ơn ' + d.ten + '! Cửa hàng đã nhận thông tin và sẽ gọi lại số ' +",
     "'Thank you, ' + d.ten + '! We have received your details and will call ' +"),
    ('\' trong giờ làm việc. Cần gấp, bạn gọi <a href="tel:+842877726789"><strong>028 7772 6789</strong></a>.\'',
     '\' during opening hours. Urgent? Call <a href="tel:+84834567001"><strong>083 456 7001</strong></a>.\''),
    ("'Đang gửi…'",
     "'Sending…'"),
    ('\'Gửi chưa thành công. Bạn gọi giúp <a href="tel:+842877726789"><strong>028 7772 6789</strong></a> hoặc <a href="https://zalo.me/0909642049">nhắn Zalo</a>.\'',
     '\'Your message was not sent. Please call <a href="tel:+84834567001"><strong>083 456 7001</strong></a> or <a href="https://zalo.me/0909642049">message us on Zalo</a>.\''),
    ('Nếu ứng dụng email không tự mở, bạn <a href="https://zalo.me/0909642049">nhắn Zalo</a> hoặc gọi trực tiếp giúp cửa hàng nhé.',
     'If your email app does not open, <a href="https://zalo.me/0909642049">message us on Zalo</a> or call us directly.'),
]

# ---- Bảng dịch riêng từng trang ----
PER_PAGE = {
"index.html": [
    ('<title>HEAD Việt Thái Quân – Đại lý xe máy Honda ủy nhiệm TP.HCM</title>', '<title>HEAD Viet Thai Quan – Authorised Honda Motorcycle Dealer in Ho Chi Minh City</title>'),
    ('<meta name="description" content="Đại lý Honda ủy nhiệm tại 53 QL1K, phường Đông Hòa và 111 Nguyễn Duy Trinh, phường Bình Trưng, TP.HCM. Mua xe trả góp, bảo dưỡng và phụ tùng chính hãng.">',
     '<meta name="description" content="Authorised Honda dealer (HEAD) at 53 National Route 1K, Dong Hoa Ward and 111 Nguyen Duy Trinh, Binh Trung Ward, Ho Chi Minh City. New Honda motorcycles, financing, servicing and genuine parts. English-speaking staff.">'),
    ('"name": "HEAD Việt Thái Quân",', '"name": "HEAD Viet Thai Quan",'),
    ('"url": "https://headvietthaiquan.vn/",\n  "email"', '"url": "https://headvietthaiquan.vn/en/",\n  "email"'),
    ('"description": "Hệ thống cửa hàng xe máy Honda ủy nhiệm (HEAD) Việt Thái Quân tại TP.HCM: chi nhánh 1 tại phường Đông Hòa (Dĩ An) và chi nhánh 2 tại phường Bình Trưng (Quận 2)."',
     '"description": "Viet Thai Quan authorised Honda motorcycle dealers (HEAD) in Ho Chi Minh City: branch 1 in Dong Hoa Ward (Di An) and branch 2 in Binh Trung Ward (District 2)."'),
    ('{"@type": "MotorcycleDealer", "name": "HEAD Việt Thái Quân 1", "url": "https://headvietthaiquan.vn/head-viet-thai-quan-1/"}', '{"@type": "MotorcycleDealer", "name": "HEAD Viet Thai Quan 1", "url": "https://headvietthaiquan.vn/en/head-viet-thai-quan-1/"}'),
    ('{"@type": "MotorcycleDealer", "name": "HEAD Việt Thái Quân 2", "url": "https://headvietthaiquan.vn/head-viet-thai-quan-2/"}', '{"@type": "MotorcycleDealer", "name": "HEAD Viet Thai Quan 2", "url": "https://headvietthaiquan.vn/en/head-viet-thai-quan-2/"}'),
    ('<span>Phục vụ bà con từ 2004</span>', '<span>Serving the community since 2004</span>'),
    ('alt="Khuyến mãi Tết cùng Honda – Rinh lộc bao la, từ 01/12/2026 đến 05/02/2027"', 'alt="Tết cùng Honda – Rinh lộc bao la promotion, 1 Dec 2026 – 5 Feb 2027"'),
    ('alt="Bảng quà tặng Tết cùng Honda – Rinh lộc bao la theo từng dòng xe"', 'alt="Tết cùng Honda – Rinh lộc bao la gift table by model"'),
    ('<h2 class="sec">Vì sao chọn HEAD Việt Thái Quân?</h2>', '<h2 class="sec">Why choose HEAD Viet Thai Quan?</h2>'),
    ('<p class="sec-sub">Hàng nghìn khách hàng đã chọn và nhận xe tại cửa hàng — cảm ơn quý khách đã tin tưởng HEAD Việt Thái Quân.</p>',
     '<p class="sec-sub">Thousands of customers have chosen and collected their bikes at our stores — thank you for trusting HEAD Viet Thai Quan.</p>'),
    ('aria-label="Hình ảnh khách hàng nhận xe tại HEAD Việt Thái Quân"', 'aria-label="Customers collecting their new Honda at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda SH tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda SH at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda ADV 350 tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda ADV 350 at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda LEAD tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda LEAD at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe tay ga Honda tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda scooter at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe máy điện Honda ICON e: tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda ICON e: electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda Super Cub tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda Super Cub at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda Vision màu đỏ tại HEAD Việt Thái Quân"', 'alt="Customer collecting a red Honda Vision at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda Air Blade tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda Air Blade at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda Vision màu xanh tại HEAD Việt Thái Quân"', 'alt="Customer collecting a blue Honda Vision at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda Vario 125 màu trắng tại HEAD Việt Thái Quân"', 'alt="Customer collecting a white Honda Vario 125 at HEAD Viet Thai Quan"'),
    ('alt="Khách hàng nhận xe Honda CBR tại HEAD Việt Thái Quân"', 'alt="Customer collecting a Honda CBR at HEAD Viet Thai Quan"'),
    ('<h1>Mua xe máy Honda chính hãng tại phường Đông Hòa &amp; phường Bình Trưng, TP.HCM</h1>', '<h1>Genuine Honda motorcycles in Dong Hoa Ward &amp; Binh Trung Ward, Ho Chi Minh City</h1>'),
    ('<a class="rv-anh" href="/head-viet-thai-quan-1/"><img src="/cua-hang-1.jpg" alt="Mặt tiền HEAD Việt Thái Quân 1 – phường Đông Hòa"', '<a class="rv-anh" href="/en/head-viet-thai-quan-1/"><img src="/cua-hang-1.jpg" alt="HEAD Viet Thai Quan 1 storefront – Dong Hoa Ward"'),
    ('<a class="rv-anh" href="/head-viet-thai-quan-2/"><img src="/cua-hang-2.jpg" alt="Mặt tiền HEAD Việt Thái Quân 2 – phường Bình Trưng"', '<a class="rv-anh" href="/en/head-viet-thai-quan-2/"><img src="/cua-hang-2.jpg" alt="HEAD Viet Thai Quan 2 storefront – Binh Trung Ward"'),
    ('<span class="cn-phuong">Phường Đông Hòa · Làng Đại Học (Bình Dương cũ)</span>', '<span class="cn-phuong">Dong Hoa Ward · University Village (formerly Binh Duong)</span>'),
    ('<span class="cn-phuong">Phường Bình Trưng · Quận 2 cũ</span>', '<span class="cn-phuong">Binh Trung Ward · formerly District 2</span>'),
    ('<h2 class="rv-title"><a href="/head-viet-thai-quan-1/">HEAD Việt Thái Quân 1</a></h2>', '<h2 class="rv-title"><a href="/en/head-viet-thai-quan-1/">HEAD Viet Thai Quan 1</a></h2>'),
    ('<h2 class="rv-title"><a href="/head-viet-thai-quan-2/">HEAD Việt Thái Quân 2</a></h2>', '<h2 class="rv-title"><a href="/en/head-viet-thai-quan-2/">HEAD Viet Thai Quan 2</a></h2>'),
    ('<p>“Honda recommended có khác! Ai đã từng sử dụng dịch vụ nhiều nơi thì sẽ có cảm nhận y mình từ dịch vụ chăm sóc khác biệt hẳn các HEAD khác.”</p>',
     '<p>“A Honda-recommended dealer really is different! Anyone who has had their bike serviced at many places will feel, as I did, that the customer care here stands out from other HEAD dealers.”</p>'),
    ('<p class="rv-meta">Trung bình <b class="stars">4.9★</b> từ 1.648 đánh giá Google<a href="/head-viet-thai-quan-1/">Xem chi nhánh 1 →</a></p>',
     '<p class="rv-meta">Average <b class="stars">4.9★</b> from 1,648 Google reviews<a href="/en/head-viet-thai-quan-1/">View branch 1 →</a></p>'),
    ('<p class="rv-meta">Trung bình <b class="stars">4.7★</b> từ 1.955 đánh giá Google<a href="/head-viet-thai-quan-2/">Xem chi nhánh 2 →</a></p>',
     '<p class="rv-meta">Average <b class="stars">4.7★</b> from 1,955 Google reviews<a href="/en/head-viet-thai-quan-2/">View branch 2 →</a></p>'),
    ('<h2 class="sec">Bản đồ &amp; chỉ đường đến 2 cửa hàng</h2>', '<h2 class="sec">Map &amp; directions to our two stores</h2>'),
    ('<h3>HEAD Việt Thái Quân 1 – phường Đông Hòa</h3>', '<h3>HEAD Viet Thai Quan 1 – Dong Hoa Ward</h3>'),
    ('<h3>HEAD Việt Thái Quân 2 – phường Bình Trưng</h3>', '<h3>HEAD Viet Thai Quan 2 – Binh Trung Ward</h3>'),
    ('<span class="badge">Khuyến mại 01/12/2026 – 05/02/2027</span>', '<span class="badge">Promotion 1 Dec 2026 – 5 Feb 2027</span>'),
    ('<h2 class="sec">Tết cùng Honda – Rinh lộc bao la</h2>', '<h2 class="sec">“Tết cùng Honda – Rinh lộc bao la” Tet promotion</h2>'),
    ('<p>Mua xe Honda được quay số tại cửa hàng, cơ hội trúng 5.000 xe Wave Alpha và 200 điện thoại iPhone 18 Pro 256GB. Không trúng thưởng vẫn nhận phiếu mua sắm phụ kiện, voucher thẻ điện thoại đến 2,5 triệu đồng, quà tặng công nghệ hoặc gói trả góp lãi suất 0,39% tùy dòng xe.</p>',
     '<p>Buy a Honda and join the in-store lucky draw for a chance to win one of 5,000 Wave Alpha motorcycles or 200 iPhone 18 Pro 256GB phones. If you do not win, you still receive accessory and phone top-up vouchers worth up to VND 2.5 million, a tech gift or a 0.39% interest instalment plan, depending on the model.</p>'),
    ('<a class="btn btn-red mt-2" href="/khuyen-mai/">Xem chi tiết chương trình khuyến mãi</a>', '<a class="btn btn-red mt-2" href="%s">See promotion details</a>' % GT.format(path="/khuyen-mai/")),
    ('aria-label="Video khuyến mại Tết cùng Honda – Rinh lộc bao la"', 'aria-label="Tết cùng Honda – Rinh lộc bao la promotion video"'),
    ('<h2 class="sec">Xe xăng bán chạy</h2>', '<h2 class="sec">Best-selling petrol models</h2>'),
    ('<p class="sec-sub">Đầy đủ các dòng xe tay ga, xe số và xe côn tay Honda mới nhất. Giá lăn bánh và ưu đãi cập nhật tại cửa hàng.</p>',
     '<p class="sec-sub">The full Honda range: scooters, underbone (cub) models and manual-clutch bikes. On-the-road prices and offers are updated in store.</p>'),
    ('alt="Honda SH 350i 2027 tại HEAD Việt Thái Quân"', 'alt="Honda SH 350i 2027 at HEAD Viet Thai Quan"'),
    ('<span class="price">Từ 154 triệu</span>', '<span class="price">From VND 154 million</span>'),
    ('<a class="product" href="/xe-may/sh350i-2027/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/sh350i-2027/")),
    ('alt="Honda SH 2027 tại HEAD Việt Thái Quân"', 'alt="Honda SH 2027 at HEAD Viet Thai Quan"'),
    ('<span class="price">Từ 77 triệu</span>', '<span class="price">From VND 77 million</span>'),
    ('<a class="product" href="/xe-may/sh2027/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/sh2027/")),
    ('alt="Tiêu chuẩn khí thải Euro 4"', 'alt="Euro 4 emission standard"'),
    ('<span class="tag-moi">Xe mới</span>', '<span class="tag-moi">New model</span>'),
    ('alt="Honda Vision tại HEAD Việt Thái Quân"', 'alt="Honda Vision at HEAD Viet Thai Quan"'),
    ('alt="Honda LEAD 125 tại HEAD Việt Thái Quân"', 'alt="Honda LEAD 125 at HEAD Viet Thai Quan"'),
    ('alt="Honda SH Mode 2027 tại HEAD Việt Thái Quân"', 'alt="Honda SH Mode 2027 at HEAD Viet Thai Quan"'),
    ('alt="Honda Vario 125 tại HEAD Việt Thái Quân"', 'alt="Honda Vario 125 at HEAD Viet Thai Quan"'),
    ('<span class="cat">Xe tay ga</span>', '<span class="cat">Scooter</span>'),
    ('<span class="price">Từ 32 triệu</span>', '<span class="price">From VND 32 million</span>'),
    ('<a class="product" href="/xe-may/vision/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/vision/")),
    ('<span class="price">Từ 60 triệu</span>', '<span class="price">From VND 60 million</span>'),
    ('<span class="tag-moi">Xe mới nhất</span>', '<span class="tag-moi">Newest model</span>'),
    ('<a class="product" href="/xe-may/sh-mode-2027/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/sh-mode-2027/")),
    ('<span class="price">Từ 40 triệu</span>', '<span class="price">From VND 40 million</span>'),
    ('<a class="product" href="/xe-may/lead/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/lead/")),
    ('<span class="price">Từ 39 triệu</span>', '<span class="price">From VND 39 million</span>'),
    ('<a class="product" href="/xe-may/vario125/">', '<a class="product" href="%s">' % GT.format(path="/xe-may/vario125/")),
    ('<div class="mt-3"><a class="btn btn-red" href="/xe-may/">Xem tất cả xe xăng &amp; bảng giá</a></div>', '<div class="mt-3"><a class="btn btn-red" href="%s">See all petrol models &amp; prices</a></div>' % GT.format(path="/xe-may/")),
    ('<h2 class="sec">Xe điện</h2>', '<h2 class="sec">Electric scooters</h2>'),
    ('<p class="sec-sub">Giá UC3 đã gồm pin. Giá CUV e: và ICON e: chưa gồm pin, có thể thuê pin theo tháng hoặc mua pin kèm xe.</p>', '<p class="sec-sub">The UC3 price includes the battery. CUV e: and ICON e: prices exclude it: rent the battery monthly or buy it with the scooter.</p>'),
    ('<a class="product" href="/xe-dien/uc3/">', '<a class="product" href="/en/honda-uc3/">'),
    ('<a class="product" href="/xe-dien/cuv-e/">', '<a class="product" href="/en/honda-cuv-e/">'),
    ('alt="Xe máy điện Honda UC3 tại HEAD Việt Thái Quân"', 'alt="Honda UC3 electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Xe máy điện Honda CUV e: tại HEAD Việt Thái Quân"', 'alt="Honda CUV e: electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Xe máy điện Honda ICON e: tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: electric scooter at HEAD Viet Thai Quan"'),
    ('<span class="price">Từ 57 triệu</span>', '<span class="price">From VND 57 million</span>'),
    ('<span class="price"><del>45 triệu</del> Khuyến mại: 35 triệu</span>', '<span class="price"><del>VND 45 million</del> Promotion: VND 35 million</span>'),
    ('<span class="price">Từ 20 triệu</span>', '<span class="price">From VND 20 million</span>'),
    ('<span class="cat">Xe điện</span>', '<span class="cat">Electric</span>'),
    ('<a class="product" href="/xe-dien/icon-e/">', '<a class="product" href="/en/honda-icon-e/">'),
    ('<div class="mt-3"><a class="btn btn-red" href="/xe-dien/">Xem tất cả xe điện</a></div>', '<div class="mt-3"><a class="btn btn-red" href="/en/honda-electric-scooters/">See all electric scooters</a></div>'),
],
"head-viet-thai-quan-1/index.html": [
    ('<title>HEAD Việt Thái Quân 1 – 53 QL1K, phường Đông Hòa</title>', '<title>HEAD Viet Thai Quan 1 – 53 National Route 1K, Dong Hoa Ward (Di An)</title>'),
    ('<meta name="description" content="Cửa hàng xe máy Honda ủy nhiệm tại 53 QL1K, phường Đông Hòa, TP.HCM (Dĩ An cũ). 4.9★ từ 1.648 đánh giá Google. Mở cửa 07:30–18:00 hằng ngày.">',
     '<meta name="description" content="Authorised Honda motorcycle dealer at 53 National Route 1K, Dong Hoa Ward, Ho Chi Minh City (formerly Di An). Rated 4.9★ from 1,648 Google reviews. Open daily 07:30–18:00.">'),
    ('"name": "HEAD Việt Thái Quân 1",', '"name": "HEAD Viet Thai Quan 1",'),
    ('"url": "https://headvietthaiquan.vn/head-viet-thai-quan-1/",', '"url": "https://headvietthaiquan.vn/en/head-viet-thai-quan-1/",'),
    ('<span>HEAD Việt Thái Quân 1 · phường Đông Hòa</span>', '<span>HEAD Viet Thai Quan 1 · Dong Hoa Ward</span>'),
    ('<h1>HEAD Việt Thái Quân 1 – Cửa hàng xe máy Honda tại phường Đông Hòa, Dĩ An</h1>', '<h1>HEAD Viet Thai Quan 1 – Honda motorcycle dealer in Dong Hoa Ward, Di An</h1>'),
    ('<p>Đại lý Honda ủy nhiệm sớm nhất trên Quốc lộ 1K, phục vụ bà con khu vực Làng Đại Học, phường Đông Hòa, Dĩ An, Thủ Đức hơn 20 năm. Đánh giá 4.9★ từ 1.648 khách hàng trên Google.</p>',
     '<p>The first authorised Honda dealer on National Route 1K, serving the University Village area, Dong Hoa Ward, Di An and Thu Duc for over 20 years. Rated 4.9★ by 1,648 customers on Google.</p>'),
    ('☎ Gọi 0274 3779 889', '☎ Call 0274 3779 889'),
    ('<p style="color:var(--gray);font-size:.92rem">Khách hàng gần Làng Đại Học, phường Đông Hòa, Dĩ An, Linh Xuân, Thủ Đức ghé cửa hàng để xem xe, nhận báo giá lăn bánh và ưu đãi mới nhất.</p>',
     '<p style="color:var(--gray);font-size:.92rem">Customers near the University Village, Dong Hoa Ward, Di An, Linh Xuan and Thu Duc are welcome to visit the store to view bikes, get an on-the-road quote and the latest offers.</p>'),
    ('<h2 class="sec">Dịch vụ tại chi nhánh 1</h2>', '<h2 class="sec">Services at branch 1</h2>'),
    ('<div class="card"><h3>Bán xe máy Honda mới</h3><p>Đầy đủ xe tay ga, xe số, xe côn tay và xe điện Honda. Hỗ trợ đăng ký biển số, giao xe tận nơi.</p></div>',
     '<div class="card"><h3>New Honda motorcycles</h3><p>Full range of Honda scooters, underbone models, manual-clutch bikes and electric scooters. We handle registration and number plates, and deliver to your door.</p></div>'),
    ('<div class="card"><h3>Mua xe trả góp</h3><p>Thủ tục rõ ràng – đúng quy định, ít chi phí, duyệt nhanh. Mua xe nhẹ gánh, an tâm sử dụng lâu dài.</p></div>',
     '<div class="card"><h3>Financing</h3><p>Clear, fully compliant paperwork, low fees and fast approval. Own your bike with lighter monthly payments.</p></div>'),
],
"head-viet-thai-quan-2/index.html": [
    ('<title>HEAD Việt Thái Quân 2 – 111 Nguyễn Duy Trinh, Bình Trưng</title>', '<title>HEAD Viet Thai Quan 2 – 111 Nguyen Duy Trinh, Binh Trung Ward (District 2)</title>'),
    ('<meta name="description" content="Cửa hàng xe máy Honda ủy nhiệm tại 111 Nguyễn Duy Trinh, phường Bình Trưng, TP.HCM (Quận 2 cũ). 4.7★ từ 1.955 đánh giá Google. Mở cửa đến 19:30.">',
     '<meta name="description" content="Authorised Honda motorcycle dealer at 111 Nguyen Duy Trinh, Binh Trung Ward, Ho Chi Minh City (formerly District 2). Rated 4.7★ from 1,955 Google reviews. Open until 19:30. English-speaking management.">'),
    ('"name": "HEAD Việt Thái Quân 2",', '"name": "HEAD Viet Thai Quan 2",'),
    ('"url": "https://headvietthaiquan.vn/head-viet-thai-quan-2/",', '"url": "https://headvietthaiquan.vn/en/head-viet-thai-quan-2/",'),
    ('<span>HEAD Việt Thái Quân 2 · phường Bình Trưng, Quận 2</span>', '<span>HEAD Viet Thai Quan 2 · Binh Trung Ward, District 2</span>'),
    ('<h1>HEAD Việt Thái Quân 2 – Cửa hàng xe máy Honda tại phường Bình Trưng, Quận 2</h1>', '<h1>HEAD Viet Thai Quan 2 – Honda motorcycle dealer in Binh Trung Ward, District 2</h1>'),
    ('<p>Đại lý Honda ủy nhiệm tại 111 Nguyễn Duy Trinh, phục vụ khách hàng khu vực Quận 2, Thủ Đức và TP.HCM. Đánh giá 4.7★ từ 1.955 khách hàng trên Google. Mở cửa đến 19:30 mỗi ngày.</p>',
     '<p>Authorised Honda dealer at 111 Nguyen Duy Trinh, serving customers across District 2, Thu Duc and Ho Chi Minh City. Rated 4.7★ by 1,955 customers on Google. Open until 19:30 every day. Our management speaks English.</p>'),
    ('☎ Gọi 028 7772 6789', '☎ Call 028 7772 6789'),
    ('<li><strong>Hotline</strong>', '<li><strong>Hotline</strong>'),
    ('<p style="color:var(--gray);font-size:.92rem">Mở cửa muộn nhất khu vực – tiện cho khách hàng bảo dưỡng xe sau giờ làm. Hỗ trợ giao xe tận nơi.</p>',
     '<p style="color:var(--gray);font-size:.92rem">The latest-closing Honda dealer in the area – convenient for servicing after work. Home delivery available.</p>'),
    ('<h2 class="sec">Dịch vụ tại chi nhánh 2</h2>', '<h2 class="sec">Services at branch 2</h2>'),
    ('<div class="card"><h3>Bán xe máy Honda mới</h3><p>Showroom đầy đủ xe tay ga (SH, SH Mode, LEAD, Vision, Vario, Air Blade), xe số, xe côn tay và xe điện ICON e:.</p></div>',
     '<div class="card"><h3>New Honda motorcycles</h3><p>Showroom with the full range of scooters (SH, SH Mode, LEAD, Vision, Vario, Air Blade), underbone models, manual-clutch bikes and the ICON e: electric scooter.</p></div>'),
    ('<div class="card"><h3>Thu xe cũ – đổi xe mới</h3><p>Định giá xe cũ minh bạch, hỗ trợ lên đời xe Honda mới với chi phí tốt nhất.</p></div>',
     '<div class="card"><h3>Trade-in &amp; upgrade</h3><p>Transparent valuation of your current bike and the best deal on upgrading to a new Honda.</p></div>'),
],
"xe-dien/index.html": [
    ('<title>Xe điện Honda – Giá UC3, CUV e:, ICON e: | HEAD Việt Thái Quân</title>',
     '<title>Honda Electric Scooters in HCMC – ICON e: Price &amp; Battery Rental | HEAD Viet Thai Quan</title>'),
    ('<meta name="description" content="Xe máy điện Honda UC3, CUV e: và ICON e: tại HEAD Việt Thái Quân TP.HCM. Giá từ 19,49 triệu, đi 71–120 km mỗi lần sạc, thuê pin hoặc mua kèm pin.">',
     '<meta name="description" content="Genuine Honda electric scooters at HEAD Viet Thai Quan, Ho Chi Minh City: ICON e: from VND 19.49M, battery rental VND 250k/month, up to 71 km per charge. In stock now, English-speaking staff.">'),
    ('<span>Mua xe điện ICON e: tặng ngay 2 triệu đồng tiền mặt – đến 31/12/2026</span>',
     '<span>Buy an ICON e: electric scooter and get VND 2 million cash back – until 31/12/2026</span>'),
    ('<a href="/xe-dien/" class="active">Xe điện</a>', '<a href="/en/honda-electric-scooters/" class="active">Electric</a>'),
    ('<div class="hero hero-ev">\n  <div class="container">', '<div class="hero hero-ev">\n  <div class="container hero-split">'),
    ('<p style="font-size:.9rem;opacity:.9;margin-bottom:8px"><a href="/">Trang chủ</a> › Xe điện</p>',
     '<p style="font-size:.9rem;opacity:.9;margin-bottom:8px"><a href="/en/">Home</a> › Electric scooters</p>'),
    ('<h1>Xe máy điện Honda tại HEAD Việt Thái Quân</h1>', '<h1>The ICON e: – Honda\'s first licence-free electric moped</h1>\n'
     '    <p class="hero-price">From <strong>VND 19,490,000</strong> <span class="hero-offer">🎁 VND 2M cash back until 31/12</span></p>\n'
     '    <figure class="hero-bike"><img src="/icon-e.jpg" alt="Honda ICON e: electric moped in green" width="1000" height="750"></figure>'),
    ('<p>Xe điện Honda chính hãng: êm, không xăng, sạc tại nhà. Thuê pin hoặc mua pin kèm xe, bảo dưỡng chính hãng ngay tại cửa hàng ở phường Đông Hòa và phường Bình Trưng, TP.HCM.</p>',
     '<ul class="hero-feats">'
     '<li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10h5M7 14h3M3 3l18 18"/></svg>No licence</li>'
     '<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 18a8 8 0 1 1 16 0"/><path d="M12 18l4-6"/></svg>70+ km range</li>'
     '<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4C10 4 5 9 5 19"/><path d="M20 4c0 8-5 13-13 13"/><path d="M5 19l-2 2"/></svg><span>Super light <small>87 kg</small></span></li>'
     '<li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="15" rx="2"/><path d="M9 3h6v3H9zM10 11h4M10 15h4"/></svg>Portable battery</li>'
     '</ul>'),
    # Trang EN: moi nut goi dan ve so tu van tieng Anh 083 456 7001 (footer giu so cua hang)
    ('<span><a href="tel:+842877726789"><img class="ico-xe" src="/icon-xe-may.svg" alt="" width="18" height="18">028 7772 6789</a>',
     '<span><a href="tel:+84834567001"><img class="ico-xe" src="/icon-xe-may.svg" alt="" width="18" height="18">English hotline 083 456 7001</a>'),
    ('<a class="btn btn-white" href="tel:+842877726789">☎ Nhận báo giá lăn bánh</a>', '<a class="btn btn-white" href="tel:+84834567001">☎ Call 083 456 7001 for a quote</a>'),
    ('<a class="call" href="tel:+842877726789">☎ Gọi ngay</a>', '<a class="call" href="tel:+84834567001">☎ Call now</a>'),
    ('<a class="btn btn-outline" href="/khuyen-mai/">Xem khuyến mãi tháng này</a>', '<a class="btn btn-outline" href="/en/honda-icon-e/">ICON e: specs &amp; battery options</a>'),
    ('<p class="sec-sub">Giá UC3 đã gồm pin. Giá CUV e: và ICON e: chưa gồm pin, có thể thuê pin theo tháng hoặc mua pin kèm xe.</p>', '<p class="sec-sub">The UC3 price includes the battery. CUV e: and ICON e: prices exclude it: rent the battery monthly or buy it with the scooter.</p>'),
    ('<a class="product" href="/xe-dien/uc3/">', '<a class="product" href="/en/honda-uc3/">'),
    ('<a class="product" href="/xe-dien/cuv-e/">', '<a class="product" href="/en/honda-cuv-e/">'),
    ('alt="Xe máy điện Honda UC3 tại HEAD Việt Thái Quân"', 'alt="Honda UC3 electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Xe máy điện Honda CUV e: tại HEAD Việt Thái Quân"', 'alt="Honda CUV e: electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Xe máy điện Honda ICON e: tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: electric scooter at HEAD Viet Thai Quan"'),
    ('<span class="price">Từ 56,5 triệu</span>', '<span class="price">From VND 56.5 million</span>'),
    ('<span class="price">44,2 triệu</span>', '<span class="price">VND 44.2 million</span>'),
    ('<span class="price">Từ 19,49 triệu</span>', '<span class="price">From VND 19.49 million</span>'),
    ('<span class="cat">Xe điện</span>', '<span class="cat">Electric</span>'),
    ('<h2 class="sec" id="xe-dien">Các dòng xe điện Honda</h2>', '<h2 class="sec" id="models">Honda electric models</h2>'),
    ('<h2 class="sec" id="icon-e">Chọn màu ICON e:</h2>', '<h2 class="sec" id="price">What the ICON e: costs</h2>\n'
     '    <div class="cost-grid mt-2">\n'
     '      <div class="cost"><span class="cost-k">Scooter</span><strong>from VND 19,490,000</strong><span>incl. VAT, without battery</span></div>\n'
     '      <div class="cost"><span class="cost-k">Rent the battery</span><strong>VND 250,000/month</strong><span>+ VND 2,000,000 deposit</span></div>\n'
     '      <div class="cost"><span class="cost-k">Or buy the battery</span><strong>VND 9,000,000</strong><span>one-off, no monthly fee</span></div>\n'
     '    </div>\n'
     '    <h2 class="sec" id="electric" style="margin-top:44px">Six colours, three editions</h2>'),
    ('href="/xe-dien/icon-e/"', 'href="/en/honda-icon-e/"'),
    ('<span class="cat">Xe điện · Thể thao</span>', '<span class="cat">Sport edition</span>'),
    ('<span class="cat">Xe điện · Cao cấp</span>', '<span class="cat">Deluxe edition</span>'),
    ('<span class="cat">Xe điện · Đặc biệt</span>', '<span class="cat">Special edition</span>'),
    ('<h3>ICON e: Xanh</h3>', '<h3>ICON e: Green</h3>'),
    ('<h3>ICON e: Xám</h3>', '<h3>ICON e: Grey</h3>'),
    ('<h3>ICON e: Trắng xám</h3>', '<h3>ICON e: White &amp; Grey</h3>'),
    ('<h3>ICON e: Đỏ xám</h3>', '<h3>ICON e: Red &amp; Grey</h3>'),
    ('<h3>ICON e: Đen xám</h3>', '<h3>ICON e: Black &amp; Grey</h3>'),
    ('<h3>ICON e: Bạc nhám</h3>', '<h3>ICON e: Matte Silver</h3>'),
    ('<span class="price">19,89 triệu</span>', '<span class="price">VND 19,890,000</span>'),
    ('<span class="price">19,69 triệu</span>', '<span class="price">VND 19,690,000</span>'),
    ('<span class="price">19,49 triệu</span>', '<span class="price">VND 19,490,000</span>'),
    ('<span class="voucher voucher-ev">Tặng 2 triệu tiền mặt đến 31/12</span>', ''),
    ('alt="Honda ICON e: phiên bản Thể thao màu xanh - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Sport edition in green - electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Honda ICON e: phiên bản Thể thao màu xám - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Sport edition in grey - electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Honda ICON e: phiên bản Cao cấp màu trắng xám - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Deluxe edition in white and grey - electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Honda ICON e: phiên bản Cao cấp màu đỏ xám - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Deluxe edition in red and grey - electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Honda ICON e: phiên bản Cao cấp màu đen xám - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Deluxe edition in black and grey - electric scooter at HEAD Viet Thai Quan"'),
    ('alt="Honda ICON e: phiên bản Đặc biệt màu bạc nhám - xe máy điện tại HEAD Việt Thái Quân"', 'alt="Honda ICON e: Special edition in matte silver - electric scooter at HEAD Viet Thai Quan"'),
    ('<div class="note mt-3">Giá ICON e: là giá xe tham khảo, chưa gồm pin, chi phí đăng ký, biển số, bảo hiểm. Liên hệ cửa hàng để nhận <strong>báo giá lăn bánh chính xác</strong> và chi phí thuê/mua pin. Tìm xe xăng? Xem <a href="/xe-may/">bảng giá xe máy</a>.</div>',
     '<p class="mt-3" style="color:var(--gray);font-size:.88rem">Registration, number plate and insurance are extra. Call <a href="tel:+84834567001"><strong>083 456 7001</strong></a> (English) for an exact on-the-road quote, or see the <a href="/en/honda-icon-e/">ICON e: page</a> for specs, range and FAQs. Looking for a petrol scooter? See our <a href="%s">motorcycle price list</a>.</p>' % GT.format(path="/xe-may/")),
],
"xe-dien/cuv-e/index.html": [
    ('Phanh</th><td>Phanh kết hợp CBS',
     'Brakes</th><td>Combined Braking System (CBS)'),
    ('<title>Xe máy điện Honda CUV e: – Giá, thuê pin | HEAD Việt Thái Quân</title>',
     '<title>Honda CUV e: Electric Scooter – Price &amp; Battery Rental | HEAD Viet Thai Quan</title>'),
    ('Honda CUV e: đi khoảng 73 km mỗi lần sạc, 2 pin tháo rời, tốc độ khoảng 80 km/h. Giá 44,2 triệu chưa gồm pin, 63,8 triệu kèm 2 pin. Nhận báo giá tại TP.HCM.',
     'Honda CUV e: with about 73 km per charge, two removable batteries and a top speed of about 80 km/h. VND 44.2M without batteries, VND 63.8M with two. Ho Chi Minh City.'),
    ('content="Xe máy điện Honda CUV e: – 2 màu, pin tháo rời"',
     'content="Honda CUV e: electric scooter – 2 colours, removable batteries"'),
    ('<meta property="og:url" content="https://headvietthaiquan.vn/xe-dien/cuv-e/">',
     '<meta property="og:url" content="https://headvietthaiquan.vn/en/honda-cuv-e/">'),
    ('"url": "https://headvietthaiquan.vn/xe-dien/cuv-e/"',
     '"url": "https://headvietthaiquan.vn/en/honda-cuv-e/"'),
    ('"item": "https://headvietthaiquan.vn/xe-dien/cuv-e/"',
     '"item": "https://headvietthaiquan.vn/en/honda-cuv-e/"'),
    ('Phí thuê 2 pin là 245.455 đ/tháng (đã gồm VAT 8%), đặt cọc 2.000.000 đ, thanh toán theo kỳ 1, 3 hoặc 6 tháng. Pin thuê được thay miễn phí khi dung lượng giảm dưới 70%, theo chính sách của Honda Việt Nam từng thời điểm.',
     'Renting two batteries costs VND 245,455 per month including 8% VAT, plus a VND 2,000,000 deposit, paid every 1, 3 or 6 months. Rented batteries are replaced free of charge when capacity drops below 70%, subject to Honda Vietnam policy at the time.'),
    ('Có. Honda CUV e: có công suất tối đa khoảng 6 kW và tốc độ tối đa trên 50 km/h, thuộc nhóm xe mô tô điện. Người lái cần đủ 18 tuổi và có giấy phép lái xe hạng A1 trở lên.',
     'Yes. The Honda CUV e: has a maximum output of about 6 kW and a top speed above 50 km/h, so it is classed as an electric motorcycle. Riders must be at least 18 and hold an A1 motorcycle licence or higher.'),
    ('Giá bán lẻ đề xuất là 44.181.818 đ khi mua xe không kèm pin và 63.818.182 đ khi mua kèm 2 pin. Cả hai đã gồm 2 sạc và VAT 8%, chưa gồm phí đăng ký, biển số và bảo hiểm.',
     'The suggested retail price is VND 44,181,818 without batteries and VND 63,818,182 with two batteries. Both include two chargers and 8% VAT. Registration, number plate and insurance are extra.'),
    ('Chưa. Theo Honda Việt Nam, trạm đổi pin hiện chỉ có tại Hà Nội. Khách ở TP.HCM chọn thuê pin sạc tại nhà hoặc mua xe kèm pin.',
     'Not yet. According to Honda Vietnam, battery swap stations are currently available only in Hanoi. In Ho Chi Minh City you can rent the batteries and charge at home, or buy the scooter with batteries.'),
    ('Khoảng 73 km cho một lần sạc đầy hai pin. Sạc từ 0% đến 100% mất khoảng 6 giờ.',
     'About 73 km on a full charge of both batteries. Charging from 0% to 100% takes about 6 hours.'),
    ('Ở TP.HCM có dùng trạm đổi pin cho CUV e: được không?',
     'Can I use battery swap stations in Ho Chi Minh City?'),
    ('Thuê pin Honda CUV e: bao nhiêu một tháng?',
     'How much is battery rental for the Honda CUV e:?'),
    ('Honda CUV e: đi được bao xa, sạc bao lâu?',
     'What is the range and charging time of the Honda CUV e:?'),
    ('Mua Honda CUV e: có trả góp được không?',
     'Can I buy the Honda CUV e: on instalments?'),
    ('Honda CUV e: có cần bằng lái không?',
     'Do I need a licence to ride the Honda CUV e:?'),
    ('Mua Honda CUV e: ở đâu tại TP.HCM?',
     'Where can I buy the Honda CUV e: in Ho Chi Minh City?'),
    ('Giá Honda CUV e: bao nhiêu?',
     'How much is the Honda CUV e:?'),
    ('<span>Honda CUV e: – xe máy điện chính hãng tại HEAD Việt Thái Quân</span>',
     '<span>Honda CUV e: – genuine Honda electric scooter at HEAD Viet Thai Quan</span>'),
    ('<h1>Xe máy điện <span style="white-space:nowrap">Honda CUV e:</span></h1>',
     '<h1><span style="white-space:nowrap">Honda CUV e:</span> electric scooter</h1>'),
    ('Đi khoảng 73 km mỗi lần sạc, 2 pin tháo rời, tốc độ khoảng 80 km/h. Chọn màu để xem xe nha bà con.',
     'About 73 km per charge, two removable batteries and a top speed of about 80 km/h. Choose a colour to see the scooter.'),
    ('Giá xe chưa gồm pin',
     'Price without batteries'),
    ('Giá bán lẻ đề xuất của Honda, đã gồm 2 sạc và VAT 8%, chưa gồm pin, phí đăng ký, biển số và bảo hiểm.',
     'Honda suggested retail price, including two chargers and 8% VAT. Batteries, registration, number plate and insurance are extra.'),
    ('Thuê pin 245.455 đ/tháng hoặc mua xe kèm 2 pin 63.818.182 đ',
     'Rent the batteries for VND 245,455/month, or buy the scooter with two batteries for VND 63,818,182'),
    ('alt="Xe máy điện Honda CUV e: màu Trắng Ngọc Trai"',
     'alt="Honda CUV e: electric scooter in Pearl White"'),
    ('alt="Xe máy điện Honda CUV e: màu Đen Nhám"',
     'alt="Honda CUV e: electric scooter in Matte Black"'),
    ('Đen Nhám',
     'Matte Black'),
    ('So sánh màu sắc Honda CUV e:',
     'Honda CUV e: colours'),
    ('Hai màu cùng thông số và cùng giá. Gọi trước để cửa hàng giữ màu bạn muốn xem.',
     'Both colours have the same specs and price. Call ahead and we will hold the colour you want to see.'),
    ('<span>Chưa gồm pin</span>',
     '<span>Batteries not included</span>'),
    ('aria-label="Bảng thông số Honda CUV e:"',
     'aria-label="Honda CUV e: specifications"'),
    ('Thông số Honda CUV e:',
     'Honda CUV e: specifications'),
    ('Quãng đường</th><td>Khoảng 73 km mỗi lần sạc đầy',
     'Range</th><td>About 73 km per full charge'),
    ('Tốc độ tối đa</th><td>Khoảng 80 km/h',
     'Top speed</th><td>About 80 km/h'),
    ('Công suất</th><td>4,2 kW (tối đa 6,0 kW)',
     'Power</th><td>4.2 kW (6.0 kW maximum)'),
    ('Mô men cực đại</th><td>22 Nm tại 2.300 vòng/phút',
     'Maximum torque</th><td>22 Nm at 2,300 rpm'),
    ('Pin</th><td>2 pin Lithium-ion 50,26 V – 26,1 Ah, tháo rời',
     'Batteries</th><td>2 removable lithium-ion batteries, 50.26 V – 26.1 Ah each'),
    ('Thời gian sạc</th><td>6 giờ từ 0% đến 100%',
     'Charging time</th><td>6 hours from 0% to 100%'),
    ('Khối lượng</th>',
     'Weight</th>'),
    ('Độ cao yên</th>',
     'Seat height</th>'),
    ('Khoảng sáng gầm</th>',
     'Ground clearance</th>'),
    ('Dài x rộng x cao</th><td>1.893 x 664 x 1.101 mm',
     'Length x width x height</th><td>1,893 x 664 x 1,101 mm'),
    ('<strong>Pin tháo rời:</strong> mang lên nhà sạc, có khóa giữ pin khi xe chạy.',
     '<strong>Removable batteries:</strong> charge them at home; they lock in place while you ride.'),
    ('<strong>Màn hình TFT 7 inch:</strong> dễ đọc cả khi trời nắng gắt.',
     '<strong>7-inch TFT display:</strong> easy to read even in bright sunlight.'),
    ('<strong>Khóa thông minh Smart Key:</strong> định vị xe, chống trộm và mở yên từ xa.',
     '<strong>Smart Key:</strong> find your scooter, anti-theft alarm and remote seat opening.'),
    ('<strong>Bảo hành:</strong> xe 3 năm không giới hạn quãng đường, pin mua kèm xe 2 năm.',
     '<strong>Warranty:</strong> 3 years with unlimited mileage; 2 years for batteries bought with the scooter.'),
    ('Thuê pin hay mua xe kèm pin?',
     'Rent the batteries or buy them?'),
    ('Giá theo công bố của Honda Việt Nam, đã gồm VAT 8%. Xe dùng 2 pin.',
     'Prices published by Honda Vietnam, including 8% VAT. The scooter uses two batteries.'),
    ('<th scope="col">Hình thức</th><th scope="col">Giá xe</th><th scope="col">Chi phí pin</th>',
     '<th scope="col">Option</th><th scope="col">Scooter price</th><th scope="col">Battery cost</th>'),
    ('Mua xe, thuê 2 pin',
     'Buy the scooter, rent two batteries'),
    ('Mua xe kèm 2 pin',
     'Buy the scooter with two batteries'),
    ('<strong>44.181.818 đ</strong> (đã gồm 2 sạc)',
     '<strong>VND 44,181,818</strong> (with two chargers)'),
    ('<strong>63.818.182 đ</strong> (đã gồm 2 pin và 2 sạc)',
     '<strong>VND 63,818,182</strong> (with two batteries and two chargers)'),
    ('<strong>245.455 đ/tháng</strong>, đặt cọc 2.000.000 đ',
     '<strong>VND 245,455/month</strong>, VND 2,000,000 deposit'),
    ('Không có phí thuê hằng tháng',
     'No monthly rental fee'),
    ('44.181.818 đ',
     'VND 44,181,818'),
    ('Phí thuê pin thanh toán theo kỳ 1, 3 hoặc 6 tháng. Gói dùng Trạm đổi pin của Honda hiện chỉ áp dụng tại Hà Nội. Gọi <a href="tel:+842877726789"><strong>028 7772 6789</strong></a> để xác nhận giá trước khi đến.',
     'Battery rental is paid every 1, 3 or 6 months. The Honda battery swap plan is currently available only in Hanoi. Call <a href="tel:+84834567001"><strong>083 456 7001</strong></a> to confirm prices before you visit.'),
    ('Để lại thông tin, nhân viên cửa hàng sẽ gọi lại trong giờ làm việc để báo giá lăn bánh, chi phí pin và ưu đãi đang áp dụng cho Honda CUV e:.',
     'Leave your details and our staff will call you back during opening hours with the on-the-road price, battery costs and current offers for the Honda CUV e:.'),
    ('Màu xe</label>',
     'Colour</label>'),
    ('Trả thẳng – thuê pin',
     'Pay in full – rent batteries'),
    ('Trả thẳng – mua kèm pin',
     'Pay in full – buy with batteries'),
    ('Câu hỏi thường gặp về Honda CUV e:',
     'Honda CUV e: frequently asked questions'),
] + LANDING_DIEN,
"xe-dien/uc3/index.html": [
    ('<title>Xe máy điện Honda UC3 – Giá, màu sắc | HEAD Việt Thái Quân</title>',
     '<title>Honda UC3 Electric Scooter – Price &amp; Colours | HEAD Viet Thai Quan</title>'),
    ('Honda UC3 đi khoảng 120 km mỗi lần sạc, tốc độ tối đa 82 km/h. 2 phiên bản, 3 màu, giá kích cầu từ 56,5 triệu đã gồm pin. Nhận báo giá tại TP.HCM.',
     'Honda UC3 with about 120 km per charge and a top speed of 82 km/h. 2 editions, 3 colours, promotional price from VND 56.5M including battery. Ho Chi Minh City.'),
    ('content="Xe máy điện Honda UC3 – 2 phiên bản, 3 màu"',
     'content="Honda UC3 electric scooter – 2 editions, 3 colours"'),
    ('<meta property="og:url" content="https://headvietthaiquan.vn/xe-dien/uc3/">',
     '<meta property="og:url" content="https://headvietthaiquan.vn/en/honda-uc3/">'),
    ('"url": "https://headvietthaiquan.vn/xe-dien/uc3/"',
     '"url": "https://headvietthaiquan.vn/en/honda-uc3/"'),
    ('"item": "https://headvietthaiquan.vn/xe-dien/uc3/"',
     '"item": "https://headvietthaiquan.vn/en/honda-uc3/"'),
    ('<span>Honda UC3 – xe máy điện chính hãng tại HEAD Việt Thái Quân</span>',
     '<span>Honda UC3 – genuine Honda electric scooter at HEAD Viet Thai Quan</span>'),
    ('<h1>Xe máy điện <span style="white-space:nowrap">Honda UC3</span></h1>',
     '<h1><span style="white-space:nowrap">Honda UC3</span> electric scooter</h1>'),
    ('So sánh màu sắc Honda UC3',
     'Honda UC3 colours'),
    ('aria-label="Bảng thông số Honda UC3"',
     'aria-label="Honda UC3 specifications"'),
    ('Thông số Honda UC3',
     'Honda UC3 specifications'),
    ('Câu hỏi thường gặp về Honda UC3',
     'Honda UC3: frequently asked questions'),
    ('Giá kích cầu của Honda Việt Nam là 56.545.455 đ cho phiên bản Tiêu Chuẩn và 57.920.000 đ cho phiên bản Đặc Biệt, đã gồm pin và VAT 8%, chưa gồm phí đăng ký, biển số và bảo hiểm.',
     'The promotional price from Honda Vietnam is VND 56,545,455 for the Standard edition and VND 57,920,000 for the Special edition. Both include the battery and 8% VAT. Registration, number plate and insurance are extra.'),
    ('Có. Honda UC3 có công suất tối đa khoảng 6 kW và tốc độ tối đa trên 50 km/h, thuộc nhóm xe mô tô điện. Người lái cần đủ 18 tuổi và có giấy phép lái xe hạng A1 trở lên.',
     'Yes. The Honda UC3 has a maximum output of about 6 kW and a top speed above 50 km/h, so it is classed as an electric motorcycle. Riders must be at least 18 and hold an A1 motorcycle licence or higher.'),
    ('Không. Pin LFP gắn cố định dưới sàn xe, bạn cắm sạc trực tiếp vào cổng sạc phía trước xe. Nếu cần pin tháo rời, bạn xem Honda CUV e: hoặc ICON e:.',
     'No. The LFP battery is fixed under the floorboard and you charge it through the port at the front of the scooter. If you need a removable battery, see the Honda CUV e: or ICON e:.'),
    ('Khoảng 120 km cho một lần sạc đầy. Sạc từ 0% đến 100% mất 4 giờ, từ 20% đến 80% mất 2 giờ với bộ sạc 1.200 W.',
     'About 120 km on a full charge. Charging takes 4 hours from 0% to 100%, or 2 hours from 20% to 80%, with the 1,200 W charger.'),
    ('Honda UC3 đi được bao xa, sạc bao lâu?',
     'What is the range and charging time of the Honda UC3?'),
    ('Pin Honda UC3 có tháo rời được không?',
     'Can I remove the Honda UC3 battery?'),
    ('Mua Honda UC3 có trả góp được không?',
     'Can I buy the Honda UC3 on instalments?'),
    ('Honda UC3 có cần bằng lái không?',
     'Do I need a licence to ride the Honda UC3?'),
    ('Mua Honda UC3 ở đâu tại TP.HCM?',
     'Where can I buy the Honda UC3 in Ho Chi Minh City?'),
    ('Giá Honda UC3 bao nhiêu?',
     'How much is the Honda UC3?'),
    ('phiên bản Đặc Biệt màu Đen Thiên Thạch',
     'Special edition in Meteorite Black'),
    ('phiên bản Tiêu Chuẩn màu Xanh Ngọc Trai Tahiti',
     'Standard edition in Tahitian Pearl Blue'),
    ('phiên bản Tiêu Chuẩn màu Trắng Ngọc Trai',
     'Standard edition in Pearl White'),
    ('alt="Xe máy điện Honda UC3',
     'alt="Honda UC3 electric scooter,'),
    ('Đi khoảng 120 km mỗi lần sạc, tốc độ tối đa 82 km/h. Chọn màu để xem xe theo từng phiên bản nha bà con.',
     'About 120 km per charge and a top speed of 82 km/h. Choose a colour to see each edition.'),
    ('Giá kích cầu của Honda Việt Nam, đã gồm pin và VAT 8%, chưa gồm phí đăng ký, biển số và bảo hiểm. Chương trình áp dụng đến khi Honda có thông báo mới.',
     'Honda Vietnam promotional price, including the battery and 8% VAT. Registration, number plate and insurance are extra. The promotion runs until further notice from Honda.'),
    ('Hai phiên bản cùng thông số, khác nhau ở màu và giá. Gọi trước để cửa hàng giữ màu bạn muốn xem.',
     'Both editions have the same specs; only the colours and prices differ. Call ahead and we will hold the colour you want to see.'),
    ('<th scope="col">Phiên bản</th><th scope="col">Giá bán lẻ đề xuất</th><th scope="col">Giá kích cầu</th>',
     '<th scope="col">Edition</th><th scope="col">Suggested retail price</th><th scope="col">Promotional price</th>'),
    ('<th scope="row">Đặc Biệt</th>',
     '<th scope="row">Special</th>'),
    ('<th scope="row">Tiêu Chuẩn</th>',
     '<th scope="row">Standard</th>'),
    ('Phiên bản &amp; màu</label>',
     'Edition &amp; colour</label>'),
    ('Phiên bản Đặc Biệt',
     'Special edition'),
    ('Phiên bản Tiêu Chuẩn',
     'Standard edition'),
    ('Đặc Biệt – ',
     'Special – '),
    ('Tiêu Chuẩn – ',
     'Standard – '),
    ('Đen Thiên Thạch',
     'Meteorite Black'),
    ('Xanh Ngọc Trai Tahiti',
     'Tahitian Pearl Blue'),
    ('79.920.000 đ',
     'VND 79,920,000'),
    ('78.545.455 đ',
     'VND 78,545,455'),
    ('57.920.000 đ',
     'VND 57,920,000'),
    ('56.545.455 đ',
     'VND 56,545,455'),
    ('>79.920.000<',
     '>79,920,000<'),
    ('>78.545.455<',
     '>78,545,455<'),
    ('Quãng đường</th><td>Khoảng 120 km mỗi lần sạc đầy',
     'Range</th><td>About 120 km per full charge'),
    ('Tốc độ tối đa</th>',
     'Top speed</th>'),
    ('Công suất tối đa</th><td>Khoảng 6,0 kW',
     'Maximum power</th><td>About 6.0 kW'),
    ('Pin</th><td>LFP 3,174 kWh, cố định dưới sàn xe, chống nước IP67',
     'Battery</th><td>3.174 kWh LFP, fixed under the floorboard, IP67 water resistance'),
    ('Thời gian sạc</th><td>4 giờ từ 0% đến 100%, 2 giờ từ 20% đến 80% (sạc 1.200 W)',
     'Charging time</th><td>4 hours from 0% to 100%, 2 hours from 20% to 80% (1,200 W charger)'),
    ('Tiêu hao năng lượng</th>',
     'Energy use</th>'),
    ('Dung tích cốp</th><td>26 lít',
     'Under-seat storage</th><td>26 litres'),
    ('Màn hình</th><td>TFT 5 inch',
     'Display</th><td>5-inch TFT'),
    ('Phanh</th><td>Phanh kết hợp CBS, có phanh tái sinh',
     'Brakes</th><td>Combined Braking System (CBS) with regenerative braking'),
    ('<strong>Tăng tốc 0–20 m:</strong> tương đương xe xăng 160cc, theo công bố của Honda.',
     '<strong>0–20 m acceleration:</strong> on a par with a 160cc petrol scooter, according to Honda.'),
    ('<strong>Khóa thông minh Smart Key:</strong> định vị xe, chống trộm và mở nắp cổng sạc.',
     '<strong>Smart Key:</strong> find your scooter, anti-theft alarm and charging port opening.'),
    ('<strong>Hộc đồ phía trước:</strong> có cổng sạc USB loại C.',
     '<strong>Front storage:</strong> with a USB-C charging port.'),
    ('<strong>Bảo hành:</strong> xe 3 năm không giới hạn quãng đường, pin 2 năm.',
     '<strong>Warranty:</strong> 3 years with unlimited mileage; 2 years for the battery.'),
    ('Giá Honda UC3</h2>',
     'Honda UC3 price</h2>'),
    ('Giá theo công bố của Honda Việt Nam, đã gồm pin và VAT 8%.',
     'Prices published by Honda Vietnam, including the battery and 8% VAT.'),
    ('Giá kích cầu áp dụng đến khi Honda Việt Nam có thông báo mới. Gọi <a href="tel:+842877726789"><strong>028 7772 6789</strong></a> để xác nhận giá trước khi đến.',
     'The promotional price applies until further notice from Honda Vietnam. Call <a href="tel:+84834567001"><strong>083 456 7001</strong></a> to confirm prices before you visit.'),
    ('Để lại thông tin, nhân viên cửa hàng sẽ gọi lại trong giờ làm việc để báo giá lăn bánh và ưu đãi đang áp dụng cho Honda UC3.',
     'Leave your details and our staff will call you back during opening hours with the on-the-road price and current offers for the Honda UC3.'),
    ('<option>Trả thẳng</option>',
     '<option>Pay in full</option>'),
] + LANDING_DIEN,
}

VI_CHARS = re.compile(r"[ăâđêôơưĂÂĐÊÔƠƯ\u0300-\u036f"
                      r"àáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ"
                      r"ÀÁẢÃẠẰẮẲẴẶẦẤẨẪẬÈÉẺẼẸỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌỒỐỔỖỘỜỚỞỠỢÙÚỦŨỤỪỨỬỮỰỲÝỶỸỴ]")
# Chuỗi tiếng Việt được phép giữ (tên riêng, tên chương trình)
ALLOWED_VI = ["Tết cùng Honda – Rinh lộc bao la", "Công ty TNHH Việt Thái Quân", "VIET THAI QUAN CO.,LTD",
              "Xe Máy HEAD Việt Thái Quân", "Nguyễn Duy Trinh", "Thành phố Hồ Chí Minh", "Tiếng Việt", "Xem trang này bằng tiếng Việt",
              "111+Nguy%E1%BB%85n", "Vi%E1%BB%87t+Th%C3%A1i+Qu%C3%A2n", "%C4%90%C3%B4ng+H%C3%B2a", "B%C3%ACnh+Tr%C6%B0ng",
              # Nội dung email gửi cho nhân viên cửa hàng: giữ tiếng Việt
              "Đăng ký tư vấn", "Xe quan tâm: ", "Họ và tên: ", "Số điện thoại: ", "Phiên bản & màu: ", "Hình thức mua: ", "Chi nhánh: ", "Ghi chú: ", "(không có)"]


def build(vi_file):
    src = (ROOT / vi_file).read_text(encoding="utf-8")
    out = src
    errors = []
    # Footer chung: thay nguyên khối bằng bản tiếng Anh (nguồn: tools/footer.html / footer-en.html)
    if FOOTER_VI not in out:
        errors.append("footer khác tools/footer.html – chạy python3 tools/build-footer.py trước")
    out = out.replace(FOOTER_VI, FOOTER_EN)
    # Khối "Tin tức mới" trên trang chủ sinh tự động theo bài mới nhất -> bản EN thay bằng khối gọn,
    # dẫn sang mục tin tức qua Google Translate (không phải cập nhật bảng dịch mỗi lần đăng bài)
    out = re.sub(r'<h2 class="sec">Tin tức mới</h2>.*?<!-- BAI-VIET-TRANG-CHU:END -->\s*</div>\s*<div class="mt-3"><a class="btn btn-red" href="/tin-tuc/">Xem tất cả tin tức</a></div>',
                 '<h2 class="sec">Latest news</h2>\n    <p class="sec-sub">New Honda models, riding and maintenance tips, and community activities from our stores. Our news is published in Vietnamese; open it with automatic English translation.</p>\n'
                 '    <div class="mt-2"><a class="btn btn-red" href="%s">Read our news in English</a></div>' % GT.format(path="/tin-tuc/"),
                 out, flags=re.S)
    xang = vi_file in dich_xe_xang.TRANG
    if xang:
        out = dich_xe_xang.dich(out, vi_file)
    rieng = [] if xang else PER_PAGE[vi_file]
    for old, new in rieng + (LANDING_DIEN if xang else []) + COMMON:   # riêng trước, chung sau (chuỗi dài trước)
        if old not in out:
            # Chuỗi chung có thể không có ở mọi trang; chuỗi riêng thì bắt buộc
            if (old, new) in rieng:
                errors.append(f"không tìm thấy: {old[:80]}")
            continue
        out = out.replace(old, new)
    for f, vp in VI_PATH.items():
        out = out.replace('href="%s"' % GT.format(path=vp), 'href="%s"' % EN_PATH[f])
        if vp != "/":
            out = out.replace('href="%s"' % vp, 'href="%s"' % EN_PATH[f])
    # link nội bộ còn lại (tin tức, dịch vụ...) chưa có bản tiếng Anh: mở qua Google Translate
    out = re.sub(r'href="(/(?:xe-may|tin-tuc|dich-vu|khuyen-mai|xe-da-qua-su-dung)/[^"#]*)(#[^"]*)?"',
                 lambda m: 'href="%s"' % GT.format(path=m[1]), out)
    vi_path, en_path = VI_PATH[vi_file], EN_PATH[vi_file]
    # canonical + hreflang (bỏ hreflang có sẵn ở trang tiếng Việt để không bị lặp)
    out = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n', '', out)
    out = out.replace(f'<link rel="canonical" href="{DOMAIN}{vi_path}">',
                      f'<link rel="canonical" href="{DOMAIN}{en_path}">\n'
                      f'<link rel="alternate" hreflang="en" href="{DOMAIN}{en_path}">\n'
                      f'<link rel="alternate" hreflang="vi" href="{DOMAIN}{vi_path}">\n'
                      f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{vi_path}">')
    # Nút ngôn ngữ: English -> Tiếng Việt (quay về trang gốc)
    out, n = re.subn(r'<a class="lang" href="[^"]*" lang="en" hreflang="en" title="Read this website in English"(?: rel="nofollow")?>',
                     f'<a class="lang" href="{vi_path}" lang="vi" hreflang="vi" title="Xem trang này bằng tiếng Việt">', out)
    if n != 1: errors.append("không tìm thấy nút ngôn ngữ")
    out = out.replace(GLOBE + 'English</a>', GLOBE + 'Tiếng Việt</a>')
    # Kiểm tra sót tiếng Việt (bỏ qua các tên riêng cho phép)
    # bỏ qua chú thích trong mã (khách không thấy)
    chk = re.sub(r"/\*.*?\*/|<!--.*?-->|(?m:(?<=\s)// .*$)", lambda m: "\n" * m[0].count("\n"), out, flags=re.S)
    for a in ALLOWED_VI: chk = chk.replace(a, "")
    for i, line in enumerate(chk.splitlines(), 1):
        if VI_CHARS.search(line):
            errors.append(f"dòng {i} còn tiếng Việt: {line.strip()[:110]}")
    return out, errors


def main():
    ok = True
    for vi_file, en_file in PAGES.items():
        out, errors = build(vi_file)
        if errors:
            ok = False
            print(f"[{vi_file}] LỖI:\n  - " + "\n  - ".join(errors))
            continue
        dest = ROOT / en_file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out, encoding="utf-8")
        print(f"✔ {en_file}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
