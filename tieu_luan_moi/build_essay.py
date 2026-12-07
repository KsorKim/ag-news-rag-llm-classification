# -*- coding: utf-8 -*-
"""
tieu_luan_moi/build_essay.py
Tạo tiểu luận hoàn chỉnh mới độc lập tại thư mục gốc:
  - Tiểu luận - Phân loại văn bản tin tức RAG-LLM.docx
  - Tiểu luận - Phân loại văn bản tin tức RAG-LLM.pdf
Đồng bộ số trang Mục lục 100% bằng Microsoft Word COM + PyMuPDF.
"""

import os
import sys
import json
import docx

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from tieu_luan_moi.docx_utils import (
    configure_document_styles,
    build_cover_page,
    build_front_matter,
    start_main_content_section,
    convert_docx_to_pdf_via_word,
    detect_heading_pages_in_pdf,
)
from tieu_luan_moi.sec1_intro import build_sec1
from tieu_luan_moi.sec2_problem import build_sec2
from tieu_luan_moi.sec3_methodology import build_sec3
from tieu_luan_moi.sec4_experiments import build_sec4
from tieu_luan_moi.sec5_conclusion import build_sec5

TOPIC_TITLE = (
    "PHÂN LOẠI VĂN BẢN TIN TỨC DỰA TRÊN MÔ HÌNH NGÔN NGỮ LỚN "
    "TĂNG CƯỜNG TRUY XUẤT (RAG-LLM) VÀ HỌC THEO NGỮ CẢNH"
)

ABBREVIATIONS = [
    ["AI", "Artificial Intelligence", "Trí tuệ nhân tạo"],
    ["BERT", "Bidirectional Encoder Representations from Transformers", "Mô hình mã hóa hai chiều Transformer"],
    ["BM25", "Best Matching 25 (Okapi BM25)", "Thuật toán xếp hạng truy xuất văn bản xác suất"],
    ["CLI", "Command-Line Interface", "Giao diện dòng lệnh tương tác trên Terminal"],
    ["CoT", "Chain-of-Thought", "Chuỗi suy luận từng bước trong LLM"],
    ["DL", "Deep Learning", "Học sâu"],
    ["FAISS", "Facebook AI Similarity Search", "Thư viện tìm kiếm tương đồng vector dày"],
    ["IDF", "Inverse Document Frequency", "Nghịch đảo tần suất tài liệu"],
    ["JSON", "JavaScript Object Notation", "Định dạng dữ liệu có cấu trúc chuẩn"],
    ["LLM", "Large Language Model", "Mô hình ngôn ngữ lớn"],
    ["NLP", "Natural Language Processing", "Xử lý ngôn ngữ tự nhiên"],
    ["RAG", "Retrieval-Augmented Generation", "Tạo sinh tăng cường truy xuất tri thức"],
    ["TC", "Text Classification", "Phân loại văn bản"],
]

TABLES_LIST = [
    ("Bảng 1.1", "Đối chiếu năng lực giải quyết các thách thức phân loại văn bản giữa Deep Learning truyền thống và LLMs (theo Table I, Wang et al., 2025)."),
    ("Bảng 1.2", "Tổng hợp kết quả thực nghiệm đa tập dữ liệu của Baban et al. (2025, Table 1)."),
    ("Bảng 2.1", "Tổng hợp bốn thách thức cốt lõi và cơ chế hóa giải trong kiến trúc nghiên cứu."),
    ("Bảng 3.1", "So sánh đặc tính lý thuyết giữa các phương pháp phân loại văn bản xem xét trong tiểu luận."),
    ("Bảng 4.1", "Thống kê định lượng theo 4 chuyên mục trên tập Train (120.000 mẫu) và Test (7.600 mẫu) của AG News."),
    ("Bảng 4.2", "Top từ khóa tần suất cao nhất trên Train (120.000 mẫu) và mẫu bản tin thực tế trích từ test.csv."),
    ("Bảng 4.3", "Cấu hình siêu tham số và nguồn thực thi của 5 mô hình/cấu hình đối chiếu."),
    ("Bảng 4.4", "Hiệu năng chi tiết theo chuyên mục của 3 cấu hình thực đo trên đủ 7.600 mẫu test.csv."),
    ("Bảng 4.5", "Ma trận nhầm lẫn 4×4 thực đo trên 7.600 mẫu test.csv của Naive Bayes và BM25 + RAGReasoningEngine (k = 5)."),
    ("Bảng 4.6", "Tổng hợp đối chiếu 5 mô hình/cấu hình trên bộ dữ liệu AG News."),
    ("Bảng 4.7", "Kết quả Ablation Study đo thật trên 7.600 mẫu test.csv theo siêu tham số k ∈ {1, 3, 5, 7, 10}."),
    ("Bảng 4.8", "Tổng hợp kết quả đối đầu trên 4 ca thử nghiệm của python main.py --demo."),
]

FIGURES_LIST = [
    ("Hình 3.1", "Kiến trúc hệ thống phân loại tin tức RAG-LLM hai pha và nguyên mẫu thực thi ngoại tuyến trong main.py."),
    ("Hình 4.1", "Phân bố số lượng mẫu cân bằng tuyệt đối và phân phối độ dài văn bản theo 4 chủ đề của bộ dữ liệu AG News."),
    ("Hình 4.2", "Ma trận nhầm lẫn đo trực tiếp trên toàn bộ 7.600 mẫu test.csv (Naive Bayes vs. BM25 + RAGReasoningEngine)."),
    ("Hình 4.3", "Đối chiếu Accuracy và Macro-F1 giữa 3 cấu hình thực đo CLI và 2 mô hình công bố trong Baban et al. (2025)."),
    ("Hình 4.4", "Khảo sát thực đo trên 7.600 mẫu theo k ∈ {1, 3, 5, 7, 10} (Accuracy và Độ dài Augmented Prompt)."),
]

TOC_STRUCTURE = [
    (1, "DANH MỤC CÁC TỪ VIẾT TẮT"),
    (1, "DANH MỤC BẢNG BIỂU VÀ HÌNH VẼ"),
    (1, "1. Giới thiệu chung"),
    (2, "1.1. Bối cảnh và bài toán phân loại văn bản tin tức"),
    (2, "1.2. Động lực và tính cấp thiết của đề tài"),
    (2, "1.3. Tổng quan các nghiên cứu liên quan"),
    (3, "1.3.1. Khảo sát toàn diện về mô hình ngôn ngữ lớn trong phân loại văn bản (Wang et al., 2025)"),
    (3, "1.3.2. Khung cộng tác đa tác tử kết hợp BERT (Baban et al., 2025)"),
    (3, "1.3.3. Tình hình nghiên cứu phân loại văn bản tiếng Việt"),
    (2, "1.4. Đóng góp chính và cấu trúc của tiểu luận"),
    (1, "2. Phát biểu bài toán"),
    (2, "2.1. Định nghĩa hình thức hóa bài toán phân loại tin tức"),
    (2, "2.2. Hình thức hóa quy trình hai pha truy xuất và phân loại tăng cường"),
    (3, "2.2.1. Pha truy xuất ngữ cảnh"),
    (3, "2.2.2. Pha phân loại tăng cường theo ngữ cảnh"),
    (2, "2.3. Hàm mục tiêu tối ưu đa tiêu chí"),
    (2, "2.4. Phân tích bốn thách thức cốt lõi của bài toán"),
    (1, "3. Phương pháp nghiên cứu"),
    (2, "3.1. Quy trình tiền xử lý văn bản và chuẩn hóa từ vựng"),
    (2, "3.2. Cơ sở toán học các mô hình đối chuẩn"),
    (3, "3.2.1. Mô hình xác suất Naive Bayes đa thức"),
    (3, "3.2.2. Mô hình mã hóa hai chiều BERT tiền huấn luyện"),
    (3, "3.2.3. Khung cộng tác đa tác tử Multi-Agent BERT"),
    (2, "3.3. Kiến trúc đề xuất RAG-LLM và nguyên mẫu thực nghiệm ngoại tuyến"),
    (3, "3.3.1. Kiến trúc tổng thể hai pha của hệ thống"),
    (3, "3.3.2. Mô-đun truy xuất tri thức Okapi BM25 và mở rộng tìm kiếm vector dày"),
    (3, "3.3.3. Thiết kế lời nhắc tăng cường định dạng JSON"),
    (3, "3.3.4. Suy luận theo ngữ cảnh và cơ chế thực thi trong nguyên mẫu main.py"),
    (2, "3.4. Đối chiếu đặc tính lý thuyết các hướng tiếp cận"),
    (1, "4. Thực nghiệm và đánh giá"),
    (2, "4.1. Bộ dữ liệu thực nghiệm"),
    (2, "4.2. Các thước đo đánh giá"),
    (2, "4.3. Thiết lập thực nghiệm"),
    (2, "4.4. Kết quả và thảo luận"),
    (3, "4.4.1. Kết quả thực đo chi tiết trên toàn bộ 7.600 mẫu kiểm thử AG News"),
    (3, "4.4.2. Phân tích ma trận nhầm lẫn và ranh giới lớp Business – Sci/Tech"),
    (3, "4.4.3. Đối chiếu toàn diện 5 mô hình trên bộ dữ liệu AG News"),
    (3, "4.4.4. Khảo sát thành phần siêu tham số k (Ablation Study)"),
    (3, "4.4.5. Phân tích 4 ca thử nghiệm trực tiếp (--demo) và đánh đổi chi phí – độ trễ"),
    (1, "5. Kết luận"),
    (2, "5.1. Tổng kết kết quả đạt được"),
    (2, "5.2. Các hạn chế hiện tại của nghiên cứu"),
    (2, "5.3. Hướng nghiên cứu và phát triển tương lai"),
    (1, "Tài liệu tham khảo"),
    (1, "Phụ lục: Hướng dẫn cài đặt và thực thi chương trình dòng lệnh (main.py)"),
]


def assemble_document(output_docx, res, page_map=None):
    doc = docx.Document()
    configure_document_styles(doc)

    build_cover_page(doc, TOPIC_TITLE)

    toc_entries = []
    for lvl, title in TOC_STRUCTURE:
        p_lbl = page_map.get(title, "...") if page_map else "..."
        toc_entries.append((lvl, title, p_lbl))

    build_front_matter(doc, toc_entries, ABBREVIATIONS, TABLES_LIST, FIGURES_LIST)
    start_main_content_section(doc)

    charts_dir = os.path.join(BASE_DIR, "charts")
    chart_paths = {
        "fig1": os.path.join(charts_dir, "fig1_rag_architecture.png"),
        "fig2": os.path.join(charts_dir, "fig2_dataset_distribution.png"),
        "fig3": os.path.join(charts_dir, "fig3_confusion_matrices.png"),
        "fig4": os.path.join(charts_dir, "fig4_model_comparison.png"),
        "fig5": os.path.join(charts_dir, "fig5_ablation_k.png"),
    }

    build_sec1(doc)
    build_sec2(doc)
    build_sec3(doc, fig1_path=chart_paths["fig1"])
    build_sec4(doc, res=res, chart_paths=chart_paths)
    build_sec5(doc, res=res)

    doc.save(output_docx)


def main():
    json_path = os.path.join(BASE_DIR, "exp_results.json")
    with open(json_path, "r", encoding="utf-8") as f:
        res = json.load(f)

    out_docx = os.path.join(ROOT_DIR, "Tiểu luận - Phân loại văn bản tin tức RAG-LLM.docx")
    out_pdf = os.path.join(ROOT_DIR, "Tiểu luận - Phân loại văn bản tin tức RAG-LLM.pdf")

    print("[1/4] Khởi tạo bản nháp (Pass 1)...")
    assemble_document(out_docx, res, page_map=None)

    print("[2/4] Xuất PDF qua Word COM để đọc số trang thực tế của từng đề mục...")
    convert_docx_to_pdf_via_word(out_docx, out_pdf)
    total_pages_1, main_start_idx, page_map = detect_heading_pages_in_pdf(out_pdf, TOC_STRUCTURE)
    print(f"      -> Pass 1: Tổng trang PDF = {total_pages_1} (Phần chính bắt đầu từ trang vật lý {main_start_idx + 1}).")

    print("[3/4] Tái tạo DOCX (Pass 2) với Mục lục đồng bộ 100%...")
    assemble_document(out_docx, res, page_map=page_map)

    print("[4/4] Xuất PDF cuối cùng & kiểm chứng ổn định số trang...")
    convert_docx_to_pdf_via_word(out_docx, out_pdf)
    total_pages_2, _, page_map_2 = detect_heading_pages_in_pdf(out_pdf, TOC_STRUCTURE)

    if page_map_2 != page_map:
        print("      -> Phát hiện xê dịch trang Mục lục, đồng bộ lại Pass 3...")
        assemble_document(out_docx, res, page_map=page_map_2)
        convert_docx_to_pdf_via_word(out_docx, out_pdf)
        total_pages_2, _, page_map_2 = detect_heading_pages_in_pdf(out_pdf, TOC_STRUCTURE)

    print("=" * 72)
    print("[HOÀN TẤT] Đã tạo tiểu luận mới thành công:")
    print(f"  DOCX: {out_docx} ({os.path.getsize(out_docx):,} bytes)")
    print(f"  PDF:  {out_pdf} ({os.path.getsize(out_pdf):,} bytes, {total_pages_2} trang)")
    print("=" * 72)


if __name__ == "__main__":
    main()
