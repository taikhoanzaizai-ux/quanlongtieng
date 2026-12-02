# Quân Auto Lồng Tiếng 3.1.4

## Bản 3.1.4 · cập nhật từ GitHub

Mở bằng EXE 3.1.4 trở lên. Bấm **Cập nhật** ở thanh trên cùng để kiểm tra bản phát hành Windows. Lưu dự án trước khi xác nhận. Phần mềm tải và kiểm tra SHA-256 trong khi cửa sổ vẫn mở. Khi cài, ứng dụng tự đóng và mở lại. Các thư mục dữ liệu, model, tệp xuất và môi trường Python nằm ngoài gói cập nhật.

Lần nâng từ 3.1.3 cần dùng gói Windows mới từ Releases và chép đè các tệp chương trình khi ứng dụng đã đóng.



## Bản 3.1.3 · âm lượng, vùng xuất và phím tắt timeline

Chọn clip ở Giọng / Nhạc (hoặc video có tiếng), bấm **🔊 Âm lượng** trên thanh công cụ timeline. Kéo thanh hoặc nhập 0–200%; có nút −10%, +10%, tắt tiếng 0%, khôi phục 100%. Bấm Áp dụng để nghe khi phát và dùng mức đó khi xuất. Quét chọn nhiều clip để đặt cùng mức; clip không chọn, chữ và phụ đề giữ nguyên. Ctrl+Z hoàn tác cả nhóm. Âm lượng cũng được giữ khi lưu/mở dự án. Có thể tiếp tục chỉnh từng clip tại Thuộc tính → Âm lượng (%).

Vùng xuất: bấm **↔ Vùng xuất**, bật Chỉ xuất vùng đã chọn và nhập Bắt đầu/Kết thúc theo giây; hoặc đặt vạch phát rồi bấm **I** để lấy đầu, **O** để lấy cuối. Kéo hai tay nắm I/O trên thước timeline để điều chỉnh. Xuất MP4/WebM chỉ lấy đoạn đó, cùng hình/giọng/nhạc/phụ đề đúng mốc; không xóa hay dời các clip. Chọn Xuất toàn bộ để bỏ giới hạn. Vùng xuất giữ khi lưu dự án.

Phím tắt: **G** mở âm lượng, **Q** bỏ phần đầu của clip đang chọn đến vạch phát, **E** bỏ phần đuôi sau vạch phát. Chỉ cắt video/giọng/nhạc/ảnh đang chọn; giữ nguồn, tốc độ và hiệu ứng, dùng chế độ nhường chỗ/nam châm hiện tại. Ctrl+Z hoàn tác. Cần đặt vạch phát trong clip, cách mép ít nhất 0.05 giây. Các phím không chạy khi gõ chữ/số, mở hộp thoại hoặc đang xuất.

EXE Windows x64 đã biên dịch lại; chưa chạy trực tiếp trên Windows.

## Bản 3.1.2 · thả video HEVC vào phần mềm và dùng ngay

- Mở **Quân Auto Lồng Tiếng.exe**, kéo tệp gốc vào Nguồn video hoặc dùng Nhập tệp / + Video / + Layer video. Video HEVC trong MP4/MOV/MKV được bộ xử lý trên máy tự chuyển sang H.264/AAC để giao diện xem trước, tua, cắt, lồng tiếng và xuất. Không cần chuyển tệp bên ngoài hay gửi cho người khác giải mã.
- Có bảng tiến độ riêng: đưa tệp vào bộ xử lý → chuẩn hóa theo phần trăm → kiểm tra đọc được hình → đưa vào timeline. Giữ cửa sổ mở, chờ hoàn tất. HEVC 1080p dài 2–3 phút có thể mất vài phút tùy máy.
- Nếu kiểm tra hình chưa đạt, tự thử lại một lần với chế độ tương thích đầy đủ. Nếu vẫn lỗi, báo và giữ dự án đang mở; không nhập clip đen. Chọn lại cùng tệp vẫn được.
- Tệp gốc được giữ. Bản tương thích nằm trong thư mục `data` của phần mềm, có thể lớn hơn nguồn HEVC. Video cũ đã có trên timeline vẫn dùng nút Sửa video đen / chuẩn hóa, giữ các mốc cắt và hiệu ứng.
- Chức năng này cần bản Windows chạy bộ xử lý trên máy. Demo web không tự chuyển HEVC khi trình duyệt thiếu codec. Không bảo đảm đọc mọi tệp hỏng/mã hóa hoặc mọi định dạng video.
- Đã thử chức năng chuyển đổi trên tệp người dùng gửi: HEVC Main + HE-AACv2, 1080×1920, 4.492 khung hình, 149,73 giây; kết quả H.264 + AAC-LC giữ số khung hình và kích thước, giải mã toàn bộ không lỗi. Bản 3.1.2 bổ sung tiến độ và kiểm tra hình/tự thử lại, có kiểm tra chuyển HEVC thật và lỗi giải mã giả lập. Chưa chạy EXE trực tiếp trên Windows; kiểm tra giao diện lần này bị giới hạn do kết nối trình duyệt hết thời gian chờ.
- Cập nhật: lưu dự án, đóng bản cũ, chép nội dung gói mới vào thư mục cũ; giữ `.venv`, `models`, `data`, `exports`, rồi mở EXE.

## Bản 3.1.1 · link Douyin và sửa video đen

- Dán link video Douyin, link tài khoản có `modal_id`, hoặc toàn bộ đoạn Chia sẻ. Phần mềm lấy đúng mã video trước khi tải; link tài khoản không có mã sẽ yêu cầu lấy link từng video.
- Nếu Douyin yêu cầu cookies mới, dùng **Cookies Douyin (nếu trang yêu cầu)** để nhập `cookies.txt` dạng Netscape của chính bạn. Chỉ giữ cookie tên miền Douyin cho lần tải kế tiếp; không đưa vào dự án. Douyin vẫn có thể từ chối tải. Kiểm tra thực tế link đã nhận đúng nhưng trang yêu cầu cookies; chưa xác nhận tải thành công khi thiếu cookies.
- Bản Windows kiểm tra video nhập vào, tạo bản MP4 H.264 8-bit/AAC với faststart và ảnh xem trước. HEVC, định dạng điểm ảnh không tương thích được chuyển đổi; tệp nguồn được giữ nguyên. Tệp hỏng hoặc HTML giả MP4 được báo lỗi trước khi thay dự án đang mở.
- Video cũ bị đen: trong **Tệp trong dự án**, bấm **Sửa video đen / chuẩn hóa**. Giữ các mốc cắt, tốc độ, hiệu ứng và vị trí clip. Nếu nguồn mất, liên kết lại tệp trước. Demo web chỉ đọc định dạng trình duyệt hỗ trợ; chuyển đổi cần bản Windows.
- Kiểm tra: 117 kiểm tra Python và 23 bộ JavaScript đạt, gồm chuyển video HEVC 10-bit thật sang H.264 8-bit, tạo ảnh xem trước, giữ nguồn và giữ dự án khi nhập lỗi. EXE Windows x64 đã biên dịch lại; chưa chạy trực tiếp trên Windows. Chưa có tệp video gốc của người dùng để xác nhận nguyên nhân cụ thể của màn hình đen.
- Cập nhật: lưu dự án, đóng bản cũ, chép nội dung gói mới vào thư mục cũ, giữ `.venv`, `models`, `data`, `exports`, rồi mở **Quân Auto Lồng Tiếng.exe**.

## Bản 3.1.0 · tách chữ, nhiều màu trong một câu và tốc độ clip

1. **Thư viện & công cụ → Phụ đề → Nội dung phụ đề**: đặt con trỏ giữa câu, bấm **Tách nội dung tại con trỏ**. Tạo hai câu với mốc nối tiếp, chia theo tỷ lệ số ký tự; giữ người nói và chia các đoạn màu. Lời gốc khác bản dịch cũng được chia theo tỷ lệ, chưa có căn từng từ bằng âm thanh: cần kiểm tra thời gian/ngữ nghĩa trước khi tạo voice. Ctrl+Z khôi phục cả câu.
2. **Thuộc tính clip → Nội dung chữ đang chọn**: bôi đen chữ trong ô nội dung, chọn **Màu phần bôi đen**, bấm **Tô màu phần đã chọn**. Có thể tô nhiều lần nhiều màu trong cùng một câu/layer chữ. Xem ngay mẫu nhiều màu phía dưới và trên video. Xóa màu phần chọn hoặc mọi màu riêng nếu cần. Các offset dùng ký tự Unicode; thêm/xóa chữ sẽ dịch các vùng màu còn lại theo nội dung. Màu riêng giữ khi lưu dự án/xuất MP4/WebM; SRT thông thường xuất văn bản thuần.
3. **Áp dụng vị trí & kiểu chữ cho mọi phụ đề** trong bảng đang chọn: dùng vị trí X/Y, cỡ và màu cơ bản của chữ đang chọn cho tất cả câu; giữ màu từng chữ riêng của mỗi câu. Phông/viền/nền/hiệu ứng đang chọn ở tab Phụ đề vốn là thiết lập chung. Nút **Áp dụng kiểu chữ & hiệu ứng cho tất cả phụ đề** cùng **Đồng bộ cả vị trí chữ** vẫn dùng được ở bảng kiểu chữ nâng cao.
4. Quét chọn qua cả **Video, Giọng, Nhạc, Phụ đề**. Kéo từ vùng trống hoặc bật **Chọn nhiều · kéo quét** để bắt đầu trên thân clip. Ctrl chọn thêm, Shift chọn dải cùng track, Ctrl+A chọn tất cả; Delete xóa nhóm, Ctrl+Z hoàn tác. Tắt Chọn nhiều khi muốn kéo/cắt hoặc kéo tốc độ một clip.
5. Chọn video/giọng/nhạc, bấm **Tốc độ** (hoặc nhấp đúp clip) để nhập **0.1×–8×**. **0.5×** chậm một nửa, **2×** nhanh gấp đôi. Bật **Kéo mép đổi tốc độ**, kéo hai mép: giữ nguyên đoạn tệp nguồn và thay tốc độ/độ dài timeline. Tắt chế độ này để cắt nguồn như trước. Nam châm/nhường chỗ vẫn áp dụng; clip khác trên cùng track dịch để không đè nhau. Âm thanh đổi tốc độ giữ cao độ. Phụ đề/track khác giữ mốc riêng: căn lại hoặc dùng Auto sub timeline sau khi thay tốc độ.

Kiểm tra 3.1: 110 kiểm tra Python và 22 bộ JavaScript đạt. MP4 thật có nhiều màu trong một câu; video/âm thanh 0.5× và 2× đúng độ dài/màu cảnh, có khoảng trễ và giữ tần số giọng. Trên trình duyệt đã thử tô nhiều phần chữ, tách câu, đồng bộ vị trí, quét qua cả bốn track, nhập/kéo tốc độ, lưu/mở JSON giữ màu và tốc độ. EXE đã biên dịch lại Windows x64 với icon; chưa chạy trực tiếp trên Windows.

## Bản 3.0.2 · chọn nhiều clip, lấy lời gốc và đồng bộ kiểu chữ

- Kéo từ vùng trống của track để quét nhiều clip, kể cả qua nhiều track. Bật **Chọn nhiều · kéo quét** nếu muốn bắt đầu quét ngay trên thân clip; tắt để kéo/cắt clip bình thường.
- Vùng quét áp dụng cho video, ảnh, layer chữ, giọng, nhạc và phụ đề. Ctrl + bấm để thêm/bỏ từng clip; Shift + bấm để chọn dải trên cùng track.
- **Chọn tất cả clip / Ctrl+A** chọn toàn bộ timeline. **Chọn tất cả cảnh** chỉ chọn video/ảnh để đảo cảnh như trước.
- Bấm **Xóa N clip đã chọn** hoặc phím Delete/Backspace để xóa cả nhóm một lần. Ctrl+Z khôi phục cả nhóm. Chỉ xóa clip trên timeline, giữ tệp nguồn trong thư viện.
- Bật Nam châm: clip còn lại trên các track bị xóa nối sát. Tắt Nam châm nếu muốn giữ nguyên thời gian của clip còn lại. **Xóa & dồn track** dồn theo các khoảng clip đã xóa, chỉ trên track tương ứng. Phụ đề không được chọn vẫn giữ mốc gốc.
- Viết kịch bản → **Lấy phụ đề từ lời gốc** lấy nội dung lời gốc từng câu đã nhận diện (giữ thời gian/nhân vật), kể cả phụ đề hiện tại đang là bản dịch. Chỉ đưa nội dung vào ô nguồn kịch bản, không thay phụ đề trên timeline và không gọi API. Nếu thiếu lời gốc của câu đã dịch, phần mềm báo để nhận diện/nhập SRT gốc thay vì lấy nhầm bản dịch.
- Phụ đề → Kiểu chữ & hiệu ứng nâng cao → **Áp dụng kiểu chữ & hiệu ứng cho tất cả phụ đề**: đồng bộ phông/màu/cỡ chữ/viền/nền và hiệu ứng đang chọn, kể cả câu có màu/cỡ riêng. Mặc định giữ vị trí từng câu; bật **Đồng bộ cả vị trí chữ** để dùng vị trí chung. Giữ nội dung, lời gốc, người nói và thời gian; Ctrl+Z khôi phục thiết lập riêng trước khi áp dụng. Các thiết lập chung đã đổi trước lúc bấm nút vẫn là thiết lập chung hiện tại.
- Auto random vẫn chỉ đảo video/ảnh đã chọn; giọng, nhạc, chữ và sub trong vùng chọn không bị đảo. Copy/Nhân đôi/chỉnh thuộc tính vẫn áp dụng clip đang hoạt động.
- 21 bộ JavaScript đạt, gồm kiểm tra lấy lời gốc và đồng bộ kiểu chữ giữ metadata. Đã kiểm tra quét/xóa nhiều cảnh và phụ đề, xóa bằng phím, Chọn tất cả và hoàn tác trên trình duyệt; kiểm tra thuật toán xóa nhóm nhiều track, index sub và không dồn gấp đôi khi clip đã xóa chồng thời gian.

## Bản 3.0.1 · sửa cài model dịch trên Windows

- Sửa lỗi “Đường dẫn model không an toàn”: tên tệp trong ZIP dùng `/`, được kiểm tra trước khi đổi sang đường dẫn Windows. Model có thư mục con hợp lệ giải nén được; đường dẫn vượt thư mục/ổ đĩa vẫn bị chặn.
- Sửa lỗi truyền tham số tạo tiến trình vào cấu hình stdout ở bộ mở EXE trên Windows. Tiến trình nền vẫn ẩn CMD và giữ log.
- Log bản cũ có “forrtl: error (200) ... window-CLOSE event” khi cửa sổ lệnh bị đóng. Dùng EXE mới để mở; đóng cửa sổ tiến trình EXE sẽ dừng bộ xử lý.
- Cập nhật: đóng bản đang chạy (lưu dự án trước), chép toàn bộ nội dung gói mới vào cùng thư mục cũ, giữ `.venv`, `models`, `data`, `exports`, rồi mở **Quân Auto Lồng Tiếng.exe**. Lần đầu sau sửa, bộ mở sẽ thử chuẩn bị model dịch còn thiếu; không cần xóa toàn bộ dữ liệu/model.
- Sau khi giao diện mở, vào Nguồn video → Kiểm tra / chuẩn bị bộ dịch trên máy. Nếu model cũ chưa giải nén thành công, cần Internet để tải lại gói đó. Các model cài hoàn tất vẫn được dùng lại.
- 108 kiểm tra Python đạt. Kiểm tra hồi quy có giải nén model giả lập trong thư mục tiếng Việt, kiểm tra dùng lại cache, từ chối đường dẫn nguy hiểm và khởi động với tham số ẩn tiến trình Windows. Chưa chạy trực tiếp EXE trên Windows.

## Bản 3.0 · mở bằng icon và sửa chữ trên khung hình

Giải nén đầy đủ, nhấp đúp **Quân Auto Lồng Tiếng.exe** (icon Q). Đây là EXE Windows x64 thực, có icon và cửa sổ tiến trình; không mở CMD. Khi sẵn sàng, phần dựng video mở bằng cửa sổ ứng dụng Edge/Chrome. Có thể tạo shortcut EXE trên Desktop. Không tách riêng EXE ra khỏi thư mục phần mềm.

- Nhấp đúng chữ trên video để chọn; bảng **Sửa nhanh phụ đề đã chọn / layer chữ** tự hiện, sửa nội dung ngay tại đó.
- Giữ và kéo chữ đến vị trí mong muốn. Chỉ câu/layer đang chọn đổi vị trí; các câu khác giữ thiết lập riêng. Có thể nhập tọa độ X/Y hoặc Đặt giữa khung.
- Chọn màu bất kỳ bằng bảng màu hoặc mã HEX. Nội dung, màu, vị trí riêng được lưu trong JSON dự án, áp dụng cho preview, WebM và MP4. Giữ nguyên mốc thời gian và lời gốc.
- Ctrl+Z hoàn tác khi không nhập chữ. Sửa nội dung lời dịch làm mất hiệu lực bản voice cũ; tạo lại voice nếu muốn âm thanh nói theo nội dung mới.
- Khi cập nhật, đóng bản cũ, chép toàn bộ bản mới vào thư mục phần mềm, giữ `.venv`, `models`, `data`, `exports`. Thư viện/model tiếp tục nằm cạnh thư mục giải nén.

Kiểm tra 3.0: 105 bài Python và 18 bộ JavaScript đạt, gồm MP4 thật kiểm tra vị trí/màu riêng từng câu và tài nguyên icon/Windows GUI trong EXE. Đã thử nhấp chữ, sửa trực tiếp, đổi màu và kéo trên giao diện web. Chưa chạy EXE trực tiếp trên máy Windows; lần đầu vẫn cần Python 3.11/3.12 x64 và Internet để chuẩn bị thư viện/model.

## Bắt đầu nhanh

1. Giải nén toàn bộ vào thư mục bạn muốn dùng, đóng phiên tool cũ rồi mở **Quân Auto Lồng Tiếng.exe**. Dùng lại Python 3.11/3.12 x64 đã có; không cần chạy file cài người nói riêng.
2. Lần đầu cần Internet. File chính tự cài các gói Python còn thiếu và chuẩn bị model phân biệt người nói, phân loại giọng Nam/Nữ, dịch Anh → Việt. Có log tiến trình tải MB; tải lần đầu có thể mất vài phút. Model lưu trong `models` cạnh tool; lần sau dùng cache.
3. Thêm video có lời nói. Chọn **Ngôn ngữ gốc: Tự động nhận diện** hoặc **Tiếng Anh**, **Dịch sang: Tiếng Việt**, **Bộ dịch: Tự động · Anh → Việt trên máy**, rồi bấm **Nhận diện & dịch video**.
4. Mở **Bảng lời gốc & bản dịch**: bên trái giữ tiếng Anh, bên phải là tiếng Việt. Sửa bản dịch bên phải sẽ cập nhật nội dung phụ đề/lồng tiếng. Khi sửa lời gốc, bấm **Dịch toàn bộ** để tạo bản dịch mới; không dịch đè vào lời gốc.
5. Muốn nhiều giọng: vào **Dịch & giọng**, chọn các giọng thay thế trong nhóm Nam/Nữ, bật **Tự tạo giọng và chèn timeline sau khi nhận diện** nếu muốn chạy liền. Bấm **Nhận diện người nói & lời thoại**. Có thể sửa tên/nhãn người nói và chọn giọng riêng trước khi tạo.
6. Xuất **MP4** hoặc WebM và chọn thư mục lưu. MP4 cần chờ bộ xử lý; nút hủy hiện chỉ áp dụng WebM.

**Không cần HF token cho bộ nhận diện người nói mặc định mới.** Bản 2.3 dùng sherpa-onnx + model phân đoạn/embedding được nhà phát hành cung cấp công khai; không còn phụ thuộc cài pyannote riêng. File Cài Nhận Diện Người Nói.cmd cũ chỉ mở lại file chính để tương thích. Không cần xóa thư mục model hay .venv-speakers cũ.

Bản web chỉ xem thử giao diện, bảng song ngữ và dựng video trong trình duyệt. Dịch bằng model local, nhận diện người nói và MP4 phải chạy bản phần mềm trên máy Windows. Nếu mất mạng ở lần đầu và model chưa tải đủ, giao diện vẫn mở, báo trạng thái; dùng **Chuẩn bị / tải lại model còn thiếu** hoặc mở lại file chính khi có Internet.

Trình biên tập video tiếng Việt, giao diện sáng có thể đổi màu, xem trước trên web và bộ xử lý AI/FFmpeg chạy tại máy Windows.

## Mở như phần mềm và lưu cạnh thư mục giải nén (2.0)

Giải nén gói `Quan-Auto-Long-Tieng-Windows.zip`, mở thư mục **Quân Auto Lồng Tiếng** rồi nhấp đúp **Quân Auto Lồng Tiếng.exe**. File BAT_DAU cũ đã được thay tên trong gói mới. Có thể dùng Send to → Desktop để tạo shortcut đến file này; dữ liệu vẫn nằm cạnh file gốc.

Ví dụ giải nén ở `D:\CongCu\Quân Auto Lồng Tiếng`, chương trình tạo bên trong đó:

- `.venv`: thư viện Python riêng, tạo từ Python 3.11/3.12 x64 đã có trên máy. Không tự cài Python hệ thống vào ổ C.
- `models`: Whisper, Hugging Face/VieNeu, Torch và model Ollama do công cụ hỗ trợ tải.
- `runtime`: cache pip, tệp tạm, cache thư viện, hồ sơ/cache cửa sổ Edge/Chrome của phần mềm.
- `data`, `logs`, `tools`: nguồn và kết quả xử lý trung gian, nhật ký, FFmpeg nếu cần.
- `exports`: mặc định lưu MP4/WebM, JSON dự án, SRT phụ đề và TXT kịch bản. Có thể chọn thư mục khác cho video.

Tool không chọn ổ C làm nơi cài dữ liệu. Nếu bạn giải nén ngay trong Downloads trên ổ C thì thư mục đó vẫn ở ổ C: muốn dùng ổ D/E, giải nén hoặc chép toàn bộ thư mục sang D/E trước khi mở lần đầu. Không chạy ngay trong ZIP. Khi cập nhật, chép đè mã trong cùng thư mục cũ, giữ `.venv`, `models`, `runtime`, `data`, `exports`; file BAT_DAU cũ còn sót từ bản cũ có thể tự xóa sau khi kiểm tra file mở mới hoạt động.

Sau khi bộ xử lý sẵn sàng, nếu tìm được Edge/Chrome đã cài, ứng dụng mở cửa sổ `--app` riêng với hồ sơ trong `runtime/browser`. Cửa sổ EXE hiển thị tiến trình cài đặt và log; có thể thu nhỏ khi làm việc. Không cần mở CMD. Vẫn cần Python 3.11/3.12 x64 và Edge/Chrome có trên máy; EXE là bộ mở ứng dụng, không chứa sẵn Python/model. Nếu không tìm được Edge/Chrome, dùng địa chỉ local trong cửa sổ tiến trình.

Các biến cache/temp được thiết lập riêng cho tiến trình phần mềm; không sửa biến môi trường toàn hệ thống. Không di chuyển/xóa dữ liệu cũ đã nằm ngoài thư mục. Python/Edge/Chrome đã cài và các tệp hệ điều hành vẫn ở vị trí Windows quản lý. Bản demo web dùng thư mục tải xuống/hồ sơ trình duyệt của bạn; chế độ lưu tại thư mục giải nén áp dụng cho bản local.

Ollama tùy chọn dùng cổng riêng `11435` và biến `OLLAMA_MODELS` trỏ `models/ollama` trong script hỗ trợ. Không tự di chuyển model của Ollama đã cài trước đó. Nếu dự án cũ dùng `11434`, chọn lại endpoint của phiên Ollama mong muốn.

Đã kiểm tra đường dẫn Unicode/khoảng trắng, đổi cache từ đường dẫn cũ, biến môi trường tiến trình con, lưu tài liệu tại exports không ghi đè tệp, và tham số cửa sổ app. Chưa chạy file CMD hoặc cửa sổ Edge trực tiếp trên Windows trong môi trường phát triển này.

## Chọn nhiều cảnh và Auto random riêng phần đã chọn (1.9)

- **Kéo bôi vùng** từ phần trống của timeline để chọn các clip video/ảnh nằm trong vùng đó. Bật **Bôi vùng chọn** để kéo ngay trên thân clip mà không di chuyển clip. Có thể kéo qua nhiều track.
- **Ctrl/⌘ + bấm** để thêm/bớt từng cảnh; **Shift + bấm** chọn một dải trên cùng track. Ctrl/⌘+Shift thêm dải vào vùng chọn hiện tại.
- Nút **Chọn tất cả cảnh** hoặc Ctrl/⌘+A chọn mọi clip video/ảnh. **Bỏ chọn** hoặc Escape xóa vùng chọn. Phím tắt chỉ áp dụng khi không nhập văn bản/mở hộp thoại.
- Bấm **Auto random cảnh đã chọn** sau khi chọn ít nhất hai cảnh. Nút hiện số cảnh được chọn. Clip không chọn giữ nguyên cả thời điểm, độ dài, track và thiết lập. Âm thanh ở các track riêng và phụ đề giữ nguyên mốc. Âm thanh gốc nằm trong clip video đi cùng clip đó.
- Các cảnh khác độ dài được đảo trong từng cụm chọn liền nhau trên cùng track; các cảnh cùng độ dài có thể đổi chéo qua những cảnh cố định trên cùng track. Khoảng nghỉ có sẵn trong cụm được giữ. Không cắt bớt hoặc thay tốc độ để nhét clip vào chỗ khác.
- Nếu chỉ chọn các cảnh rời, khác độ dài và bị ngăn bởi cảnh cố định, phần mềm báo chọn thêm cảnh liền nhau/cùng độ dài; không dịch cảnh cố định để ép đảo. Nếu track đang chồng clip, dùng Khép khoảng trống track trước.
- Ctrl+Z hoàn tác một lần đảo; Ctrl+Shift+Z/Ctrl+Y làm lại. Bấm random lần nữa tạo cách xếp khác khi có hoán vị hợp lệ. Kết quả xếp cảnh lưu trong dự án và dùng khi xuất video; vùng bôi chọn là trạng thái tạm của cửa sổ.

Vùng chọn nhiều cảnh dùng cho nút random này. Các lệnh sửa/cắt/kéo/copy/xóa clip vẫn thao tác clip đang hoạt động; khi bắt đầu kéo một clip, vùng chọn nhiều được thu về clip đó để tránh hiểu nhầm kéo cả nhóm.

Đã kiểm tra Ctrl/Shift/bôi vùng, thao tác random và Undo/Redo bằng mô phỏng; kiểm tra 500 dự án ngẫu nhiên giữ nguyên cảnh cố định, nội dung, độ dài và không đè clip. Chưa kiểm tra kéo chuột trực tiếp trên trình duyệt Windows trong môi trường phát triển này.

## Timeline nhường chỗ, nam châm và Copy/Paste (1.8)

Mặc định bật **Chèn · nhường chỗ**, **🧲 Nam châm nối clip** và **Bám mép** trên thanh timeline.

- **Chèn · nhường chỗ**: kéo video/nhạc/giọng vào giữa các clip cùng track để chèn/đổi thứ tự. Clip khác dịch sang bên, không bị đè lên nhau. Vạch xanh báo vị trí chèn; clip đang dịch chuyển có viền nét đứt. Kéo qua nửa một clip để chuyển vị trí chèn sang phía sau clip đó.
- **Nam châm nối clip**: các clip trên track đang sửa nối sát nhau. Khi cắt ngắn ở đầu/cuối, clip phía sau tự dồn vào; khi kéo dài, chúng tự lùi ra. Điểm vào tệp nguồn vẫn giữ đúng phần bạn cắt. Khoảng trống giữa các clip trên track đó được khép; giữ mốc bắt đầu của track (nhạc/giọng có thể bắt đầu trễ hơn video). Nếu chỉ có một clip thì vẫn kéo dịch chuyển được.
- **Bám mép**: cả đầu và cuối clip hút vào mép clip/vạch phát gần nhất trong khoảng 8px. Khi cắt mép cũng có bám mốc. Đây là căn gần mốc, độc lập với việc nối toàn track.
- Tắt Nam châm nếu cần để khoảng nghỉ nhưng vẫn muốn chống đè bằng chế độ Chèn. Tắt Chèn sẽ tắt Nam châm, cho phép di chuyển/chồng clip tự do. Muốn nhạc hoặc hình chạy đồng thời nên dùng track/layer riêng.
- Dự án cũ đã có clip đè hoặc khoảng trống: chọn một clip trên track rồi bấm **🧲 Khép khoảng trống track** để xếp nối sát toàn bộ track đó theo thứ tự hiện tại.
- Chuyển clip sang track khác: track đích nhường chỗ; nếu bật Nam châm, track nguồn cũng khép khoảng trống. Các track không liên quan và phụ đề giữ mốc riêng. Cần căn lại hoặc chạy Auto sub timeline sau khi thay cấu trúc lời đọc/video.
- Các chế độ được lưu cùng JSON dự án. Một lần kéo/cắt có thể Hoàn tác bằng Ctrl+Z; tác vụ không làm thay đổi tệp nguồn.

### Copy/Paste

Chọn clip video, nhạc, giọng, ảnh, chữ hoặc sub → **Copy / Ctrl+C** → đặt vạch phát → **Paste / Ctrl+V**. Clip mới giữ điểm vào nguồn, độ dài, âm lượng, crop/lật/xoay/màu/fade. Bản sao dùng chung tệp nguồn nhưng có thiết lập độc lập. Dán nhiều lần được; clip dán áp dụng chế độ Chèn/Nam châm đang bật (vì vậy có thể nối sát thay vì để khoảng trống).

Trong thư viện có **Copy tệp** để lấy toàn bộ một nguồn rồi Paste lên timeline. **Nhân đôi / Ctrl+D** vẫn tạo bản sao ngay sau clip đang chọn, nhường chỗ cho các clip phía sau. Đây là copy clip trong trình dựng, không sao chép tệp vào clipboard của Windows. Phím tắt chỉ áp dụng khi không nhập chữ/mở hộp thoại; trong ô văn bản Ctrl+C/V vẫn hoạt động bình thường. Clipboard nội bộ không lưu trong JSON và không chuyển sang cửa sổ khác.

Đã kiểm tra thuật toán và chính các hàm kéo/cắt/copy/paste bằng dữ liệu giả lập, gồm 600 trường hợp chèn ngẫu nhiên không chồng clip, thao tác lặp không trôi thời gian, điểm cắt/hiệu ứng giữ nguyên. Chưa kiểm tra chuột trực tiếp trong trình duyệt Windows ở môi trường phát triển này.

## Giao diện dựng video và cửa sổ riêng (1.7)

Bố cục tham chiếu trình dựng: thư viện/công cụ bên trái, màn hình xem trước ở giữa, thuộc tính clip bên phải, timeline nhiều lớp ở phía dưới. Giữ các màu giao diện sáng/tùy chỉnh đã có. Bấm Khung hình & tỷ lệ phía trên màn hình xem trước để mở các thiết lập tỷ lệ. Các tác vụ AI, giọng, sub và cảnh nằm ở tab bên trái. Mở/Lưu dự án, Viết kịch bản, Bộ xử lý AI nằm trên thanh dự án.

- Kéo đường phân cách giữa các bảng để đổi chiều rộng thư viện/thuộc tính và chiều cao timeline. Có thể dùng phím mũi tên khi focus vào đường phân cách. Kích thước nhớ trong trình duyệt hiện tại, không lưu vào nội dung video.
- Nút Thư viện/Thuộc tính ẩn hoặc hiện bảng. Chọn Bố cục cân đối, Ưu tiên xem trước hoặc Ưu tiên timeline. Nút ↺ Bố cục trả kích thước mặc định.
- Thư viện hiển thị hình thu nhỏ video khi nguồn đã đọc được, ảnh hoặc biểu tượng âm thanh. Nhập tệp thêm clip lên timeline; vùng thay video nguồn ở dưới vẫn thay dự án hiện tại như trước.
- Trên màn hình nhỏ hơn 1000px, các vùng xếp dọc và trang cuộn để đủ không gian thao tác.

### Mở tab/cửa sổ chỉnh sửa riêng

1. Chọn **Tab mới** hoặc **Cửa sổ mới**, bấm **Mở riêng**. Nếu trình duyệt chặn popup, cho phép trang này mở cửa sổ rồi thử lại. Trình duyệt quyết định tab/window theo thiết lập máy; cửa sổ kiểu popup có thể di chuyển sang màn hình khác.
2. Cửa sổ mới nhận bản sao timeline, phụ đề, thiết lập, vị trí vạch phát, tệp video/ảnh/âm thanh và font đang dùng. Không phải chọn lại tệp cục bộ cho lần mở đó. API key nhập tay và quyền thư mục lưu không chuyển sang; nhập/chọn lại nếu cần tác vụ AI/xuất trực tiếp. Key môi trường của server local vẫn dùng được.
3. Hai cửa sổ chỉnh sửa **độc lập**. Sau khi sửa trong cửa sổ mới, bấm **Gửi về cửa sổ chính**. Ở cửa sổ chính, bấm **Nhận bản chỉnh sửa** để thay dự án hiện tại. Lưu JSON trước nếu muốn giữ cả hai phiên bản. Không tự ghi đè khi chỉ mở hoặc đóng cửa sổ.
4. Có thể xuất video hoặc Lưu dự án ngay trong cửa sổ riêng. Đóng cửa sổ không tự lưu; nên Lưu dự án trước khi đóng/tải lại trang. Dự án JSON vẫn cần liên kết tệp khi mở ở phiên khác/máy khác. Nếu cửa sổ chính đã đóng, lưu JSON ở cửa sổ riêng.

Đã kiểm tra điều khiển bố cục, giới hạn kích thước, chuyển/nhận thông điệp giữa các cửa sổ theo đúng nguồn, bản sao state và việc loại key khỏi gói chuyển qua kiểm thử mô phỏng. Chưa kiểm tra hiển thị/drag/popup trực tiếp bằng trình duyệt trong môi trường phát triển này.

## Chỉnh sửa hình ảnh và thao tác nhanh (1.6)

Chọn clip trên timeline rồi dùng bảng bên phải. **Biến đổi · lật · xoay · crop** và **Chỉnh màu & chuyển vào/ra** áp dụng ngay, có Hoàn tác; các trường thời gian/vị trí cũ vẫn dùng nút Áp dụng chỉnh sửa.

- Lật ngang/dọc; xoay ±90° hoặc nhập góc từ −180° đến 180°. Xoay mở rộng vùng hình để giữ đủ nguồn; tỷ lệ đầu ra vẫn theo khung hình bạn chọn.
- Crop trái/phải/trên/dưới tính theo phần trăm tệp gốc, trước khi lật và xoay. Giữ ít nhất 5% chiều rộng/cao. Crop nhanh 1:1, 9:16, 16:9, 4:5 căn giữa. Khôi phục toàn ảnh bỏ crop.
- Độ sáng, tương phản, bão hòa kéo trực tiếp để xem kết quả. Bộ màu Tự nhiên, Rực rỡ, Dịu sáng, Tương phản điện ảnh, Đen trắng là thiết lập ba thông số này.
- Fade in/out làm hình xuất hiện/biến mất và âm thanh tăng/giảm từ từ. Mỗi phía tối đa nửa thời lượng clip (giá trị nhập tối đa 10 giây). Fade trên clip chữ áp dụng hình; clip âm thanh áp dụng âm lượng. Đây là fade từng clip, chưa có chuyển cảnh dissolve giữa hai clip.
- Căn giữa layer giữ kích thước hiện tại. Khôi phục biến đổi & màu trả crop/lật/xoay/màu/fade về mặc định; giữ vị trí, thời gian và âm lượng.
- Nhân đôi tạo bản sao liền sau clip đã chọn và giữ chỉnh sửa. Xóa & dồn track xóa clip rồi dịch các clip bắt đầu sau điểm kết thúc của nó về trước trên **cùng track**. Các track khác, sub và clip đang chồng lấn giữ mốc riêng.
- Phím tắt khi không nhập chữ/mở hộp thoại: Space phát/dừng, ←/→ tua một khung hình 1/30 giây, Shift+←/→ tua một giây, S tách, Ctrl+D nhân đôi, Delete xóa, Ctrl+Z hoàn tác, Ctrl+Shift+Z hoặc Ctrl+Y làm lại.

Biến đổi/màu/fade được lưu trong JSON và áp dụng cho cả preview/WebM/MP4. Crop làm tròn theo pixel nguồn; preview trình duyệt và FFmpeg có thể chênh nhẹ màu/khử răng cưa. Kiểm thử đã xuất MP4 thực, đo pixel của lật/crop/xoay/màu và độ sáng/âm lượng của fade. Chưa kiểm tra thao tác giao diện trực tiếp trên Windows/trình duyệt trong môi trường này.

## Cập nhật và khởi động

1. Lưu dự án rồi đóng cửa sổ Revoice đang chạy.
2. Giải nén ZIP. Chép toàn bộ nội dung bên trong `Quân Auto Lồng Tiếng` đè vào thư mục cũ. Giữ `.venv`, `models`, `data`, dự án và tệp nguồn. Không chạy EXE trực tiếp trong ZIP.
3. Mở `Quân Auto Lồng Tiếng.exe`. Cửa sổ tiến trình mở giao diện riêng khi sẵn sàng; cổng local được chọn trong 8765–8785. Có thể thu nhỏ cửa sổ tiến trình, đóng cửa sổ này sẽ dừng bộ xử lý.
4. Máy mới cần Python 3.11 hoặc 3.12 **x64**, có PATH và Python Launcher. Lần đầu cần Internet cài thư viện và tải model. FFmpeg có thể dùng bản từ imageio-ffmpeg.
5. Nếu thiếu thư viện, EXE tự kiểm tra và bổ sung khi mở. Nếu lỗi khởi động, xem nội dung trong cửa sổ tiến trình hoặc bấm Mở thư mục log. Gói mới không cần các file CMD/BAT; vẫn giữ thư viện/model đã cài.

Bản web phục vụ thử giao diện, chỉnh timeline và xuất WebM trong trình duyệt. Nhận diện, dịch, viết lại, VieNeu, tải link và xuất MP4 cần bản local Windows. Không nhập key vào cuộc trò chuyện. Key nhập trong giao diện không được lưu vào JSON dự án.

## Nhận diện và dịch tự động

Trong **Dịch & giọng**, chọn ngôn ngữ nguồn hoặc Tự nhận diện, ngôn ngữ đích và bộ nhận diện:

- **Whisper trên máy**: mặc định `base`, CPU int8. `tiny` nhẹ hơn; `small/medium` cần nhiều RAM và thời gian hơn. Lần đầu tải model, theo dõi thông báo tác vụ. Thử lại không VAD nếu bộ lọc không nhận được lời nói.
- **OpenAI ASR**: nhập API key có quyền và số dư API. Dùng `whisper-1`, có mốc từng câu; âm thanh dài được chia thành đoạn. Đây là dịch vụ có phí.

**Chỉ nhận diện** tạo bản chép lời. **Nhận diện & dịch** chạy cả hai bước. Bộ dịch có thể là Google qua deep-translator hoặc **AI đang chọn** trong khung viết kịch bản. Dịch bằng AI dùng đúng nhà cung cấp/model/key ở khung đó.

Nếu dịch lỗi, bản chép lời được giữ để sửa kết nối rồi bấm **Dịch lại phụ đề**. Kết quả nhận diện có bản khôi phục `data/*-captions.json`, có thể mở bằng nút mở dự án. Video mẫu đồ họa không có lời nói: hãy thêm video có âm thanh hoặc tải giọng đọc lên để thử auto sub.

## Kết nối API và viết lại kịch bản

Mở **Viết lại kịch bản**, lấy nội dung từ phụ đề hoặc lời đọc. Chọn OpenAI, Gemini, DeepSeek, Ollama hay API tương thích. Nhập đúng ID model mà tài khoản có quyền sử dụng; danh sách gợi ý có thể thay đổi.

- **Tải danh sách model** chỉ liệt kê model từ tài khoản/máy, không xác nhận quyền sinh văn bản.
- **Thử gọi model · có dùng token** thực sự gửi một lệnh ngắn tới model đã chọn. Lỗi hiển thị HTTP, mã lỗi và nội dung đã che key: sai key, thiếu số dư, sai model/endpoint hoặc lỗi kết nối.
- OpenAI: nhập key của project API; API tính phí riêng với gói ChatGPT. Có thể chọn Responses hoặc Chat Completions khi model hỗ trợ. Endpoint OpenAI cố định tại dịch vụ chính thức.
- Ollama: mở Ollama, tải model trước (ví dụ Qwen2.5), dùng endpoint local. `CAI_AI_KICH_BAN.bat` hỗ trợ thiết lập.
- API tùy chỉnh: nhập endpoint tương thích và giao thức đúng với dịch vụ đó.

Bật **Tự viết lại sau dịch** để tạo bản viết lại khi dịch thành công. Đọc kết quả, chỉnh phong cách/độ dài, rồi **Áp dụng** cho lời đọc hoặc lời đọc và sub. Chế độ giữ mốc viết lại theo câu; văn bản tự do tạo mốc ước tính. Áp dụng kịch bản mới xóa giọng cũ khỏi timeline để bạn tạo lại cho khớp. Không tự chuyển nhà cung cấp khi lỗi.

## Timeline nhiều lớp

Video nguồn tự nằm trên V1. Giọng tạo bằng VieNeu hoặc tải ở phần giọng đọc tự nằm trên A1 và có thể chỉnh độc lập. Nút **Thêm giọng** trên timeline cho phép thêm nhiều clip; giọng tạo/tải từ phần lồng tiếng thay nhóm giọng trước đó. Nhạc nền mặc định âm lượng 25%.

- **Thêm video / giọng / nhạc / video layer / ảnh / chữ** tạo clip tương ứng. Video chính nối cuối V1; giọng, nhạc và layer thêm tại vạch phát.
- Kéo thân clip để dịch chuyển; kéo hai mép để cắt/khôi phục phần nguồn. Clip cùng loại có thể kéo sang track phù hợp. Clip trên track thị giác số lớn hơn phủ lên track bên dưới; các âm thanh được trộn.
- Bấm thước hoặc kéo vạch đỏ để tua. Phóng to timeline và bật/tắt Bám mốc khi cần căn chính xác.
- Chọn clip, đặt vạch phát bên trong rồi bấm **Tách**. Có Xóa, Hoàn tác và Làm lại cho thay đổi timeline.
- Bảng thuộc tính chỉnh thời điểm, điểm vào nguồn, độ dài, âm lượng, vị trí X/Y, rộng/cao, độ hiện và chữ. X/Y và kích thước tính theo phần trăm khung. Bấm Áp dụng để cập nhật.
- Thư viện nguồn cho phép thêm lại một nguồn hoặc liên kết tệp bị thiếu. JSON dự án lưu timeline/thiết lập/sub, không nhúng video/âm thanh/font. Chọn video nguồn trước rồi mở JSON; liên kết lại các tệp nếu đổi máy hoặc xóa thư mục data.

**Auto sub timeline** nhận diện giọng tại đúng vị trí sau khi cắt/di chuyển: ưu tiên các clip giọng đọc đang có âm lượng; nếu chưa có giọng, dùng âm thanh video. Bỏ nhạc nền khỏi đầu vào nhận diện khi đã có giọng. Chạy lại auto sub sau thay đổi âm thanh để cập nhật mốc.

Phụ đề có track CC riêng: kéo dịch chuyển, cắt mép, tách và sửa chữ. Có nhập/xuất SRT, font tải lên TTF/OTF/WOFF/WOFF2, màu, cỡ, đậm/nghiêng, vị trí và sáu hiệu ứng. Karaoke chạy theo thời gian câu, chưa có căn từng từ theo tín hiệu. Đảm bảo font có ký tự ngôn ngữ cần dùng.

Tách/đảo cảnh tự động vẫn có bật/tắt. Thao tác này dựng lại các clip V1 từ cảnh nguồn, có thể thay chỉnh sửa tay trên V1; nên lưu dự án trước khi đổi cách xếp cảnh. Giọng và nhạc là clip độc lập: chỉnh lại vị trí cho phù hợp thứ tự video mới.

## Giọng VieNeu

VieNeu-TTS từ https://github.com/pnnbao97/VieNeu-TTS, chế độ v3turbo/ONNX. Tạo giọng preset, dùng mẫu tham chiếu để clone, hoặc tải bản thu riêng. VieNeu hỗ trợ tiếng Việt/Anh theo tích hợp hiện tại; ngôn ngữ khác có thể tải bản thu ngoài. Lần đầu cần tải model. Chất lượng phụ thuộc mẫu và model. Có quyền sử dụng giọng/mẫu/font/video trước khi làm sản phẩm chia sẻ.

## Màu, tỷ lệ và xuất video

**Màu giao diện** có bảng màu sáng và tùy chỉnh màu; nhớ trong trình duyệt. Chọn tỷ lệ gốc, 16:9, 9:16, 1:1, 4:5, 4:3, 21:9 hoặc rộng:cao tự nhập. Chọn giữ đủ hình/thêm nền hoặc cắt phủ khung; các layer có vị trí và kích thước riêng.

Trong **Xuất video**:

1. Chọn MP4 (FFmpeg local) hoặc WebM (trình duyệt ghi thời gian thực, cạnh dài tối đa 1280px).
2. **Chọn thư mục** mở hộp thoại Windows. Nếu hộp thoại không hiện, nhập đường dẫn thư mục đã tồn tại rồi bấm dùng đường dẫn. Cần quyền ghi. MP4 và WebM đều được chép vào thư mục đã chọn trên bản local; tên trùng được đánh số, không ghi đè.
3. Bản web chỉ chọn được thư mục nếu trình duyệt cấp quyền File System Access. Nếu không, dùng thư mục tải xuống. Chọn Mặc định để quay lại Downloads.
4. Xuất. Không đóng/chuyển tab khi ghi WebM. Có thể hủy WebM; tác vụ MP4/AI đang chạy cần chờ hoàn tất.

File xuất kết hợp mọi lớp video/ảnh/chữ, vị trí/cắt clip, giọng/nhạc và sub đang bật. Preview canvas và FFmpeg dùng bộ vẽ chữ khác nhau, có thể chênh nhẹ: xem lại file xuất. MP4 ở tỷ lệ gốc giữ kích thước nguồn; tỷ lệ đặt sẵn dùng kích thước theo cấu hình 1080p. Timeline giới hạn 200 clip/24 giờ để tránh yêu cầu quá lớn.

## Khi gặp lỗi

Thông báo chi tiết nằm dưới timeline và ở hộp API. Kiểm tra thư viện bằng nút **Kiểm tra bộ xử lý**. Tác vụ có mã riêng; traceback tại `logs/tac_vu.log`, startup tại `logs/khoi_dong.log`, pip tại `logs/cai_dat.log`. Nếu lỗi còn xảy ra, gửi thông báo đầy đủ/mã tác vụ và log phù hợp, che thông tin riêng trước khi chia sẻ.

Tệp nguồn/tải link/kết quả AI giữ trong `data`; model tại `models`. Cần đủ dung lượng; chủ động sao lưu/xóa khi không cần. Backend chỉ lắng nghe 127.0.0.1. Không kèm Python, model, key hay môi trường đã cài trong ZIP.

## Kiểm thử bản 1.5

Đã kiểm tra API và cú pháp; server thực khởi động/health, cổng bận và lỗi khởi động; xử lý lỗi provider; nhận diện giả lập với fallback VAD và giữ lời khi dịch lỗi; cấu trúc request ASR OpenAI; tính cắt/tách/remap sub; FFmpeg thực xuất lớp video/ảnh/chữ/giọng/nhạc và lưu thư mục; trộn auto sub bỏ nhạc và giữ độ trễ giọng.

Chưa chạy giao diện bằng trình duyệt, hộp thoại/BAT trên Windows, model Whisper/VieNeu thực hoặc API có phí bằng key người dùng trong môi trường phát triển này. Kiểm thử giả lập API không xác nhận tài khoản, số dư hoặc mạng trên máy của bạn.

Mã nguồn: `dist/` giao diện buildless; `engine/server.py` xử lý; `engine/bootstrap.py` khởi động; `tests/` kiểm thử. Phát triển: cài `engine/requirements.txt`, chạy `python engine/server.py`.


## Dịch đa ngôn ngữ và nhận diện người nói trong bản 2.4

- Chọn **Ngôn ngữ gốc** hoặc để Whisper tự nhận diện; chọn **Dịch sang** theo ngôn ngữ cần xuất. Có 21 lựa chọn: Việt, Anh, Trung giản thể, Nhật, Hàn, Pháp, Đức, Tây Ban Nha, Nga, Thái, Indonesia, Ý, Bồ Đào Nha, Ả Rập, Hindi, Thổ Nhĩ Kỳ, Ukraina, Ba Lan, Hà Lan, Thụy Điển, Mã Lai. Chọn được mọi tổ hợp nguồn/đích trong danh sách.
- **Tự động · đa ngôn ngữ** ưu tiên model trên máy. **Đa ngôn ngữ trên máy** chỉ dùng model local. Phần mềm tự tải đúng model cần dùng, lưu tại models/translation cạnh tool. Lần đầu dùng mỗi cặp cần Internet và dung lượng; lần sau dùng cache, không cần API key. Không tải tất cả model khi khởi động. Model en→vi được chuẩn bị trước; các model còn lại tải theo nhu cầu.
- Ưu tiên cặp trực tiếp nếu có; cặp khác đi qua tiếng Anh, ví dụ Trung→Anh→Việt hoặc Việt→Anh→Nhật. Dịch qua trung gian có thể giảm độ chính xác. Nhận diện tự động dùng ngôn ngữ mà Whisper phát hiện; nếu nhận nhầm, chọn ngôn ngữ gốc rồi nhận diện lại. Với phụ đề tự nhập chưa biết ngôn ngữ, chọn nguồn trước khi dùng local.
- Chế độ Tự động thử Google khi model local chưa dùng được. Google/API hỗ trợ theo nhà cung cấp và cần Internet; API cần key/cấu hình hợp lệ. Google lỗi sẽ thử local nếu biết ngôn ngữ nguồn. Không coi câu dịch rỗng là thành công. Giữ lời gốc và báo lỗi khi chưa dịch được.
- Bảng lời gốc/bản dịch hiện đúng ngôn ngữ nguồn và đích, có thể đổi đích ngay trong bảng. Đổi đích không gắn nhãn bản dịch cũ thành ngôn ngữ mới: cần bấm Dịch toàn bộ. Tự viết lại kịch bản cũng có cùng 21 ngôn ngữ; vẫn dùng model/API đã cấu hình.
- Bảng dịch giữ mốc thời gian và người nói của từng câu. Có thể sửa cả hai cột. Sau khi sửa lời gốc, bản dịch đánh dấu cần cập nhật và phải dịch lại trước khi tạo nhiều giọng. Ví dụ trong demo được đánh dấu minh họa, không phải kết quả AI trên video mẫu không có tiếng.
- Mỗi người nói A/B/C được gán giọng cố định; nhiều người cùng nhóm dùng lần lượt các giọng đã chọn. Nhãn Nam/Nữ là gợi ý từ âm thanh, không nhận diện tên hay khuôn mặt; có thể nhầm khi nói chồng, giọng trẻ em/giả giọng hoặc nhạc lớn. Các trường hợp chưa rõ yêu cầu bạn chọn lại.
- **Tự tạo giọng và chèn timeline** chỉ chạy tiếp khi mọi câu có người nói/giọng hợp lệ và không có cảnh báo. Từng câu vào track nhân vật riêng; giữ nhạc nền, tắt âm thanh gốc. Chỉnh kéo/cắt trực tiếp trên timeline. Tối đa 64 nhân vật, 180 câu mỗi lượt tạo và 200 clip tổng timeline. VieNeu hỗ trợ Việt/Anh; các ngôn ngữ khác cần nguồn giọng phù hợp.
- **Chuẩn bị model** dùng chung mã với bước khởi động và có trạng thái hiển thị. Các gói/model đều lưu ở thư mục giải nén. Không có thao tác tự cài vào ổ C trừ khi bạn giải nén tool ở ổ C.

Nguồn model: sherpa-onnx (https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/), các model dịch trong danh mục Argos (https://github.com/argosopentech/argospm-index), và Common-Voice-Gender-Detection-ONNX (https://huggingface.co/prithivMLmods/Common-Voice-Gender-Detection-ONNX). Chỉ tải trọng số/config; không chạy Python tải từ repo model. Tắt telemetry ONNX/Hugging Face trước khi khởi tạo. ZIP không đóng sẵn các trọng số; file chính sẽ tự tải lần đầu.

Đã sửa thẻ HTML sai khiến không hiện đúng lựa chọn Tiếng Anh và MP4. MP4 xử lý tối đa 8 nguồn hình mỗi lượt, giải mã âm thanh từng nguồn trước khi trộn. Nếu đã xuất xong nhưng không chép được thư mục lưu, giữ liên kết tải bản hoàn chỉnh. Khi cần báo lỗi, gửi logs/khoi_dong.log, logs/model_setup.log hoặc logs/tac_vu.log; không gửi API key/token.

## Kiểm tra bản 2.3

Đã chạy thật bộ dịch Anh → Việt (ví dụ “Hello, how are you?” → “Xin chào, anh khỏe không?”), model người nói trên mẫu công khai của nhà phát hành (10 đoạn, 4 người), và toàn bộ bước chuẩn bị model hai lần để kiểm tra cache. Có 60 kiểm tra Python cùng các bộ kiểm tra JavaScript, MP4 nhiều cảnh/âm thanh và thao tác bảng song ngữ trên trình duyệt. Chưa chạy CMD trực tiếp hoặc kiểm thử video của bạn trên Windows trong môi trường phát triển này. Độ chính xác phụ thuộc lời nói/âm thanh nguồn, nên cần xem và nghe lại trước khi xuất.


## Kiểm tra bản 2.4

Đã kiểm tra định tuyến cho toàn bộ tổ hợp 21×21 ngôn ngữ, giữ lời gốc/mốc/người nói, chuẩn hóa mã Trung cho Google, fallback local→Google, không chấp nhận bản dịch rỗng và API theo ngôn ngữ đích. Chạy thật Trung→Việt, Việt→Anh và Việt→Nhật trên CPU. 70 kiểm tra Python và 13 bộ kiểm tra JavaScript đạt. Các model đóng gói dùng danh mục công khai Argos, chỉ giải nén dữ liệu model/tokenizer/license, không chạy mã từ gói tải về.

Chức năng dịch/sub đa ngôn ngữ độc lập với TTS: VieNeu trong tool hiện tạo giọng Việt/Anh. Với đích khác, dùng bản thu hoặc giọng đọc tạo từ nguồn phù hợp rồi chèn lên timeline. Chưa kiểm thử trực tiếp Windows hay video của bạn.


## Bản 2.5 · dịch, nhiều nhân vật và đồng bộ mốc gốc

1. Chọn ngôn ngữ gốc hoặc nhận diện tự động. Nhận diện lời trước để có từng câu và mốc bắt đầu/kết thúc. Bảng Lời gốc giữ nguyên nội dung trước khi dịch. Bản dịch và lời lồng tiếng nằm ở cột riêng, cùng câu và cùng nhân vật.
2. **Nhận diện người nói & lời thoại** phân biệt người nói. Nếu còn câu chưa gán, bấm **Tự nhận diện lại nhân vật**. Lần thử lại dùng các câu đang có và âm thanh video theo vị trí/cắt trên timeline, không chạy lại ASR hoặc xóa bản dịch. Nhãn cụm âm thanh mới được đối chiếu với nhân vật cũ để giữ giọng bạn đã chọn. Khoảng trống tín hiệu dưới 0,5 giây có thể gán theo đoạn nói gần nhất; im lặng dài hoặc không đủ tín hiệu vẫn cần kiểm tra, không tự bịa nhân vật.
3. **Tự bổ sung giọng còn thiếu** giữ giọng đã chọn, tìm giọng chưa dùng trong nhóm Nam/Nữ; khi hết preset nhưng có mẫu nhân vật, chọn clone mẫu nguồn riêng. Nếu chưa đủ, báo thiếu để thêm preset/mẫu thủ công. Không quay vòng giọng A cho nhân vật B. Nhãn Nam/Nữ vẫn có thể sai và cần nghe lại.
4. **Dịch & tạo nhiều giọng → timeline** dịch từ lời gốc khi chưa có bản dịch đúng ngôn ngữ đích, tạo giọng từng người và trả về cả sub đã dịch. Mỗi câu được chèn đúng start, kéo giãn/tăng tốc hoặc thêm im lặng để vừa end của câu đó. Giữ khoảng nghỉ giữa câu; không dồn clip giọng về đầu timeline. Cảnh báo khi cần tăng tốc trên 2,5× để bạn rút gọn câu. Đây là đồng bộ mốc câu, chưa phải đồng bộ khẩu hình/từng âm vị.
5. Cho phép tối đa 64 nhân vật, 180 câu mỗi lượt, tổng timeline 200 clip. Chỉ gửi các nhân vật thực sự được dùng; có thể chèn 24 track giọng và xuất với ID track lớn hơn 100. Kiểm tra dung lượng trước khi thay nhóm giọng cũ để tránh mất kết quả khi vượt giới hạn.
6. Sửa bộ nạp SentencePiece/CTranslate2 cho đường dẫn Windows có dấu: nạp tokenizer bằng bytes; model CTranslate2 qua API files thay vì để native runtime tự mở đường dẫn tiếng Việt. Chọn kiểu tính CPU hỗ trợ. Nút **Kiểm tra / chuẩn bị bộ dịch trên máy** nạp thử đúng cặp đã chọn và hiện lỗi thư viện/model cụ thể. Không di chuyển model ra ổ C.
7. Google dùng phản hồi JSON hoặc HTML dự phòng, giới hạn 20 giây mỗi kết nối; có thể bị Google/mạng trả 429. Khi biết nguồn, thử local nếu Google lỗi. API không phải điều kiện bắt buộc của dịch local. VieNeu hiện tạo giọng Việt/Anh; đích khác cần bản thu phù hợp.

Đã chạy thật bộ dịch Trung→Việt và nạp model bằng nhánh bộ nhớ dùng cho Windows. Kiểm tra FFmpeg thực xác nhận độ dài clip, khoảng im lặng trước/giữa hai câu, giữ người nói và lời gốc sau dịch; kiểm tra 24 track và từ chối vượt dung lượng mà giữ timeline cũ. TTS được thay bằng tín hiệu kiểm thử trong kiểm tra căn mốc; chưa chạy toàn bộ VieNeu/nhận diện người nói trên video của bạn hoặc trực tiếp trên Windows. Google trả 429 trong lần thử phát triển, nên không khẳng định dịch Google sẽ hoạt động trên mọi mạng.

## Bản 2.6 · số nhóm theo lựa chọn, giữ cùng giọng và đúng Nam/Nữ

- Chọn **Số người nói = 4**: bộ xử lý dùng tối đa 4 nhóm lồng tiếng. Nếu phát hiện 10 cụm giọng nguồn, gộp chúng về 4 nhóm bằng độ giống đặc trưng âm thanh; ưu tiên giữ riêng Nam/Nữ khi mô hình nhận ra rõ. Cùng một cụm giọng nguồn luôn về cùng nhóm trên mọi câu. Nếu chỉ phát hiện được 2 giọng, trả 2/4 nhóm và thông báo, không tạo hai người giả.
- Khi đã có video và lời thoại trên bản Windows, đổi số người sẽ tự chạy lại nhận diện, giữ lời gốc, bản dịch và mốc của các câu. Có thể bấm **Tự nhận diện lại nhân vật** để thử thêm. Thông báo hiển thị số nhóm kết quả/số đã chọn và số cụm ban đầu.
- Nhận diện đặc trưng giọng bằng embedding ONNX, phân loại Nam/Nữ trên lời nói rồi mới giới hạn số nhóm. Không gộp hai nhóm đã nhận rõ trái loại. Nhiều câu trả lời ngắn của cùng một giọng được ghép thành mẫu đủ dài cho bộ phân loại. Câu có chồng tiếng, nhiễu hoặc quá ít lời vẫn có thể chưa rõ.
- Lưu đặc trưng giọng theo từng nhân vật trong dự án, gửi lại cho bộ xử lý local để đối chiếu ở lần nhận diện sau. Ghép một-một theo độ giống âm thanh, không ghép chỉ vì mã cụm hoặc thứ tự câu giống nhau; có chặn ghép hai loại Nam/Nữ đã biết trái nhau. Dữ liệu này không được đưa vào yêu cầu API viết lại/dịch. Khi lưu/chia sẻ JSON dự án, các đặc trưng này đi cùng thiết lập dự án.
- Giữ giọng preset, mẫu clone hoặc tên riêng đã chọn khi nhận ra lại cùng nhóm. Với nhóm tự đặt tên, đánh số lại theo số nhóm kết quả để không còn hiện Nhân vật 24 khi chỉ có 4 nhóm. Mẫu clone đã chọn được giữ để không thay đổi chất giọng khi nhận diện lại.
- Danh sách giọng có metadata Nam/Nữ từ registry chính thức của VieNeu: https://github.com/pnnbao97/VieNeu-TTS/blob/main/src/vieneu/assets/voices_v3_turbo.json. Tự tìm thêm preset cùng loại và chưa dùng khi nhóm lựa chọn chưa đủ. Nếu vẫn thiếu, dùng mẫu nguồn riêng khi có, hoặc yêu cầu bổ sung. Bộ chọn giọng lọc bỏ loại đã biết không phù hợp. Chặn preset trái nhóm ở cả giao diện và bộ xử lý. API danh sách giọng dùng ID canonical, tách khỏi nhãn có ký hiệu sao.
- Khi không đủ bằng chứng phân loại Nam/Nữ, giữ nhãn chưa rõ/cảnh báo để kiểm tra; không khẳng định chính xác tuyệt đối. Gộp nhiều người thật thành ít nhóm theo yêu cầu có nghĩa là các người nguồn tương tự sẽ dùng chung giọng lồng của nhóm đó.

Kiểm tra 2.6: 89 kiểm tra Python và 14 bộ kiểm tra JavaScript đạt, bao gồm 10 người nguồn → 4 nhóm không trộn hai loại đã biết, nhất quán các câu lặp, giữ ID theo embedding khi đảo cụm, sửa lựa chọn preset trái loại, giữ nguyên start/end. Chạy model thật trên mẫu công khai của sherpa-onnx: từ 7 cụm ban đầu trả đúng 4 nhóm (mô hình gợi ý 2 Nam/2 Nữ), 10 đoạn giữ mốc; thử 2 nhóm cũng thành công. Đây là kết quả gợi ý của model trên mẫu, không phải bảo đảm phân loại mọi video. Chưa chạy trực tiếp CMD/Windows hoặc video riêng của bạn.


## Bản 2.7 · nhận diện và chọn người nói cho từng câu

- Sửa luồng Nhận diện & dịch trước đây chỉ tạo lời thoại mà chưa gọi bước nhận diện người nói. Sau khi có lời thoại, phần mềm tự phân tích người nói bằng chính các câu đó, giữ lời gốc, bản dịch và mốc start/end.
- Nếu nhận diện thất bại hoặc chưa có nhân vật, tạo các nhóm “chờ gán” theo số đã chọn để bạn vẫn chọn người nói cho từng câu. Đây là nhóm thủ công, không phải kết quả AI đã nhận ra nhân vật. Có thể thử Tự nhận diện lại nhân vật trên video có âm thanh.
- Sửa ô chọn người nói bị dựng lại ngay lúc đổi lựa chọn. Lựa chọn được giữ khi chuyển tab và cập nhật danh sách.
- Sửa bộ lọc giọng: nhân vật Chưa rõ Nam/Nữ trước đây bị ẩn hết giọng. Nay vẫn chọn được mọi giọng thủ công; nhân vật đã rõ Nam/Nữ tiếp tục lọc giọng phù hợp.
- Hiện trạng thái đang nhận diện/tạo giọng; mở lại các ô chọn khi tác vụ hoàn tất hoặc báo lỗi.

Kiểm tra 2.7: 89 kiểm tra Python và 16 bộ kiểm tra JavaScript đạt. Thử trực tiếp trên trình duyệt chọn nhóm 1 cho câu 1, nhóm 4 cho câu 2 và gán hai giọng khác nhau; giữ nguyên sau khi chuyển tab và làm mới bảng. Demo dùng nhóm chờ gán, không coi là nhận diện AI trên video mẫu. Chưa kiểm thử trực tiếp CMD trên Windows hoặc video riêng của bạn.


## Bản 2.8 · gom đúng người qua nhiều lượt thoại, cho phép chung voice

- Sửa thiếu bước đối chiếu các cụm giọng khi số nhóm chưa vượt số bạn chọn. Mỗi lượt nói không tạo một nhân vật mới: so đặc trưng âm thanh trên toàn bản ghi, gom các cụm đủ giống về cùng người trước khi áp dụng giới hạn số nhóm. Không dựa vào số câu, thứ tự lượt nói, văn bản hay tên voice thay thế để xác định người.
- Lấy mẫu nhiều lượt nói hơn cho mỗi cụm; giảm ảnh hưởng mẫu nhiễu bằng đặc trưng đại diện. Bước gom dùng đối chiếu tất cả cặp cụm trong nhóm để tránh gộp dây chuyền hai người không đủ giống nhau. Giữ riêng các giọng đã phân loại Nam/Nữ trái nhau hoặc đang nói đồng thời. Độ chính xác vẫn phụ thuộc âm thanh; các giọng quá giống nhau, đoạn ngắn, nhạc lớn hoặc diễn xuất thay giọng có thể cần sửa tay.
- Cho phép nhiều nhân vật dùng chung preset hoặc mẫu clone ở cả giao diện và bộ xử lý. Giữ voice đã chọn kể cả trùng; khi hết preset khác phù hợp, có thể dùng lại preset cùng nhóm Nam/Nữ. Voice trùng chỉ là thông tin, không chặn tạo lồng tiếng và không gộp mã nhân vật. Mã nhân vật vẫn phải duy nhất.
- Bảng tình trạng cập nhật ngay khi bạn đổi voice. Mốc từng câu, lời gốc và bản dịch được giữ khi nhận diện lại.
- Cập nhật: đóng bản cũ, chép bản mới vào thư mục đã giải nén, giữ models/data/.venv rồi mở Quân Auto Lồng Tiếng.exe. Với dự án đang bị chia quá nhiều nhân vật, chọn Tự nhận diện ở Số người nói rồi bấm Tự nhận diện lại nhân vật. Số cụ thể là giới hạn nhóm lồng tiếng; phần mềm không tạo thêm người nếu tìm thấy ít hơn. Kiểm tra lại các voice sau khi gom nhân vật cũ.

Kiểm tra 2.8: 96 kiểm tra Python và 16 bộ JavaScript đạt. Chạy model ONNX thật trên mẫu công khai 0-four-speakers-zh.wav của sherpa-onnx: 7 cụm ban đầu gom về 4 người ở chế độ tự động. Lặp bản ghi với khoảng nghỉ: 8 cụm ban đầu gom về 4 người, 20 lượt nói; cả 10 cặp lượt tương ứng giữ cùng mã. Chạy thật luồng bộ xử lý với 10 câu song ngữ: giữ nguyên text/original/translated_text/start/end và các lượt quay lại cùng người. Kiểm tra FFmpeg với TTS thay bằng tín hiệu thử: A–B–A dùng chung voice vẫn giữ riêng mã A/B và đúng mốc. Trình duyệt chọn cùng Hải Đăng cho hai nhóm và A–B–A–B không bị xóa khi chuyển tab. Chưa chạy trực tiếp trên Windows, video riêng của bạn hoặc toàn bộ VieNeu thật trong lần kiểm tra này.

Mẫu kiểm tra: https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-segmentation-models/0-four-speakers-zh.wav


## Bản 2.8.1 · sửa Tự bổ sung giọng và thông báo thiếu giọng

Ảnh báo “Chưa gán: 0 câu; thiếu giọng: Nhân vật …” nghĩa là các câu đã có người nói nhưng các nhân vật liệt kê chưa có preset/mẫu clone sử dụng được. Chưa đủ thông tin từ ảnh để khẳng định loại giọng của từng nhân vật.

- Sửa Tự bổ sung giọng còn thiếu vẫn không làm gì khi bạn tắt Nhận diện Nam/Nữ và tự gán giọng. Nút bổ sung giờ thực hiện yêu cầu trực tiếp, giữ trạng thái bật/tắt tự động.
- Sửa ô voice thủ công bị để trống nhưng cờ thủ công khiến bước bổ sung bỏ qua. Chuẩn hóa nhân vật cũ chưa lưu mode về preset. Với clone mẫu nguồn bị thiếu, nút bổ sung có thể chuyển sang preset phù hợp; giữ nguyên mẫu nguồn và mẫu tải lên đang có. Clone tải lên chưa có file vẫn yêu cầu bạn chọn file.
- Thêm Giọng dự phòng khi chưa rõ Nam/Nữ. Nếu không có mẫu nguồn để clone, chọn giọng dự phòng rồi bấm Tự bổ sung giọng còn thiếu. Không đổi nhãn Nam/Nữ thành kết quả đoán; preset dự phòng là lựa chọn của bạn. Bỏ trống dự phòng nếu muốn chọn riêng loại giọng/voice cho từng nhân vật. Trường hợp có mẫu nguồn đủ dài thì ưu tiên clone nguồn.
- Mỗi thẻ nhân vật hiện hướng dẫn cụ thể khi thiếu voice hoặc mẫu. Giọng dùng chung được phép; vẫn chặn preset trái loại Nam/Nữ đã biết. Chức năng nhận diện nhân vật, lời và mốc câu không thay đổi trong bản vá này.

Cách xử lý sau cập nhật: đóng ứng dụng cũ, giữ models/data/.venv khi chép bản mới, mở Quân Auto Lồng Tiếng.exe. Vào Dịch & giọng → Nhân vật & lồng nhiều giọng → chọn loại Nam/Nữ cho nhân vật đã biết, hoặc chọn Giọng dự phòng khi chưa rõ Nam/Nữ → bấm Tự bổ sung giọng còn thiếu. Khi số nhân vật thiếu giọng về 0, tạo lồng tiếng và nghe kiểm tra. Không cần nhận diện lại toàn bộ chỉ để bổ sung voice.

Kiểm tra 2.8.1: 16 bộ JavaScript và 9 kiểm tra Python về lồng tiếng/căn thời gian đạt. Kiểm tra các trường hợp voice thủ công rỗng, mode cũ, clone nguồn thiếu mẫu, chưa rõ Nam/Nữ có/không có dự phòng, giữ file clone tải lên, dùng chung preset, và nút bổ sung khi tự gán tắt. Thử thật giao diện với hai nhóm chưa rõ Nam/Nữ: chọn Hải Đăng làm dự phòng, tắt tự gán, bấm bổ sung → 0 câu chưa gán, 0 nhân vật thiếu giọng, 1 voice dùng chung. Chưa kiểm tra trên Windows/video riêng của bạn hoặc chạy VieNeu thật trong lần vá này.


## Bản 2.9 · kiểu chữ nâng cao và khoanh vùng xóa chữ gốc

### Kiểu chữ theo ảnh mẫu

Vào Phụ đề → Phông chữ → Kiểu chữ & hiệu ứng nâng cao. Có 14 mẫu phối màu: trắng viền đen, vàng, đỏ, cam, xanh biển, xanh lá, đen, nền trắng/đen/vàng/tím, ánh sáng hồng/vàng/xanh. Mẫu không sửa văn bản gốc.

- Giữ đậm/nghiêng và font tải lên; thêm gạch chân, gạch ngang, CHỮ HOA/chữ thường/Viết Hoa Đầu Từ, căn trái/giữa/phải cho các dòng trong khối chữ, giãn ký tự và giãn dòng, độ rộng khối để xuống dòng.
- Điều chỉnh vị trí ngang, vị trí dọc bằng thanh có sẵn, góc xoay, tỷ lệ ngang/dọc (có khóa giữ tỷ lệ), độ đậm hiển thị.
- Viền bật/tắt, màu viền, độ dày; bóng bật/tắt, màu, độ đậm, độ mềm/tỏa sáng, lệch ngang/dọc.
- Nền chữ bật/tắt, toàn khối hoặc từng dòng, màu, độ đậm, bo góc, đệm ngang/dọc và dời riêng nền. Có nút đặt lại kiểu chữ nâng cao.
- Dùng cho phụ đề và layer chữ mới. Layer chữ mới giữ cỡ/màu/vị trí riêng của clip trong Thuộc tính; các tùy chọn nâng cao là thiết lập chung. Chữ mới được kết xuất trên các layer hình và sau bước xóa vùng. Font tùy chỉnh cần chọn lại file khi mở JSON trên phiên/máy mới. Chọn về font hệ thống không còn gửi nhầm font đã tải lên vào bản MP4.
- Xem trước/WebM dùng Canvas, MP4 dùng libass với viền, bóng và nền vector bo góc. Font thay thế, đo chữ và độ mềm có thể chênh nhẹ giữa hệ điều hành/trình duyệt; font Việt cần có đủ ký tự. Pillow được tự cài bổ sung qua bộ khởi động để đo và xuống dòng khi xuất MP4. Các hiệu ứng phụ đề hiện có vẫn dùng được. Chưa thêm keyframe cho từng tham số.

### Khoanh vùng xóa chữ trong video gốc

Vào Phụ đề → Xóa / che chữ trong video gốc → Khoanh vùng chữ cần xóa, kéo chuột trên khung xem trước. Esc hủy thao tác đang khoanh. Tối đa 8 vùng; mỗi vùng bật/tắt, chọn lại, xóa, chỉnh X/Y/rộng/cao bằng phần trăm, mốc bắt đầu và kết thúc (0 = tới hết).

- Nội suy nền: MP4 dùng FFmpeg delogo; xem trước/WebM dùng nội suy gần đúng từ biên vùng. Chọn vùng bao trọn chữ và một ít nền sạch quanh chữ. Phù hợp nhất khi chữ nằm trên nền đơn giản. Nền phức tạp có thể để lại vệt, không bảo đảm khôi phục chi tiết bị chữ che.
- Làm mờ hoặc che bằng màu là hai cách khác khi nội suy không đẹp. Có màu che tùy chọn. Vùng tính theo khung đầu ra sau crop/tỷ lệ/layer và thời gian timeline; áp dụng lên các layer hình, trước chữ/phụ đề mới. Nếu đổi crop, tỷ lệ hoặc vị trí video thì cần căn vùng lại.
- Không sửa tệp gốc. Chưa có OCR tự tìm chữ, tracking vùng chạy theo chữ hoặc AI tái tạo nền. Khung vàng dùng chọn vùng, không ghi vào video.
- Thiết lập chữ và vùng xóa được lưu trong JSON dự án và chuyển theo cửa sổ chỉnh sửa riêng; vẫn cần bấm Lưu dự án trước khi thoát. JSON không đóng gói tệp video/nhạc/font gốc.

Kiểm tra 2.9: toàn bộ 102 kiểm tra Python ở thời điểm thêm 6 bài mới đạt; sau đó bổ sung kiểm tra font tải lên và chạy lại đủ 7 kiểm tra kết xuất mới cùng 5 kiểm tra khởi động, đều đạt. 17 bộ JavaScript đạt, gồm vẽ Canvas với kiểu chữ/biến đổi, nội suy pixel, vùng sát mép, mốc thời gian và bật/tắt. Kiểm tra MP4 thật: xóa chỉ trong khoảng đã chọn, giữ chữ mới trong vùng vừa xóa, blur/che nhiều vùng, nền bo góc/xoay/gạch chân/chữ Việt, font tải lên và đường xuất legacy/timeline. Trên trình duyệt đã chọn mẫu chữ, hoa/gạch chân/giãn chữ/xoay, kéo khoanh vùng trên video có OLD TEXT dính sẵn và thấy chữ được xóa; chữ mới vẫn giữ. Lưu rồi mở JSON khôi phục cả kiểu chữ và vùng. Đã xuất WebM từ timeline và giải mã được hình với kiểu chữ mới. Chưa kiểm thử trực tiếp CMD/Windows hoặc video riêng của bạn trong môi trường này.

Cập nhật: đóng bản cũ, giải nén/chép bản mới vào thư mục phần mềm, giữ models/data/.venv rồi mở Quân Auto Lồng Tiếng.exe. Bộ khởi động bổ sung Pillow nếu thiếu. Các thành phần tiếp tục lưu cạnh thư mục giải nén.
