# -*- coding: utf-8 -*-
"""
tieu_luan_moi/sec1_intro.py
Chương 1: Giới thiệu chung (What?, Why?)
"""

from tieu_luan_moi.docx_utils import (
    add_heading_block,
    add_body_p,
    add_bullet_p,
    add_styled_table,
    add_callout_box,
)


def build_sec1(doc):
    add_heading_block(doc, "1. Giới thiệu chung", level=1)

    # 1.1 Bối cảnh và bài toán (What?)
    add_heading_block(doc, "1.1. Bối cảnh và bài toán phân loại văn bản tin tức", level=2)
    add_body_p(doc, [
        "Trong kỷ nguyên chuyển đổi số và truyền thông đa phương tiện, khối lượng thông tin văn bản được sản sinh mỗi ngày từ các hãng thông tấn, cổng tin tức điện tử và nền tảng mạng xã hội tăng trưởng theo cấp số nhân. Theo khảo sát tổng quan của ",
        ("Wang et al. (2025)", {"bold": True}),
        ", khoảng ",
        ("80% dữ liệu toàn cầu hiện nay tồn tại dưới dạng phi cấu trúc", {"bold": True}),
        ", trong đó văn bản ngôn ngữ tự nhiên giữ tỷ trọng áp đảo. Phân loại văn bản (Text Classification — TC) là bài toán nền tảng của Xử lý ngôn ngữ tự nhiên (NLP) và Học máy (Machine Learning), thực hiện ánh xạ một văn bản đầu vào sang một hoặc nhiều nhãn chủ đề định trước. Trong bài báo khảo sát này (Wang et al., 2025, mục II), TC được chia thành ba nhóm tác vụ chính: phân loại nhị phân (ví dụ phát hiện thư rác, phân tích cảm xúc), phân loại đa lớp (gán một nhãn duy nhất trong tập lớp rời rạc), và phân loại đa nhãn (một tài liệu có thể mang đồng thời nhiều chủ đề)."
    ])
    add_body_p(doc, [
        "Thuộc nhóm phân loại đa lớp, ",
        ("phân loại văn bản tin tức (News Topic Categorization)", {"bold": True}),
        " là một ứng dụng thực tiễn trọng yếu trong lĩnh vực Truyền thông và Giải trí (Media & Entertainment — Wang et al., 2025, Table III). Mỗi bản tin thời sự quốc tế thường ngắn gọn (gồm tiêu đề và đoạn tóm tắt mở đầu), chứa mật độ cao các thực thể có tên (Named Entities như tên doanh nghiệp, nhân vật chính trị, giải đấu thể thao, công nghệ mới) và thường xuyên có sự giao thoa thuật ngữ giữa các chuyên mục. Bộ dữ liệu chuẩn ",
        ("AG News", {"bold": True}),
        " gồm 120.000 mẫu huấn luyện và 7.600 mẫu kiểm thử chia đều cho 4 chuyên mục (",
        ("World, Sports, Business, Sci/Tech", {"italic": True}),
        ") là thước đo đối chuẩn phổ biến nhất để đánh giá năng lực tổng quát hóa của các thế hệ mô hình học máy từ thống kê cổ điển đến học sâu và mô hình ngôn ngữ lớn (LLM)."
    ])
    add_body_p(doc, [
        "Về mặt kỹ thuật, một hệ thống phân loại tin tức hiệu quả trong vận hành thực tế cần đáp ứng đồng thời ba yêu cầu: (i) khả năng thích ứng nhanh với sự kiện và thực thể mới phát sinh từng giờ mà không phải huấn luyện lại toàn bộ tham số; (ii) khả năng phân định ranh giới ngữ nghĩa tinh tế giữa các chủ đề gần nhau (đặc biệt giữa ",
        ("Business", {"italic": True}),
        " và ",
        ("Sci/Tech", {"italic": True}),
        " khi tin tức đề cập đến hoạt động tài chính hoặc cổ phiếu của các tập đoàn công nghệ); và (iii) khả năng giải thích lý do phân loại minh bạch gắn với bằng chứng cụ thể."
    ])

    # 1.2 Động lực và tính cấp thiết (Why?)
    add_heading_block(doc, "1.2. Động lực và tính cấp thiết của đề tài", level=2)
    add_body_p(doc, [
        "Tiến trình phát triển của các phương pháp phân loại văn bản ghi nhận bốn thế hệ kiến trúc liên tiếp, trong đó mỗi thế hệ đều mang lại bước tiến quan trọng song vẫn tồn tại những giới hạn cố hữu:"
    ])
    add_bullet_p(
        doc,
        "Thế hệ 1 — Học máy thống kê dựa trên tần suất từ (Multinomial Naive Bayes, SVM): ",
        "Các mô hình dựa trên biểu diễn túi từ (Bag-of-Words) hoặc TF-IDF có ưu thế vượt trội về tốc độ huấn luyện và suy luận cực nhanh trên CPU (dưới 1 ms/mẫu). Tuy nhiên, do giả định độc lập từ ngữ và bỏ qua trật tự cú pháp, chúng phụ thuộc vào từ khóa bề mặt nên dễ mắc lỗi tại các bản tin giao thoa chủ đề và không khai thác được ngữ cảnh tiền lệ bên ngoài tập trọng số tĩnh."
    )
    add_bullet_p(
        doc,
        "Thế hệ 2 — Mô hình mã hóa Transformer tiền huấn luyện (BERT, RoBERTa): ",
        "Nhờ cơ chế tự chú ý hai chiều (Bidirectional Self-Attention), BERT đạt độ chính xác rất cao sau khi tinh chỉnh (Standard BERT đạt 94,0% trên AG News theo Baban et al., 2025). Dù vậy, mô hình Encoder thuần túy đòi hỏi tài nguyên GPU và dữ liệu gán nhãn lớn để tinh chỉnh, đóng băng tri thức theo dữ liệu huấn luyện, thiếu khả năng giải thích tự nhiên (Explainability mức '-' trong Table I của Wang et al., 2025) và dễ suy giảm trước các mẫu biên có độ tin cậy thấp."
    )
    add_bullet_p(
        doc,
        "Thế hệ 3 — Mô hình ngôn ngữ lớn (LLMs) ở chế độ không mẫu/vài mẫu (Zero-shot / Few-shot): ",
        "Các LLM kiến trúc Decoder-only quy mô lớn (GPT-4, LLaMA-3, Claude 3, Qwen-2, Gemini) cho phép phân loại trực tiếp bằng chỉ dẫn ngôn ngữ tự nhiên (prompting) mà không cần cập nhật trọng số. Tuy nhiên, Wang et al. (2025, mục VI–VII) chỉ rõ ba hạn chế nghiêm trọng: tri thức bị khóa tại thời điểm huấn luyện, nguy cơ ảo giác đầu ra (sinh nhãn ngoài tập cho phép hoặc lặp câu hỏi), và sự nhạy cảm với thứ tự, số lượng ví dụ mẫu cố định trong Few-shot tĩnh."
    )
    add_bullet_p(
        doc,
        "Thế hệ 4 — Tăng cường truy xuất (RAG-LLM) và Cộng tác đa tác tử (Multi-Agent): ",
        "Kiến trúc Retrieval-Augmented Generation (RAG) kết hợp bộ máy truy xuất động từ cơ sở tri thức bên ngoài với năng lực suy luận theo ngữ cảnh (In-Context Few-Shot Learning) của LLM, giúp cập nhật tri thức tức thời mà không gây quên thảm khốc (Catastrophic Forgetting). Song song đó, khung cộng tác đa tác tử Multi-Agent BERT của Baban et al. (2025) chứng minh hiệu quả của việc phối hợp nhiều góc nhìn chuyên biệt cho các ca phân loại khó."
    )
    add_body_p(doc, [
        "Từ bức tranh đó, ",
        ("động lực và tính cấp thiết của tiểu luận", {"bold": True}),
        " là tổng hợp có hệ thống hai hướng nghiên cứu tiên phong năm 2025 (Wang et al., 2025 và Baban et al., 2025), hình thức hóa mô hình phân loại tăng cường truy xuất cho dữ liệu tin tức, đồng thời hiện thực hóa và kiểm chứng định lượng một nguyên mẫu thực thi ngoại tuyến bằng Python chuẩn (",
        ("main.py", {"italic": True}),
        ") trên toàn bộ ",
        ("120.000 mẫu huấn luyện và 7.600 mẫu kiểm thử AG News", {"bold": True}),
        ", đảm bảo đối chiếu trung thực tuyệt đối giữa thực nghiệm đo trực tiếp trên CPU và kết quả công bố của các mô hình học sâu trên GPU."
    ])

    # 1.3 Tổng quan các nghiên cứu liên quan
    add_heading_block(doc, "1.3. Tổng quan các nghiên cứu liên quan", level=2)

    add_heading_block(doc, "1.3.1. Khảo sát toàn diện về mô hình ngôn ngữ lớn trong phân loại văn bản (Wang et al., 2025)", level=3)
    add_body_p(doc, [
        "Bài báo khảo sát ",
        ("“A Survey of Large Language Models for Text Classification: What, Why, When, Where, and How”", {"italic": True}),
        " của Zhiqiang Wang, Yanbin Lin, Jiajun Shen và Xingquan Zhu (Đại học Florida Atlantic, công bố ngày 01/05/2025 trên TechRxiv, DOI: ",
        ("10.36227/techrxiv.174559786.61330197/v2", {"italic": True}),
        ") hệ thống hóa bức tranh nghiên cứu ứng dụng LLM trong phân loại văn bản theo khung năm chiều ",
        ("What – Why – When – Where – How", {"bold": True}),
        ":"
    ])
    add_bullet_p(
        doc,
        "Chiều What (Mục II, tr. 3–4): ",
        "Phân loại ba bài toán TC chính (nhị phân, đa lớp, đa nhãn) và làm rõ quy trình ba giai đoạn của LLM (tiền huấn luyện tự giám sát, tinh chỉnh theo chỉ dẫn và suy luận). Đặc biệt, Table I của Wang et al. (2025, tr. 4) đối chiếu trực diện năm thách thức giữa Deep Learning truyền thống (DL) và LLMs (được tổng hợp lại trong Bảng 1.1)."
    )

    add_styled_table(
        doc,
        caption="Bảng 1.1: Đối chiếu năng lực giải quyết các thách thức phân loại văn bản giữa Deep Learning truyền thống và LLMs (theo Table I, Wang et al., 2025, tr. 4)",
        headers=["Thách thức (Challenge)", "Deep Learning (DL)", "Large Language Models (LLMs)", "Phân tích kỹ thuật từ khảo sát"],
        rows=[
            ["Dữ liệu gán nhãn hạn chế\n(Limited labeled data)", "+", "+++", "LLMs vượt trội nhờ năng lực suy luận Zero-shot và Few-shot từ tri thức tiền huấn luyện quy mô lớn."],
            ["Mất cân bằng dữ liệu\n(Imbalanced data)", "+", "++", "LLMs có biểu diễn ngữ nghĩa tổng quát tốt hơn khi lớp thiểu số ít mẫu nhưng vẫn chịu thiên lệch tiền huấn luyện."],
            ["Tiền xử lý dữ liệu\n(Data pre-process)", "++", "+++", "LLMs xử lý trực tiếp văn bản phi cấu trúc thô, giảm phụ thuộc các bước chuẩn hóa thủ công phức tạp."],
            ["Đa ngôn ngữ\n(Multi-language)", "+", "+++", "Các LLM hiện đại được huấn luyện trên kho ngữ liệu đa ngôn ngữ khổng lồ giúp chuyển giao tri thức xuyên ngôn ngữ."],
            ["Khả năng giải thích\n(Explainability)", "-", "+++", "Mô hình DL cổ điển mang tính hộp đen; LLMs có khả năng diễn giải lý do phân loại bằng ngôn ngữ tự nhiên."],
        ],
        col_widths_cm=[4.2, 2.3, 2.7, 6.8],
        center_cols=[1, 2],
        font_size=10.5,
    )

    add_bullet_p(
        doc,
        "Chiều Why, When và Where (Mục III–V, tr. 4–8): ",
        "Tổng hợp bốn động lực giúp LLMs chiếm ưu thế (tri thức tham số sâu từ hàng nghìn tỷ token như GPT-4 hay LLaMA-3, tính linh hoạt đa miền, hiệu quả học ít nhãn và tự chú ý ngữ cảnh), chỉ ra bốn bối cảnh ứng dụng phù hợp (thiếu dữ liệu nhãn, dữ liệu đa ngôn ngữ, miền thông tin biến động nhanh như tin tức thời sự, và bài toán đòi hỏi giải thích), cùng tám lĩnh vực công nghiệp tiêu biểu trong Table III."
    )
    add_bullet_p(
        doc,
        "Chiều How và các giới hạn (Mục VI–VII, tr. 7–11): ",
        "Trình bày năm nhóm kỹ thuật chính: Zero-shot Learning, Few-shot Learning, Chain-of-Thought (CoT), Retrieval-Augmented Generation (RAG — Fig. 3 gồm ba bước Indexing, Retrieval, Generation nhằm khắc phục tri thức tĩnh và giảm ảo giác cho tin tức thời sự, y tế, pháp lý), và Fine-tuning (có thể đạt hiệu năng cao trên tác vụ hẹp nhưng tốn GPU và dễ gây quên thảm khốc). Mục VII cảnh báo năm rào cản: đầu ra phi chuẩn ngoài tập nhãn, bộ lọc an toàn chặn văn bản nhạy cảm, suy giảm chú ý trên ngữ cảnh quá dài, chi phí suy luận và thiên kiến đạo đức."
    )

    add_heading_block(doc, "1.3.2. Khung cộng tác đa tác tử kết hợp BERT (Baban et al., 2025)", level=3)
    add_body_p(doc, [
        "Nghiên cứu thực nghiệm ",
        ("“Enhancing Text Classification with a Novel Multi-Agent Collaboration Framework Leveraging BERT”", {"italic": True}),
        " của Hediyeh Baban, Sai Abhishek Pidapar, Aashutosh Nema (Dell Technologies) và Sichen Lu (New York University, công bố ngày 25/02/2025, ",
        ("arXiv:2502.18653v1", {"italic": True}),
        ") giải quyết bài toán dự đoán có độ tin cậy thấp của bộ phân loại đơn lẻ thông qua cơ chế hai tầng có ngưỡng leo thang (confidence-threshold escalation)."
    ])
    add_body_p(doc, [
        "Cụ thể, Tầng 1 sử dụng mô hình ",
        ("bert-base-uncased", {"italic": True}),
        " tinh chỉnh (5 epoch, tốc độ học lr = 2×10⁻⁵, batch size = 32, tối ưu Adam) để gán nhãn kèm điểm tin cậy c. Nếu c ≥ τ (ngưỡng τ = 0,7), kết quả được chấp nhận ngay. Nếu c < τ, văn bản được chuyển sang Tầng 2 gồm năm tác tử cộng tác: ",
        ("Lexical Agent", {"bold": True}),
        " (đối chiếu từ vựng đặc thù miền kèm huấn luyện đối kháng), ",
        ("Contextual Agent", {"bold": True}),
        " (xét ngữ cảnh 5 tương tác gần nhất với kỹ thuật phản tư), ",
        ("Logic Agent", {"bold": True}),
        " (áp dụng 50 luật biểu thức chính quy kết hợp suy luận ký hiệu), ",
        ("Consensus Agent", {"bold": True}),
        " (bỏ phiếu có trọng số từ ba tác tử trên), và ",
        ("Explainability Agent", {"bold": True}),
        " (sinh tóm tắt giải thích theo mẫu)."
    ])
    add_body_p(doc, [
        "Theo Bảng 1 của Baban et al. (2025, tr. 11 — tổng hợp lại trong Bảng 1.2), trên bộ dữ liệu phân loại chủ đề tin tức ",
        ("AG News (120.000 mẫu, 4 lớp)", {"bold": True}),
        ", khung Multi-Agent nâng độ chính xác từ ",
        ("94,0% (F1 = 0,94, Robustness = 0,72)", {"bold": True}),
        " của Standard BERT lên ",
        ("96,8% (F1 = 0,96, Robustness = 0,88)", {"bold": True}),
        " với mức tăng thời gian chạy khoảng 10% nhờ chỉ kích hoạt đa tác tử khi độ tin cậy thấp và cắt tỉa tác tử giảm ~15% tải tính toán. Tuy nhiên, hệ thống này vẫn phụ thuộc vào quá trình tinh chỉnh BERT trên GPU (NVIDIA Tesla V100) và bộ luật regex thiết kế thủ công."
    ])

    add_styled_table(
        doc,
        caption="Bảng 1.2: Tổng hợp kết quả thực nghiệm đa tập dữ liệu của Baban et al. (2025, Table 1, tr. 11)",
        headers=["Tác vụ & Bộ dữ liệu", "Standard BERT\n(Acc / F1 / Rob.)", "BERT Ensemble\n(Acc / F1 / Rob.)", "CAMEL\n(Acc / F1 / Rob.)", "Multi-Agent BERT\n(Acc / F1 / Rob.)"],
        rows=[
            ["Phân tích cảm xúc (IMDb, 50k)", "92,5% / 0,92 / 0,70", "93,8% / 0,93 / 0,75", "94,0% / 0,94 / 0,78", "95,5% / 0,95 / 0,85"],
            ["Phân loại chủ đề (AG News, 120k)", "94,0% / 0,94 / 0,72", "—", "—", "96,8% / 0,96 / 0,88"],
            ["Phát hiện thư rác (SMS Spam, 5.574)", "99,0% / 0,99 / 0,85", "99,2% / 0,99 / 0,87", "99,3% / 0,99 / 0,90", "99,7% / 0,99 / 0,95"],
            ["Phân loại ý định (Custom, 10k)", "89,5% / 0,89 / 0,80", "90,3% / 0,90 / 0,82", "90,8% / 0,91 / 0,85", "92,5% / 0,92 / 0,90"],
        ],
        col_widths_cm=[4.2, 2.9, 3.0, 2.9, 3.0],
        center_cols=[1, 2, 3, 4],
        font_size=10,
    )

    add_heading_block(doc, "1.3.3. Tình hình nghiên cứu phân loại văn bản tiếng Việt", level=3)
    add_body_p(doc, [
        "Tại Việt Nam, bài toán phân loại văn bản và xử lý ngôn ngữ tự nhiên tiếng Việt gắn liền với đặc thù ngôn ngữ đơn lập có ranh giới từ ghép không trùng khoảng trắng. Về công cụ tiền xử lý nền tảng, ",
        ("Vu et al. (2018)", {"bold": True}),
        " đã xây dựng bộ công cụ ",
        ("VnCoreNLP", {"italic": True}),
        " hỗ trợ tách từ tiếng Việt (word segmentation), gán nhãn từ loại (POS tagging) và nhận diện thực thể có tên với tốc độ cao. Kế thừa tiền xử lý tách từ bằng VnCoreNLP trên kho ngữ liệu 20GB văn bản tiếng Việt, ",
        ("Nguyen và Nguyen (2020)", {"bold": True}),
        " công bố mô hình ngôn ngữ tiền huấn luyện ",
        ("PhoBERT", {"bold": True}),
        " (kiến trúc RoBERTa gồm hai biến thể PhoBERT-base 135 triệu tham số và PhoBERT-large 370 triệu tham số), thiết lập chuẩn mực hiệu năng cho nhiều tác vụ phân loại văn bản và hiểu ngôn ngữ tiếng Việt."
    ])
    add_body_p(doc, [
        "Dù PhoBERT đạt kết quả cao trên các tập tin tức tiếng Việt sau khi tinh chỉnh, phần lớn hệ thống phân loại trong nước hiện vẫn vận hành theo mô hình đóng tham số tĩnh, chưa kết hợp sâu cơ chế truy xuất ngữ cảnh bên ngoài (RAG) và học theo ngữ cảnh để vừa giải thích minh bạch quyết định phân loại, vừa cập nhật nhanh tin tức thời sự mới."
    ])

    # 1.4 Đóng góp chính và cấu trúc tiểu luận
    add_heading_block(doc, "1.4. Đóng góp chính và cấu trúc của tiểu luận", level=2)
    add_body_p(doc, [
        "Xuất phát từ các nghiên cứu trên, tiểu luận đóng góp trên bốn khía cạnh cụ thể và có thể kiểm chứng:"
    ])
    add_bullet_p(
        doc,
        "1. Tổng hợp chuẩn xác hai công trình nền tảng năm 2025: ",
        "Hệ thống hóa khung năm chiều của Wang et al. (2025) và kiến trúc đa tác tử của Baban et al. (2025), bảo toàn trung thực các bảng số liệu và chỉ rõ ưu – nhược điểm của từng hướng."
    )
    add_bullet_p(
        doc,
        "2. Hình thức hóa bài toán RAG-LLM cho phân loại tin tức: ",
        "Mô hình hóa quy trình hai pha (truy xuất ngữ cảnh và suy luận có điều kiện), xây dựng hàm mục tiêu đa tiêu chí và phân tích bốn thách thức cốt lõi trên miền tin tức."
    )
    add_bullet_p(
        doc,
        "3. Tối ưu và kiểm chứng định lượng trên toàn bộ 7.600 mẫu AG News: ",
        "Cải tiến tốc độ mô-đun truy xuất Okapi BM25 trong main.py (giữ nguyên tương đương toán học 100/100 mẫu kiểm chứng, giảm độ trễ truy xuất xuống 22,37 ms/mẫu) để đo đạc toàn diện trên đủ 7.600 mẫu test.csv cho ba cấu hình cục bộ: Multinomial Naive Bayes, Okapi BM25 thuần và BM25 + RAGReasoningEngine, đối chiếu minh bạch với Standard BERT và Multi-Agent BERT (Baban et al., 2025)."
    )
    add_bullet_p(
        doc,
        "4. Khảo sát siêu tham số k và phân tích sai số trung thực: ",
        "Đo thực tế trên đủ 7.600 mẫu sự biến thiên hiệu năng và kích thước lời nhắc tăng cường khi k ∈ {1, 3, 5, 7, 10}, mổ xẻ 4 ca thử nghiệm (--demo) và chỉ rõ cả giới hạn của bộ suy luận heuristic ngoại tuyến lẫn nhiễu nhãn ranh giới trong chính dữ liệu AG News."
    )

    add_callout_box(
        doc,
        "Bố cục 5 phần của báo cáo tiểu luận",
        [
            "• Phần 1 — Giới thiệu chung: Trình bày bối cảnh, động lực đề tài, tổng quan Wang et al. (2025), Baban et al. (2025), NLP tiếng Việt và các đóng góp chính.",
            "• Phần 2 — Phát biểu bài toán: Hình thức hóa toán học bài toán phân loại tin tức hai pha, hàm mục tiêu đa tiêu chí và phân tích bốn thách thức cốt lõi.",
            "• Phần 3 — Phương pháp nghiên cứu: Trình bày quy trình tiền xử lý, cơ sở toán học của các mô hình đối chuẩn (Naive Bayes, BERT, Multi-Agent BERT) và kiến trúc đề xuất RAG-LLM cùng nguyên mẫu ngoại tuyến trong main.py.",
            "• Phần 4 — Thực nghiệm và đánh giá: Gồm đủ bốn tiểu mục Bộ dữ liệu thực nghiệm, Các thước đo đánh giá, Thiết lập thực nghiệm, và Kết quả và thảo luận (100% số liệu đo thật trên 7.600 mẫu kết hợp số liệu công bố từ Baban et al., 2025).",
            "• Phần 5 — Kết luận: Tổng kết phát hiện khoa học, nhìn nhận thẳng thắn năm hạn chế kỹ thuật và đề xuất hướng phát triển lai ghép."
        ],
    )
