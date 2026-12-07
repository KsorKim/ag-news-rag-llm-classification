# -*- coding: utf-8 -*-
"""
tieu_luan_moi/sec2_problem.py
Chương 2: Phát biểu bài toán
"""

from tieu_luan_moi.docx_utils import (
    add_heading_block,
    add_body_p,
    add_bullet_p,
    add_equation,
    add_callout_box,
    add_styled_table,
)


def build_sec2(doc):
    add_heading_block(doc, "2. Phát biểu bài toán", level=1)

    # 2.1 Định nghĩa hình thức hóa
    add_heading_block(doc, "2.1. Định nghĩa hình thức hóa bài toán phân loại tin tức", level=2)
    add_body_p(doc, [
        "Xét bài toán phân loại văn bản tin tức đơn nhãn đa lớp (Single-Label Multi-Class News Classification). Mỗi bản tin đầu vào ",
        ("x", {"italic": True, "bold": True}),
        " thuộc không gian văn bản tự nhiên ",
        ("X", {"italic": True}),
        " được biểu diễn bởi cặp thông tin ",
        ("x = (t, s)", {"italic": True}),
        ", trong đó ",
        ("t", {"italic": True}),
        " là tiêu đề bản tin (Title) ngắn gọn và ",
        ("s", {"italic": True}),
        " là đoạn tóm tắt nội dung (Description) mô tả bối cảnh sự kiện. Tập nhãn chuyên mục mục tiêu ",
        ("Y", {"italic": True}),
        " gồm ",
        ("|Y| = C = 4", {"italic": True}),
        " lớp rời rạc và loại trừ lẫn nhau theo chuẩn AG News:"
    ])

    add_equation(
        doc,
        [
            ("Y = {y", {"italic": True}), ("1", {"sub": True}),
            (", y", {"italic": True}), ("2", {"sub": True}),
            (", y", {"italic": True}), ("3", {"sub": True}),
            (", y", {"italic": True}), ("4", {"sub": True}),
            ("} = {World, Sports, Business, Sci/Tech}", {"italic": True}),
        ],
        "2.1",
    )

    add_body_p(doc, [
        "Hệ thống đồng thời được cung cấp một cơ sở tri thức lịch sử đã gán nhãn (Knowledge Base) ký hiệu là ",
        ("D = {(d", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (", y", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (")}", {"italic": True}), ("i=1..N", {"sub": True, "italic": True}),
        " với ",
        ("N = 120.000", {"bold": True}),
        " bài báo huấn luyện, trong đó mỗi tài liệu ",
        ("d", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (" = (t", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (", s", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (")", {"italic": True}),
        " gắn với nhãn chuẩn ",
        ("y", {"italic": True}), ("i", {"sub": True, "italic": True}),
        (" ∈ Y", {"italic": True}),
        ". Khác với các bộ phân loại tham số cổ điển chỉ nén toàn bộ thông tin của ",
        ("D", {"italic": True}),
        " vào ma trận trọng số ",
        ("θ", {"italic": True}),
        " trong pha huấn luyện, mô hình tăng cường truy xuất (RAG) duy trì ",
        ("D", {"italic": True}),
        " dưới dạng bộ nhớ phi tham số (Non-parametric Memory) được đánh chỉ mục để tra cứu trực tiếp tại thời điểm suy luận."
    ])
    add_body_p(doc, [
        "Với mỗi bản tin kiểm thử chưa biết nhãn ",
        ("x ∈ X", {"italic": True}),
        ", bài toán đặt mục tiêu tìm ánh xạ quyết định ",
        ("f : X × P(D) → Y", {"italic": True}),
        " sao cho nhãn dự đoán ",
        ("ŷ = f(x, D)", {"italic": True}),
        " trùng khớp với nhãn thực tế ",
        ("y*", {"italic": True}),
        " với xác suất kỳ vọng cao nhất, đồng thời truy xuất được tập bằng chứng ",
        ("R", {"italic": True}), ("k", {"sub": True, "italic": True}), ("(x) ⊂ D", {"italic": True}),
        " hỗ trợ giải thích kết quả."
    ])

    # 2.2 Hình thức hóa quy trình 2 pha
    add_heading_block(doc, "2.2. Hình thức hóa quy trình hai pha truy xuất và phân loại tăng cường", level=2)
    add_body_p(doc, [
        "Kế thừa khung ba bước Indexing – Retrieval – Generation được hệ thống hóa bởi Wang et al. (2025, Fig. 3, tr. 10), quy trình suy luận cho một bản tin mới ",
        ("x", {"italic": True}),
        " được tách thành hai pha nối tiếp nhau."
    ])

    add_heading_block(doc, "2.2.1. Pha truy xuất ngữ cảnh", level=3)
    add_body_p(doc, [
        "Cho hàm đo độ tương đồng ",
        ("Sim(x, d", {"italic": True}), ("i", {"sub": True, "italic": True}), (")", {"italic": True}),
        " giữa bản tin truy vấn ",
        ("x", {"italic": True}),
        " và mỗi bài báo ",
        ("d", {"italic": True}), ("i", {"sub": True, "italic": True}), (" ∈ D", {"italic": True}),
        ". Pha 1 trích xuất tập hợp ",
        ("R", {"italic": True}), ("k", {"sub": True, "italic": True}), ("(x)", {"italic": True}),
        " gồm ",
        ("k", {"italic": True}),
        " tài liệu tham chiếu có điểm tương đồng cao nhất:"
    ])

    add_equation(
        doc,
        [
            ("R", {"italic": True}), ("k", {"sub": True, "italic": True}),
            ("(x) = arg max", {"italic": True}), ("(k)", {"sup": True, "italic": True}),
            ("  ", {}),
            ("d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (" ∈ D  Sim(x, d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (") = {(d", {"italic": True}), ("π(1)", {"sub": True, "italic": True}),
            (", y", {"italic": True}), ("π(1)", {"sub": True, "italic": True}),
            ("), ..., (d", {"italic": True}), ("π(k)", {"sub": True, "italic": True}),
            (", y", {"italic": True}), ("π(k)", {"sub": True, "italic": True}),
            (")}", {"italic": True}),
        ],
        "2.2",
    )

    add_body_p(doc, [
        "Tùy theo phương pháp biểu diễn, ",
        ("Sim(x, d", {"italic": True}), ("i", {"sub": True, "italic": True}), (")", {"italic": True}),
        " có thể dùng tích vô hướng chuẩn hóa (Cosine Similarity) trên không gian nhúng dày ",
        ("f", {"italic": True}), ("θ", {"sub": True, "italic": True}), ("(x) ∈ ℝ", {"italic": True}), ("m", {"sup": True, "italic": True}),
        " theo công thức (2.3), hoặc sử dụng hàm xếp hạng thưa xác suất ",
        ("Okapi BM25", {"bold": True}),
        " trên tập từ khóa chuẩn hóa ",
        ("Q(x)", {"italic": True}),
        " theo công thức (2.4) như được hiện thực hóa trực tiếp trong ",
        ("main.py", {"italic": True}),
        ":"
    ])

    add_equation(
        doc,
        [
            ("Sim", {"italic": True}), ("Dense", {"sub": True}),
            ("(x, d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (") = (z", {"italic": True}), ("x", {"sub": True, "italic": True}),
            (" · z", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (") / (||z", {"italic": True}), ("x", {"sub": True, "italic": True}),
            ("|| · ||z", {"italic": True}), ("i", {"sub": True, "italic": True}),
            ("||)", {"italic": True}),
        ],
        "2.3",
    )

    add_equation(
        doc,
        [
            ("Sim", {"italic": True}), ("BM25", {"sub": True}),
            ("(x, d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (") = ∑", {"italic": True}), ("w ∈ Q(x)", {"sub": True, "italic": True}),
            (" IDF(w) · [ tf(w, d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (")·(k", {"italic": True}), ("1", {"sub": True}),
            ("+1) ] / [ tf(w, d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            (") + k", {"italic": True}), ("1", {"sub": True}),
            ("·(1 − b + b·|d", {"italic": True}), ("i", {"sub": True, "italic": True}),
            ("| / avgdl) ]", {"italic": True}),
        ],
        "2.4",
    )

    add_heading_block(doc, "2.2.2. Pha phân loại tăng cường theo ngữ cảnh", level=3)
    add_body_p(doc, [
        "Ở Pha 2, hàm kiến tạo lời nhắc ",
        ("Φ", {"italic": True}),
        " ghép nối chỉ dẫn hệ thống ",
        ("P", {"italic": True}), ("sys", {"sub": True}),
        ", tập bài báo mẫu vừa truy xuất ",
        ("R", {"italic": True}), ("k", {"sub": True, "italic": True}), ("(x)", {"italic": True}),
        " (đóng vai trò ví dụ minh họa động cho cơ chế In-Context Few-Shot Learning), và bản tin đầu vào ",
        ("x", {"italic": True}),
        " thành lời nhắc tăng cường ",
        ("C", {"italic": True}), ("x", {"sub": True, "italic": True}), (":", {})
    ])

    add_equation(
        doc,
        [
            ("C", {"italic": True}), ("x", {"sub": True, "italic": True}),
            (" = Φ(P", {"italic": True}), ("sys", {"sub": True}),
            (", R", {"italic": True}), ("k", {"sub": True, "italic": True}),
            ("(x), x) = [ P", {"italic": True}), ("sys", {"sub": True}),
            (" ⊕ d", {"italic": True}), ("π(1)", {"sub": True, "italic": True}),
            (": y", {"italic": True}), ("π(1)", {"sub": True, "italic": True}),
            (" ⊕ ... ⊕ d", {"italic": True}), ("π(k)", {"sub": True, "italic": True}),
            (": y", {"italic": True}), ("π(k)", {"sub": True, "italic": True}),
            (" ⊕ x ]", {"italic": True}),
        ],
        "2.5",
    )

    add_body_p(doc, [
        "Bộ suy luận (LLM trong kiến trúc đề xuất, hoặc bộ mô phỏng suy luận In-Context trong nguyên mẫu CLI ngoại tuyến) ước lượng phân phối xác suất hậu nghiệm có điều kiện trên tập nhãn hợp lệ ",
        ("Y", {"italic": True}),
        " và xuất nhãn dự đoán cuối cùng theo quy tắc cực đại hậu nghiệm:"
    ])

    add_equation(
        doc,
        [
            ("ŷ = arg max", {"italic": True}), ("y' ∈ Y", {"sub": True, "italic": True}),
            (" P(y' | C", {"italic": True}), ("x", {"sub": True, "italic": True}),
            (") = arg max", {"italic": True}), ("y' ∈ Y", {"sub": True, "italic": True}),
            (" P(y' | P", {"italic": True}), ("sys", {"sub": True}),
            (", R", {"italic": True}), ("k", {"sub": True, "italic": True}),
            ("(x), x)", {"italic": True}),
        ],
        "2.6",
    )

    # 2.3 Hàm mục tiêu
    add_heading_block(doc, "2.3. Hàm mục tiêu tối ưu đa tiêu chí", level=2)
    add_body_p(doc, [
        "Trong thực tế triển khai, việc gia tăng số lượng tài liệu tham chiếu ",
        ("k", {"italic": True}),
        " giúp bổ sung bằng chứng ngữ cảnh nhưng đồng thời làm tăng tuyến tính độ dài chuỗi lời nhắc ",
        ("|C", {"italic": True}), ("x", {"sub": True, "italic": True}), ("|", {"italic": True}),
        ", kéo theo chi phí token, độ trễ xử lý và nguy cơ nhiễu ngữ cảnh. Do đó, bài toán tối ưu hệ thống được phát biểu dưới dạng hàm mục tiêu đa tiêu chí:"
    ])

    add_equation(
        doc,
        [
            ("max", {"italic": True}), ("k, Φ, θ", {"sub": True, "italic": True}),
            ("  E", {"italic": True}), ("(x, y*) ~ D_test", {"sub": True, "italic": True}),
            (" [ 𝕀(ŷ = y*) ]  −  λ", {"italic": True}), ("1", {"sub": True}),
            ("·Cost(|C", {"italic": True}), ("x", {"sub": True, "italic": True}),
            ("|)  −  λ", {"italic": True}), ("2", {"sub": True}),
            ("·H(ŷ, Y)  −  λ", {"italic": True}), ("3", {"sub": True}),
            ("·Latency(x)", {"italic": True}),
        ],
        "2.7",
    )

    add_body_p(doc, [
        "Trong đó ",
        ("𝕀(ŷ = y*)", {"italic": True}),
        " là hàm chỉ thị độ chính xác; ",
        ("Cost(|C", {"italic": True}), ("x", {"sub": True, "italic": True}), ("|)", {"italic": True}),
        " phản ánh chi phí tính toán theo kích thước lời nhắc (bị chặn bởi giới hạn cửa sổ ngữ cảnh ",
        ("|C", {"italic": True}), ("x", {"sub": True, "italic": True}), ("| ≤ L", {"italic": True}), ("max", {"sub": True}),
        "); ",
        ("H(ŷ, Y)", {"italic": True}),
        " đo mức độ sai lệch định dạng hoặc ảo giác nhãn ngoài tập ",
        ("Y", {"italic": True}),
        "; và ",
        ("λ₁, λ₂, λ₃ ≥ 0", {"italic": True}),
        " là các trọng số cân bằng theo ràng buộc vận hành thực tế."
    ])

    # 2.4 Phân tích 4 thách thức cốt lõi
    add_heading_block(doc, "2.4. Phân tích bốn thách thức cốt lõi của bài toán", level=2)
    add_body_p(doc, [
        "Tổng hợp từ khảo sát của Wang et al. (2025), thực nghiệm của Baban et al. (2025) và đặc trưng ngôn ngữ học của tập dữ liệu AG News, bài toán phân loại tin tức đặt ra bốn thách thức trọng tâm:"
    ])
    add_bullet_p(
        doc,
        "Thách thức 1 — Giới hạn cửa sổ ngữ cảnh và nhiễu thông tin khi tăng k: ",
        "Không thể nạp toàn bộ 120.000 bài báo huấn luyện vào lời nhắc. Wang et al. (2025, mục VII.C, tr. 11) lưu ý rằng ngay cả các LLM hỗ trợ ngữ cảnh rất dài vẫn bị suy giảm khả năng tập trung khi thông tin quan trọng bị lẫn giữa chuỗi văn bản dài. Việc chọn giá trị k quá nhỏ dễ thiếu bằng chứng đối chiếu, trong khi k quá lớn làm tăng chi phí token tuyến tính và có thể kéo theo các bài báo kém liên quan."
    )
    add_bullet_p(
        doc,
        "Thách thức 2 — Tri thức tham số tĩnh và hiện tượng quên thảm khốc: ",
        "Tin tức thời sự phát sinh thực thể mới mỗi ngày (tên sản phẩm công nghệ mới, nhân vật, sự kiện địa chính trị). Các mô hình đóng băng tham số sau huấn luyện không tự cập nhật được tri thức mới; ngược lại, việc tinh chỉnh liên tục trên các LLM cỡ lớn vừa tốn tài nguyên GPU vừa tiềm ẩn rủi ro Catastrophic Forgetting (Wang et al., 2025, mục VI)."
    )
    add_bullet_p(
        doc,
        "Thách thức 3 — Ảo giác đầu ra và yêu cầu ràng buộc tập nhãn đóng: ",
        "Khác với các bộ phân lớp truyền thống có tầng Softmax cố định 4 lớp, LLM ở chế độ sinh văn bản tự do có xu hướng trả lời lan man, lặp lại đoạn văn đầu vào hoặc tự đặt tên chuyên mục ngoài tập Y (ví dụ 'Technology' hoặc 'Finance' thay vì 'Sci/Tech' hoặc 'Business' — Wang et al., 2025, mục VII.A)."
    )
    add_bullet_p(
        doc,
        "Thách thức 4 — Giao thoa ngữ nghĩa Business – Sci/Tech và nhiễu từ khóa bề mặt: ",
        "Trong báo chí quốc tế, các tin tức tài chính của tập đoàn công nghệ (Apple, Microsoft, Google, Intel) chứa dày đặc thuật ngữ kỹ thuật ('chip', 'processor', 'software') đi cùng thông tin chứng khoán ('stock', 'shares', 'Wall Street'). Không những thế, chính trong kho dữ liệu thực tế như AG News đôi khi cũng tồn tại sự bất nhất ở các bản tin ranh giới này, đòi hỏi hệ thống vừa phải có bằng chứng tiền lệ vừa cần cơ chế phân định trọng tâm sự kiện."
    )

    add_styled_table(
        doc,
        caption="Bảng 2.1: Tổng hợp bốn thách thức cốt lõi và cơ chế hóa giải trong kiến trúc nghiên cứu",
        headers=["Thách thức cốt lõi", "Biểu hiện sai lệch điển hình", "Cơ chế hóa giải tương ứng", "Cơ sở tham chiếu"],
        rows=[
            ["1. Giới hạn ngữ cảnh & chi phí token", "Không nạp được toàn bộ kho bài báo; tăng k làm đội số từ/token tuyến tính.", "Truy xuất chọn lọc Top-k (mặc định k = 5) theo điểm tương đồng Okapi BM25 / Dense Vector.", "Wang et al. (2025), Sec. VII.C"],
            ["2. Tri thức tĩnh & quên thảm khốc", "Lạc hậu trước thực thể thời sự mới; tốn GPU khi tinh chỉnh lại trọng số.", "Duy trì kho tri thức phi tham số D; chỉ cần lập chỉ mục lại bài báo mới (Training-free).", "Wang et al. (2025), Sec. VI"],
            ["3. Ảo giác & vi phạm định dạng", "Sinh nhãn ngoài tập Y hoặc văn bản không tách được nhãn chuẩn.", "Ràng buộc tập nhãn đóng Y và khuôn dạng JSON trong System Prompt + cơ chế bỏ phiếu dự phòng.", "Wang et al. (2025), Sec. VII.A"],
            ["4. Ranh giới Business vs. Sci/Tech", "Tin cổ phiếu hãng công nghệ bị gán nhầm Sci/Tech do bẫy từ khóa phần cứng.", "Đối chiếu Top-k bài báo tương đồng + phân tích từ khóa trọng tâm tài chính/công nghệ.", "Baban et al. (2025) & main.py"],
        ],
        col_widths_cm=[3.8, 4.3, 4.9, 3.0],
        font_size=10.5,
    )

    add_callout_box(
        doc,
        "Tổng kết Phần 2",
        [
            "Các phương trình (2.1)–(2.7) cho thấy bài toán phân loại tin tức hiện đại đòi hỏi cân bằng giữa độ chính xác phân loại, kích thước ngữ cảnh truy xuất k, tốc độ xử lý và tính minh bạch giải thích. Phần 3 tiếp theo trình bày chi tiết phương pháp nghiên cứu, các mô hình đối chuẩn và kiến trúc RAG-LLM cùng nguyên mẫu thực thi trong main.py."
        ],
    )
