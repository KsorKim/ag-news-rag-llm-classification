# -*- coding: utf-8 -*-
"""
tieu_luan_moi/sec3_methodology.py
Chương 3: Phương pháp nghiên cứu (How?)
"""

import os
from tieu_luan_moi.docx_utils import (
    add_heading_block,
    add_body_p,
    add_bullet_p,
    add_equation,
    add_styled_table,
    add_callout_box,
    add_cli_block,
    add_figure,
)


def build_sec3(doc, fig1_path=None):
    add_heading_block(doc, "3. Phương pháp nghiên cứu", level=1)

    # 3.1 Tiền xử lý văn bản
    add_heading_block(doc, "3.1. Quy trình tiền xử lý văn bản và chuẩn hóa từ vựng", level=2)
    add_body_p(doc, [
        "Dữ liệu tin tức thu thập từ web trong AG News chứa các ký tự mã hóa HTML entity (chẳng hạn ",
        ("#39;", {"italic": True}), (", ", {}), ("#36;", {"italic": True}), (", ", {}),
        ("&amp;", {"italic": True}), (", ", {}), ("&lt;", {"italic": True}), (", ", {}), ("&gt;", {"italic": True}),
        "), đường dẫn siêu liên kết và ký tự dấu câu. Trong hệ thống thực nghiệm ",
        ("main.py", {"italic": True}),
        ", mỗi bản tin được hợp nhất từ tiêu đề và tóm tắt (",
        ("Title + ' ' + Description", {"italic": True}),
        ") rồi xử lý đồng nhất qua hàm ",
        ("clean_words(text)", {"bold": True}),
        " bằng biểu thức chính quy chuẩn theo năm bước tuần tự:"
    ])
    add_bullet_p(doc, "Bước 1 — Khử mã HTML số: ", "Loại bỏ các thực thể ký tự dạng &#NN; hoặc #NN; bằng biểu thức r'#\\d+;' thay thế bằng khoảng trắng.")
    add_bullet_p(doc, "Bước 2 — Chuẩn hóa ký tự HTML: ", "Thay '&amp;' thành '&' và xóa cặp thẻ '&lt;|&gt;' để loại bỏ các token rác như 'lt', 'gt'.")
    add_bullet_p(doc, "Bước 3 — Loại bỏ siêu liên kết: ", "Xóa các đường dẫn URL bắt đầu bằng 'http' hoặc 'www' (r'http\\S+|www\\S+').")
    add_bullet_p(doc, "Bước 4 — Lọc ký tự phi chữ-số: ", "Chỉ giữ lại chữ cái Latinh, chữ số và khoảng trắng (r'[^a-zA-Z0-9\\s]').")
    add_bullet_p(doc, "Bước 5 — Hạ chữ thường, lọc độ dài và từ dừng: ", "Chuyển toàn bộ về chữ thường (.lower()), chỉ giữ lại các từ có độ dài >= 3 ký tự và không thuộc danh sách 47 từ dừng tiếng Anh trong STOPWORDS (gồm các mạo từ, giới từ, trợ động từ như 'the', 'and', 'for', 'with', 'from', 'was', 'were', 'will', 'about', 'into').")
    add_body_p(doc, [
        "Quy trình chuẩn hóa gọn nhẹ này giúp giảm kích thước từ vựng sạch toàn tập huấn luyện xuống còn ",
        ("64.108 từ", {"bold": True}),
        " để cả bộ phân loại Naive Bayes và chỉ mục đảo BM25 cùng chia sẻ một không gian tách từ nhất quán. Đồng thời, trong Pha 2 khi đóng gói lời nhắc cho bộ suy luận ngữ cảnh, văn bản gốc của tiêu đề và tóm tắt vẫn được giữ nguyên chữ viết hoa và dấu câu nhằm bảo toàn ngữ nghĩa đầy đủ."
    ])

    # 3.2 Cơ sở toán học các mô hình đối chuẩn
    add_heading_block(doc, "3.2. Cơ sở toán học các mô hình đối chuẩn", level=2)

    add_heading_block(doc, "3.2.1. Mô hình xác suất Naive Bayes đa thức", level=3)
    add_body_p(doc, [
        "Mô hình ",
        ("Multinomial Naive Bayes", {"bold": True}),
        " (McCallum và Nigam, 1998) ước lượng xác suất hậu nghiệm của chuyên mục c ∈ {1, 2, 3, 4} khi quan sát chuỗi từ w₁, w₂, ..., w_L của văn bản x dưới giả định các từ xuất hiện độc lập có điều kiện theo lớp. Để tránh tràn số dấu phẩy động khi nhân chuỗi xác suất nhỏ, phép tính được thực hiện trong không gian logarit với làm mịn Laplace (hệ số α = 1,0) như cài đặt trong lớp ",
        ("MultinomialNaiveBayesClassifier", {"italic": True}),
        " của ",
        ("main.py", {"italic": True}),
        ":"
    ])

    add_equation(
        doc,
        [
            ("ŷ", {"italic": True}), ("NB", {"sub": True}),
            (" = arg max", {"italic": True}), ("c ∈ Y", {"sub": True, "italic": True}),
            (" [ log P(c) + ∑", {"italic": True}), ("j=1..L", {"sub": True, "italic": True}),
            (" log ( (N", {"italic": True}), ("c, w_j", {"sub": True, "italic": True}),
            (" + α) / (∑", {"italic": True}), ("w' ∈ V", {"sub": True, "italic": True}),
            (" N", {"italic": True}), ("c, w'", {"sub": True, "italic": True}),
            (" + α·|V|) ) ]", {"italic": True}),
        ],
        "3.1",
    )

    add_body_p(doc, [
        "Trong đó N_{c, w} là số lần từ w xuất hiện trong các văn bản huấn luyện thuộc lớp c, |V| = 64.108 là kích thước từ vựng sạch và P(c) = 0,25 là xác suất tiên nghiệm cân bằng của bốn lớp trên AG News."
    ])

    add_heading_block(doc, "3.2.2. Mô hình mã hóa hai chiều BERT tiền huấn luyện", level=3)
    add_body_p(doc, [
        "Mô hình ",
        ("BERT", {"bold": True}),
        " (Devlin et al., 2019) khắc phục hạn chế mất ngữ cảnh của mô hình túi từ bằng 12 tầng Transformer Encoder sử dụng cơ chế Self-Attention hai chiều. Vector biểu diễn ẩn tại token đại diện toàn câu ",
        ("h", {"italic": True}), ("[CLS]", {"sub": True}),
        " (chiều ẩn d = 768 ở biến thể ",
        ("bert-base-uncased", {"italic": True}),
        " gồm 110 triệu tham số) được chiếu qua lớp tuyến tính và chuẩn hóa Softmax để tạo phân phối xác suất trên 4 chuyên mục:"
    ])

    add_equation(
        doc,
        [
            ("P(y = c | x) = exp(w", {"italic": True}), ("c", {"sub": True, "italic": True}),
            ("ᵀ h", {"italic": True}), ("[CLS]", {"sub": True}),
            (" + b", {"italic": True}), ("c", {"sub": True, "italic": True}),
            (") / ∑", {"italic": True}), ("k ∈ Y", {"sub": True, "italic": True}),
            (" exp(w", {"italic": True}), ("k", {"sub": True, "italic": True}),
            ("ᵀ h", {"italic": True}), ("[CLS]", {"sub": True}),
            (" + b", {"italic": True}), ("k", {"sub": True, "italic": True}),
            (")", {"italic": True}),
        ],
        "3.2",
    )

    add_body_p(doc, [
        "Trong thiết lập đối chuẩn của Baban et al. (2025, mục 4.3.2, tr. 10), ",
        ("bert-base-uncased", {"italic": True}),
        " được tinh chỉnh toàn bộ tham số qua 5 epoch trên NVIDIA Tesla V100 GPU (lr = 2×10⁻⁵, batch size = 32, tối ưu Adam với β₁ = 0,9, β₂ = 0,999, lịch giảm tuyến tính với 10% bước warmup)."
    ])

    add_heading_block(doc, "3.2.3. Khung cộng tác đa tác tử Multi-Agent BERT", level=3)
    add_body_p(doc, [
        "Mở rộng trên nền Standard BERT, ",
        ("Baban et al. (2025, mục 3.4–3.5, tr. 5–8)", {"bold": True}),
        " thiết lập cơ chế leo thang theo ngưỡng tin cậy τ = 0,7: các mẫu có độ tin cậy sơ cấp c_{BERT} < τ được chuyển cho 5 tác tử (Lexical, Contextual, Logic với 50 luật regex, Consensus và Explainability). Tác tử đồng thuận (Consensus Agent) tổng hợp dự đoán và độ tin cậy cuối cùng từ M = 3 tác tử phân tích theo công thức bỏ phiếu có trọng số:"
    ])

    add_equation(
        doc,
        [
            ("y", {"italic": True}), ("final", {"sub": True}),
            (" = arg max", {"italic": True}), ("y ∈ Y", {"sub": True, "italic": True}),
            (" ∑", {"italic": True}), ("j=1..M", {"sub": True, "italic": True}),
            (" δ(y", {"italic": True}), ("j", {"sub": True, "italic": True}),
            (" = y) · w", {"italic": True}), ("j", {"sub": True, "italic": True}),
            (" · c", {"italic": True}), ("j", {"sub": True, "italic": True}),
            ("   ;   E[Acc] = P(c", {"italic": True}), ("BERT", {"sub": True}),
            (" ≥ τ)·Acc", {"italic": True}), ("BERT", {"sub": True}),
            (" + P(c", {"italic": True}), ("BERT", {"sub": True}),
            (" < τ)·Acc", {"italic": True}), ("MA", {"sub": True}),
        ],
        "3.3",
    )

    # 3.3 Kiến trúc đề xuất RAG-LLM và nguyên mẫu thực nghiệm
    add_heading_block(doc, "3.3. Kiến trúc đề xuất RAG-LLM và nguyên mẫu thực nghiệm ngoại tuyến", level=2)

    add_heading_block(doc, "3.3.1. Kiến trúc tổng thể hai pha của hệ thống", level=3)
    add_body_p(doc, [
        "Nhằm khắc phục nhu cầu tinh chỉnh tốn kém GPU của BERT/Multi-Agent BERT và nhược điểm tri thức tĩnh, ảo giác của LLM Zero-shot, kiến trúc RAG-LLM kết hợp kho tri thức truy xuất được lập chỉ mục từ tập huấn luyện với bộ suy luận theo ngữ cảnh (In-Context Few-Shot Reasoning). Hình 3.1 minh họa toàn bộ luồng xử lý hai pha và cách ánh xạ vào nguyên mẫu dòng lệnh ",
        ("main.py", {"italic": True}),
        "."
    ])

    if fig1_path and os.path.exists(fig1_path):
        add_figure(
            doc,
            fig1_path,
            "Hình 3.1: Kiến trúc hệ thống phân loại tin tức RAG-LLM hai pha và nguyên mẫu thực thi ngoại tuyến trong main.py.",
            width_cm=15.4,
        )

    add_heading_block(doc, "3.3.2. Mô-đun truy xuất tri thức Okapi BM25 và mở rộng tìm kiếm vector dày", level=3)
    add_body_p(doc, [
        "Theo mô hình tạo sinh tăng cường truy xuất tổng quát của ",
        ("Lewis et al. (2020)", {"bold": True}),
        ", Pha 1 giữ vai trò tìm kiếm bằng chứng ngữ cảnh từ kho tri thức D gồm 120.000 bài báo gán nhãn chuẩn. Để nguyên mẫu ",
        ("main.py", {"italic": True}),
        " chạy độc lập bằng Python chuẩn trên CPU mà không phụ thuộc GPU hay thư viện ngoài, lớp ",
        ("RAGKnowledgeRetriever", {"bold": True}),
        " cài đặt thuật toán xếp hạng xác suất ",
        ("Okapi BM25", {"bold": True}),
        " (Robertson và Zaragoza, 2009) với cặp tham số chuẩn ",
        ("k₁ = 1,5", {"bold": True}),
        " và ",
        ("b = 0,75", {"bold": True}),
        ":"
    ])

    add_equation(
        doc,
        [
            ("IDF(w) = log( (N − n", {"italic": True}), ("w", {"sub": True, "italic": True}),
            (" + 0,5) / (n", {"italic": True}), ("w", {"sub": True, "italic": True}),
            (" + 0,5) + 1,0 )", {"italic": True}),
        ],
        "3.4",
    )

    add_equation(
        doc,
        [
            ("Score", {"italic": True}), ("BM25", {"sub": True}),
            ("(Q, d) = ∑", {"italic": True}), ("w ∈ Q", {"sub": True, "italic": True}),
            (" IDF(w) · [ tf(w, d)·(1,5 + 1) ] / [ tf(w, d) + 1,5·(0,25 + 0,75 · |d|/avgdl) ]", {"italic": True}),
        ],
        "3.5",
    )

    add_body_p(doc, [
        "Nhằm cho phép đánh giá toàn bộ 7.600 mẫu kiểm thử trực tiếp trên CPU với thời gian hợp lý, ",
        ("RAGKnowledgeRetriever", {"italic": True}),
        " được tối ưu bằng cách ",
        ("tiền tính trọng số đóng góp của từng cặp (doc_id, tf)", {"bold": True}),
        " ngay tại bước lập chỉ mục ",
        ("index_corpus()", {"italic": True}),
        " kết hợp ",
        ("heapq.nlargest(top_k)", {"italic": True}),
        " khi truy xuất — hoàn toàn tương đương về mặt toán học với công thức (3.4)–(3.5). Trong hệ thống sản xuất quy mô lớn có GPU, nhánh truy xuất thưa BM25 này có thể ghép nối song song với nhánh tìm kiếm vector dày (Dense Retrieval dùng Bi-Encoder và FAISS) để bắt cả trường hợp đồng nghĩa không trùng từ khóa."
    ])

    add_heading_block(doc, "3.3.3. Thiết kế lời nhắc tăng cường định dạng JSON", level=3)
    add_body_p(doc, [
        "Phương thức ",
        ("construct_augmented_prompt()", {"italic": True}),
        " trong ",
        ("main.py", {"italic": True}),
        " đóng gói bản tin truy vấn cùng Top-k bài báo tham chiếu (gồm tiêu đề, tóm tắt, nhãn chuẩn và điểm BM25) thành một lời nhắc tăng cường có cấu trúc chặt chẽ, ép buộc đầu ra chỉ chọn một trong bốn nhãn hợp lệ theo schema JSON:"
    ])

    add_cli_block(
        doc,
        "Mẫu Augmented System Prompt được tạo bởi construct_augmented_prompt() trong main.py:",
        """=== CHỈ DẪN HỆ THỐNG (SYSTEM PROMPT) ===
Bạn là chuyên gia phân loại văn bản báo chí quốc tế.
Dưới đây là các bài báo mẫu tương đồng nhất được truy xuất từ cơ sở tri thức AG News:

[Bài tham chiếu #1]
• Tiêu đề: <ctx['title']>
• Tóm tắt: <ctx['description']>
• Chuyên mục chuẩn: <ctx['label_name']> (BM25 Score: <ctx['score']>)
... (lặp lại đến Bài tham chiếu #k, mặc định k = 5)

=== BẢN TIN CẦN PHÂN LOẠI ===
Tiêu đề: <query_title>
Nội dung: <query_desc>

=== YÊU CẦU ĐẦU RA ===
Dựa vào ngữ cảnh các bài báo mẫu trên, hãy xác định chính xác chuyên mục của bản tin.
Chỉ chọn duy nhất 1 trong 4 nhãn chuẩn: [World, Sports, Business, Sci/Tech].
Định dạng JSON:
{
  "predicted_label": "<Nhãn>",
  "confidence": "<0.0 - 1.0>",
  "reasoning": "<Lý do phân loại đối chiếu với ngữ cảnh mẫu>"
}""",
    )

    add_heading_block(doc, "3.3.4. Suy luận theo ngữ cảnh và cơ chế thực thi trong nguyên mẫu main.py", level=3)
    add_body_p(doc, [
        "Trong pha suy luận, để đo tách bạch đóng góp của bản thân bước truy xuất BM25 so với bộ luật phân giải ngữ nghĩa trong nguyên mẫu ngoại tuyến, tiểu luận đánh giá song song hai biến thể thực thi trên ",
        ("main.py", {"italic": True}),
        ":"
    ])
    add_bullet_p(
        doc,
        "1. Okapi BM25 thuần (RAGReasoningEngine.classify_pure_bm25): ",
        "Thực hiện bỏ phiếu có trọng số suy giảm theo thứ hạng truy xuất r ∈ {0, ..., k−1} của k tài liệu mẫu, hoàn toàn không dùng từ khóa hay luật thủ công:"
    )

    add_equation(
        doc,
        [
            ("Vote", {"italic": True}), ("BM25", {"sub": True}),
            ("(c) = ∑", {"italic": True}), ("r=0..k−1", {"sub": True, "italic": True}),
            (" 𝕀(y", {"italic": True}), ("π(r+1)", {"sub": True, "italic": True}),
            (" = c) · [ Score", {"italic": True}), ("BM25", {"sub": True}),
            ("(x, d", {"italic": True}), ("π(r+1)", {"sub": True, "italic": True}),
            (") / √(r + 1) ]", {"italic": True}),
        ],
        "3.6",
    )

    add_bullet_p(
        doc,
        "2. BM25 + RAGReasoningEngine (RAGReasoningEngine.classify): ",
        "Mô phỏng hành vi In-Context Few-Shot Reasoning ngoại tuyến bằng cách khởi tạo điểm nền 5,0 cho bốn lớp, cộng thêm 1,5 × Vote_{BM25}(c) từ Top-k bài báo truy xuất, cộng trọng số từ khóa đặc thù của 4 chuyên mục (+12,0 cho nhóm 12 từ Sci/Tech; +14,0 cho nhóm 12 từ Business; +20,0 cho nhóm 12 từ Sports; +16,0 cho nhóm 11 từ World), và áp dụng luật phân giải ranh giới cộng +45,0 điểm cho lớp Business khi bản tin đồng thời xuất hiện cả tín hiệu công nghệ lẫn tài chính chứng khoán."
    )

    add_callout_box(
        doc,
        "Minh bạch phạm vi giữa nguyên mẫu ngoại tuyến (main.py) và LLM API đầy đủ",
        [
            "Do môi trường kiểm thử chuẩn của chương trình main.py chỉ sử dụng Python Standard Library (không cần khóa API trả phí hay GPU), tầng suy luận RAGReasoningEngine hoạt động như một bộ mô phỏng suy luận heuristic trên bằng chứng truy xuất BM25 thay vì gọi trực tiếp một LLM nhiều tỷ tham số qua mạng. Vì vậy, mọi kết quả đo lường thực nghiệm trong Chương 4 đều được gán đúng tên cấu hình đã chạy thật trên 7.600 mẫu (Naive Bayes, Okapi BM25 thuần, BM25 + RAGReasoningEngine), không ngoại suy hay giả định số liệu cho thành phần LLM API chưa thực thi."
        ],
        bg_hex="FFFBEB",
        border_hex="D97706",
    )

    # 3.4 Bảng so sánh lý thuyết
    add_heading_block(doc, "3.4. Đối chiếu đặc tính lý thuyết các hướng tiếp cận", level=2)
    add_styled_table(
        doc,
        caption="Bảng 3.1: So sánh đặc tính lý thuyết giữa các phương pháp phân loại văn bản xem xét trong tiểu luận",
        headers=["Phương pháp", "Cơ chế biểu diễn", "Yêu cầu huấn luyện / GPU", "Khả năng giải thích", "Cập nhật tri thức mới", "Rủi ro đầu ra phi chuẩn"],
        rows=[
            ["Multinomial Naive Bayes", "Túi từ độc lập xác suất + Laplace", "Nhẹ (CPU <5 giây)", "Hạn chế (log-odds từ đơn)", "Phải đếm lại kho mẫu", "0% (tập lớp đóng)"],
            ["Standard BERT (Base)", "Self-Attention 2 chiều (110M)", "Cao (GPU, tinh chỉnh 5 epochs)", "Rất thấp (hộp đen)", "Phải fine-tune lại", "0% (tầng Softmax đóng)"],
            ["Multi-Agent BERT (2025)", "BERT + Ngưỡng τ + 5 Tác tử", "Cao (GPU cho BERT nền)", "Trung bình–Cao (Explain Agent)", "Sửa luật / fine-tune lại", "0% (tập lớp đóng)"],
            ["RAG-LLM (Kiến trúc tổng quát)", "Truy xuất BM25/Dense + Prompt JSON", "Không cần fine-tune (Training-free)", "Rất cao (bằng chứng + lý luận)", "Tức thì (cập nhật chỉ mục)", "Thấp nếu ép JSON + Fallback"],
            ["BM25 + RAG Engine (main.py)", "Okapi BM25 + Heuristic ngoại tuyến", "Không GPU (CPU thuần Python)", "Cao (Top-k mẫu + lý do mẫu)", "Tức thì (lập chỉ mục ~8,5s)", "0% (tập lớp đóng)"],
        ],
        col_widths_cm=[3.2, 3.1, 2.5, 2.5, 2.4, 2.3],
        highlight_substr="BM25 + RAG Engine",
        font_size=9.5,
    )
