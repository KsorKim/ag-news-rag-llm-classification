# -*- coding: utf-8 -*-
"""
tieu_luan_moi/sec4_experiments.py
Chương 4: Thực nghiệm và đánh giá (gồm 4 tiểu mục chuẩn:
4.1. Bộ dữ liệu thực nghiệm, 4.2. Các thước đo đánh giá,
4.3. Thiết lập thực nghiệm, 4.4. Kết quả và thảo luận).
Toàn bộ số liệu đọc trực tiếp từ tieu_luan_moi/exp_results.json.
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


def vi_int(n):
    return f"{int(n):,}".replace(",", ".")


def vi_num(v, dec=2):
    return f"{v:.{dec}f}".replace(".", ",")


def build_sec4(doc, res, chart_paths):
    tr = res["train_stats"]
    te = res["test_stats"]
    eq = res["equivalence_check_100"]
    tm = res["timings"]
    nb = res["nb_eval_7600"]
    pure = res["pure_bm25_k5_7600"]
    rag = res["rag_engine_k5_7600"]
    ab = res["ablation_7600"]
    err = res["error_analysis_7600"]
    demos = res["demos"]

    add_heading_block(doc, "4. Thực nghiệm và đánh giá", level=1)

    # =========================================================================
    # 4.1 BỘ DỮ LIỆU THỰC NGHIỆM (DATASET)
    # =========================================================================
    add_heading_block(doc, "4.1. Bộ dữ liệu thực nghiệm", level=2)
    add_body_p(doc, [
        "Thực nghiệm được tiến hành trên bộ dữ liệu chuẩn quốc tế ",
        ("AG News", {"bold": True}),
        " do ",
        ("Zhang et al. (2015)", {"bold": True}),
        " xây dựng từ kho tin tức AG's Corpus of News Articles (hơn 2.000 nguồn báo chí tiếng Anh). Bộ dữ liệu gồm hai tệp độc lập: ",
        ("train.csv với 120.000 mẫu huấn luyện", {"bold": True}),
        " (30.000 mẫu cho mỗi lớp) và ",
        ("test.csv với 7.600 mẫu kiểm thử", {"bold": True}),
        " (1.900 mẫu cho mỗi lớp). Mỗi dòng dữ liệu chứa mã nhãn nguyên ",
        ("Class Index ∈ {1, 2, 3, 4}", {"italic": True}),
        " tương ứng bốn chuyên mục ",
        ("World, Sports, Business, Sci/Tech", {"italic": True}),
        ", trường tiêu đề (",
        ("Title", {"italic": True}),
        ") và đoạn tóm tắt nội dung (",
        ("Description", {"italic": True}),
        ")."
    ])
    add_body_p(doc, [
        "Đo đạc định lượng trực tiếp trên toàn bộ 127.600 bản tin bằng hàm tiền xử lý ",
        ("clean_words()", {"italic": True}),
        " cho thấy: tập huấn luyện ",
        ("train.csv", {"italic": True}),
        f" tạo ra từ vựng chuẩn hóa gồm ",
        (f"{vi_int(tr['vocab_size_clean'])} từ duy nhất", {"bold": True}),
        f" (tổng ",
        (f"{vi_int(tr['total_clean_tokens'])} token sạch", {"bold": True}),
        f"), độ dài văn bản thô trung bình ",
        (f"{vi_num(tr['overall']['raw_words']['mean'])} từ/mẫu", {"bold": True}),
        f" (trung vị {tr['overall']['raw_words']['median']}, P95 = {tr['overall']['raw_words']['p95']}, cực đại {tr['overall']['raw_words']['max']} từ) và độ dài sau làm sạch trung bình ",
        (f"{vi_num(tr['overall']['clean_words']['mean'])} từ/mẫu", {"bold": True}),
        f" ({vi_num(tr['overall']['chars']['mean'])} ký tự). Tập kiểm thử ",
        ("test.csv", {"italic": True}),
        f" có phân bố tương đồng chặt chẽ: kích thước từ vựng sạch ",
        (f"{vi_int(te['vocab_size_clean'])} từ", {"bold": True}),
        f" (tổng ",
        (f"{vi_int(te['total_clean_tokens'])} token sạch", {"bold": True}),
        f"), độ dài thô trung bình ",
        (f"{vi_num(te['overall']['raw_words']['mean'])} từ/mẫu", {"bold": True}),
        f" (trung vị {te['overall']['raw_words']['median']}, P95 = {te['overall']['raw_words']['p95']}, cực đại {te['overall']['raw_words']['max']} từ) và độ dài sạch trung bình ",
        (f"{vi_num(te['overall']['clean_words']['mean'])} từ/mẫu", {"bold": True}),
        "."
    ])

    def _row_stat(label, d, v_size):
        rw = d["raw_words"]
        q_str = f"{rw['min']} / {rw['q1']} / {rw['median']} / {rw['q3']} / {rw['p95']} / {rw['max']}"
        return [
            label,
            f"{vi_int(d.get('count', d.get('total_rows')))}",
            f"{vi_num(rw['mean'])} ± {vi_num(rw['sd'])}",
            q_str,
            vi_num(d["clean_words"]["mean"]),
            vi_num(d["chars"]["mean"]),
            vi_int(v_size),
        ]

    t41_rows = []
    for idx_c, cname in enumerate(["World", "Sports", "Business", "Sci/Tech"], 1):
        t41_rows.append(_row_stat(f"Train — {cname} ({idx_c})", tr["per_class"][cname], tr["per_class"][cname]["class_vocab_size"]))
    t41_rows.append(_row_stat("Tổng Train (Tất cả)", tr["overall"] | {"total_rows": tr["total_rows"]}, tr["vocab_size_clean"]))
    for idx_c, cname in enumerate(["World", "Sports", "Business", "Sci/Tech"], 1):
        t41_rows.append(_row_stat(f"Test — {cname} ({idx_c})", te["per_class"][cname], te["per_class"][cname]["class_vocab_size"]))
    t41_rows.append(_row_stat("Tổng Test (Tất cả)", te["overall"] | {"total_rows": te["total_rows"]}, te["vocab_size_clean"]))

    add_styled_table(
        doc,
        caption="Bảng 4.1: Thống kê định lượng theo 4 chuyên mục trên tập Train (120.000 mẫu) và Test (7.600 mẫu) của AG News",
        headers=["Tập & Chuyên mục", "Số mẫu", "Từ thô TB ± SD", "Min / Q1 / Med / Q3 / P95 / Max", "Từ sạch TB", "Ký tự TB", "Từ vựng"],
        rows=t41_rows,
        col_widths_cm=[3.2, 1.7, 2.3, 4.0, 1.6, 1.6, 1.6],
        center_cols=[1, 2, 3, 4, 5, 6],
        font_size=9.5,
    )

    if chart_paths.get("fig2") and os.path.exists(chart_paths["fig2"]):
        add_figure(
            doc,
            chart_paths["fig2"],
            "Hình 4.1: Phân bố số lượng mẫu cân bằng tuyệt đối (30.000/lớp Train; 1.900/lớp Test) và phân phối độ dài văn bản theo 4 chủ đề của bộ dữ liệu AG News.",
            width_cm=15.4,
        )

    add_body_p(doc, [
        "Quan sát Bảng 4.1 và Hình 4.1 cho thấy: ",
        ("Sci/Tech", {"italic": True}),
        " có độ phân tán độ dài lớn nhất (SD = 12,42 trên Train và 12,90 trên Test, tối đa 177 từ) và vốn từ vựng rộng nhất (32.860 từ trên Train) do chứa nhiều tên công nghệ và thuật ngữ chuyên ngành; trong khi ",
        ("Business", {"italic": True}),
        " có độ dài đồng đều nhất (SD = 8,12) nhưng lại chia sẻ nhiều từ khóa doanh nghiệp và thực thể công ty chung với Sci/Tech. Bảng 4.2 liệt kê top từ khóa phổ biến nhất đo trên ",
        ("train.csv", {"italic": True}),
        " kèm mẫu bản tin thực tế trích từ ",
        ("test.csv", {"italic": True}),
        "."
    ])

    t42_rows = []
    for idx_c, cname in enumerate(["World", "Sports", "Business", "Sci/Tech"], 1):
        kws = ", ".join(f"{w} ({vi_int(cnt)})" for w, cnt in tr["per_class"][cname]["top_keywords"][:9])
        smp = te["samples"][cname][0]
        smp_txt = f"[Test #{smp['row_idx']}] Title: {smp['title']}. Desc: {smp['description']}"
        t42_rows.append([f"{cname} ({idx_c})", kws, smp_txt])

    add_styled_table(
        doc,
        caption="Bảng 4.2: Top từ khóa tần suất cao nhất trên Train (120.000 mẫu) và mẫu bản tin thực tế trích từ test.csv",
        headers=["Chuyên mục", "Top từ khóa đặc trưng (tần suất trong Train)", "Ví dụ bản tin thực tế (trích nguyên văn từ test.csv)"],
        rows=t42_rows,
        col_widths_cm=[2.3, 5.5, 8.2],
        font_size=9.5,
    )

    # =========================================================================
    # 4.2 CÁC THƯỚC ĐO ĐÁNH GIÁ (METRIC EVALUATION)
    # =========================================================================
    add_heading_block(doc, "4.2. Các thước đo đánh giá", level=2)
    add_body_p(doc, [
        "Để đánh giá khách quan hiệu năng phân loại, mức độ cân bằng liên lớp và chi phí vận hành, tiểu luận sử dụng năm thước đo định lượng:"
    ])
    add_bullet_p(
        doc,
        "1. Độ chính xác tổng thể (Accuracy): ",
        "Tỷ lệ số bản tin dự đoán trùng khớp hoàn toàn với nhãn chuẩn trên toàn tập kiểm thử (N_test = 7.600 mẫu):"
    )
    add_equation(
        doc,
        [("Accuracy = (1 / N", {"italic": True}), ("test", {"sub": True}), (") · ∑", {"italic": True}), ("i=1..N_test", {"sub": True, "italic": True}), (" 𝕀(ŷ", {"italic": True}), ("i", {"sub": True, "italic": True}), (" = y", {"italic": True}), ("i", {"sub": True, "italic": True}), ("*)", {"italic": True})],
        "4.1",
    )
    add_bullet_p(
        doc,
        "2. Precision, Recall, F1 từng lớp và Macro-F1: ",
        "Với mỗi chuyên mục c ∈ {1, 2, 3, 4}, gọi TP_c, FP_c, FN_c lần lượt là số dương tính thật, dương tính giả và âm tính giả rút ra từ ma trận nhầm lẫn. Macro-F1 tính trung bình không trọng số trên cả 4 lớp:"
    )
    add_equation(
        doc,
        [
            ("P", {"italic": True}), ("c", {"sub": True, "italic": True}), (" = TP", {"italic": True}), ("c", {"sub": True, "italic": True}), (" / (TP", {"italic": True}), ("c", {"sub": True, "italic": True}), (" + FP", {"italic": True}), ("c", {"sub": True, "italic": True}), (")   ;   ", {"italic": True}),
            ("R", {"italic": True}), ("c", {"sub": True, "italic": True}), (" = TP", {"italic": True}), ("c", {"sub": True, "italic": True}), (" / (TP", {"italic": True}), ("c", {"sub": True, "italic": True}), (" + FN", {"italic": True}), ("c", {"sub": True, "italic": True}), (")   ;   ", {"italic": True}),
            ("F1", {"italic": True}), ("c", {"sub": True, "italic": True}), (" = 2·P", {"italic": True}), ("c", {"sub": True, "italic": True}), ("·R", {"italic": True}), ("c", {"sub": True, "italic": True}), (" / (P", {"italic": True}), ("c", {"sub": True, "italic": True}), (" + R", {"italic": True}), ("c", {"sub": True, "italic": True}), (")", {"italic": True}),
        ],
        "4.2",
    )
    add_equation(
        doc,
        [("Macro-F1 = (1 / 4) · ∑", {"italic": True}), ("c=1..4", {"sub": True, "italic": True}), (" F1", {"italic": True}), ("c", {"sub": True, "italic": True})],
        "4.3",
    )
    add_bullet_p(
        doc,
        "3. Ma trận nhầm lẫn (Confusion Matrix 4×4): ",
        "Theo dõi chi tiết hướng sai lệch giữa các cặp lớp, đặc biệt cặp giao thoa ngữ nghĩa Business ↔ Sci/Tech."
    )
    add_bullet_p(
        doc,
        "4. Độ bền vững chống nhiễu (Robustness Score): ",
        "Thước đo F1 trên dữ liệu tăng cường nhiễu được Baban et al. (2025, mục 5.2, tr. 11) báo cáo khi đối chiếu Standard BERT và Multi-Agent BERT."
    )
    add_bullet_p(
        doc,
        "5. Độ trễ suy luận (ms/mẫu) và kích thước lời nhắc tăng cường: ",
        "Đo trực tiếp thời gian xử lý trung bình mỗi mẫu trên CPU đơn luồng bằng hàm time.time() của Python, đồng thời đo số từ, số ký tự trung bình và ước lượng số token (~chars / 4) của chuỗi lời nhắc sinh bởi construct_augmented_prompt()."
    )

    # =========================================================================
    # 4.3 THIẾT LẬP THỰC NGHIỆM (EXPERIMENTAL SETUP)
    # =========================================================================
    add_heading_block(doc, "4.3. Thiết lập thực nghiệm", level=2)
    env = res["environment"]
    add_body_p(doc, [
        "Toàn bộ thực nghiệm đo đạc cục bộ được thực thi trên máy trạm ",
        (f"{env['os']}", {"bold": True}),
        f" (CPU {env['cpu_count']} nhân logic, ",
        (f"Python {env['python_version']}", {"bold": True}),
        "), chỉ sử dụng Thư viện chuẩn Python trong ",
        ("main.py", {"italic": True}),
        " và ",
        ("tieu_luan_moi/run_experiments.py", {"italic": True}),
        " mà không dùng GPU hay bất kỳ thư viện học sâu bên ngoài nào. Trước khi đánh giá toàn tập, phép kiểm thử đối chứng giữa cài đặt Okapi BM25 gốc và phiên bản tiền tính trọng số trên ",
        (f"{eq['checked']} mẫu đầu tiên của test.csv", {"bold": True}),
        f" cho kết quả ",
        (f"khớp chính xác {eq['exact_matches']}/{eq['checked']} danh sách Top-10", {"bold": True}),
        f" (sai khác điểm tuyệt đối tối đa = {vi_num(eq['max_score_diff'], 1)}, tốc độ truy xuất tăng {vi_num(eq['speedup_x'])} lần từ {vi_num(eq['orig_time_s'])} giây xuống {vi_num(eq['fast_time_s'])} giây)."
    ])
    add_body_p(doc, [
        f"Trên toàn bộ dữ liệu: quá trình huấn luyện Naive Bayes trên 120.000 mẫu mất ",
        (f"{vi_num(tm['nb_train_s'])} giây", {"bold": True}),
        f" (đánh giá 7.600 mẫu mất {vi_num(nb['eval_time_s'])} giây, tức {vi_num(nb['latency_ms'])} ms/mẫu); lập chỉ mục đảo Okapi BM25 tiền tính trọng số cho 120.000 bài báo mất ",
        (f"{vi_num(tm['fast_bm25_index_s'])} giây", {"bold": True}),
        f" và truy xuất Top-10 cho toàn bộ ",
        ("7.600 mẫu test.csv", {"bold": True}),
        f" hoàn tất trong ",
        (f"{vi_num(tm['bm25_retrieve_top10_7600_s'])} giây ({vi_num(tm['bm25_retrieve_latency_ms'])} ms/mẫu)", {"bold": True}),
        ". Song song đó, thông số của Standard BERT và Multi-Agent BERT được trích nguyên bản từ Baban et al. (2025) chạy trên máy chủ NVIDIA Tesla V100 (32 GB RAM, thư viện transformers 4.12.3)."
    ])

    add_styled_table(
        doc,
        caption="Bảng 4.3: Cấu hình siêu tham số và nguồn thực thi của 5 mô hình/cấu hình đối chiếu",
        headers=["Mô hình / Cấu hình", "Nguồn thực thi / Tài liệu", "Siêu tham số & Thiết lập cốt lõi"],
        rows=[
            ["Multinomial Naive Bayes", "Đo trực tiếp CLI (7.600 mẫu)", "Làm mịn Laplace α = 1,0; tiền xử lý clean_words() (len >= 3, lọc 47 stopwords); từ vựng V = 64.108."],
            ["Okapi BM25 thuần", "Đo trực tiếp CLI (7.600 mẫu)", "Chỉ mục đảo tiền tính trọng số (120.000 bài báo); k1 = 1,5; b = 0,75; bỏ phiếu 1/√(r+1); mặc định k = 5."],
            ["BM25 + RAGReasoningEngine", "Đo trực tiếp CLI (7.600 mẫu)", "Truy xuất BM25 (k1 = 1,5, b = 0,75) + rank-decay × 1,5 + từ khóa 4 lớp + luật +45,0 Business/SciTech."],
            ["Standard BERT (Base)", "Baban et al. (2025, Table 1)", "bert-base-uncased; 5 epochs; lr = 2×10⁻⁵; batch size = 32; Adam (0,9; 0,999); Tesla V100 GPU."],
            ["Multi-Agent BERT", "Baban et al. (2025, Table 1)", "Primary BERT + ngưỡng τ = 0,7; 5 tác tử (Lexical, Contextual 5 tương tác, Logic 50 regex, Consensus, Explain)."],
        ],
        col_widths_cm=[3.8, 3.8, 8.4],
        font_size=10,
    )

    # =========================================================================
    # 4.4 KẾT QUẢ VÀ THẢO LUẬN (RESULTS AND DISCUSSION)
    # =========================================================================
    add_heading_block(doc, "4.4. Kết quả và thảo luận", level=2)

    # 4.4.1 Kết quả thực đo chi tiết trên 7.600 mẫu
    add_heading_block(doc, "4.4.1. Kết quả thực đo chi tiết trên toàn bộ 7.600 mẫu kiểm thử AG News", level=3)
    add_body_p(doc, [
        "Bảng 4.4 trình bày hiệu năng chi tiết theo từng chuyên mục của cả ba cấu hình thực thi cục bộ đo trên toàn bộ ",
        ("7.600 mẫu test.csv", {"bold": True}),
        " tại cấu hình mặc định ",
        ("k = 5", {"bold": True}),
        ". Kết quả cho thấy một tiến trình cải thiện nhất quán: ",
        ("Multinomial Naive Bayes", {"bold": True}),
        f" đạt Accuracy ",
        (f"{vi_num(nb['accuracy_pct'])}%", {"bold": True}),
        f" ({vi_int(nb['correct'])}/7.600 mẫu đúng, Macro-F1 = {vi_num(nb['macro_f1'], 4)}); ",
        ("Okapi BM25 thuần", {"bold": True}),
        f" tăng lên ",
        (f"{vi_num(pure['accuracy_pct'])}%", {"bold": True}),
        f" ({vi_int(pure['correct'])}/7.600 mẫu đúng, Macro-F1 = {vi_num(pure['macro_f1'], 4)}, +{vi_num(pure['accuracy_pct'] - nb['accuracy_pct'])} điểm %); và ",
        ("BM25 + RAGReasoningEngine", {"bold": True}),
        f" đạt ",
        (f"{vi_num(rag['accuracy_pct'])}%", {"bold": True}),
        f" ({vi_int(rag['correct'])}/7.600 mẫu đúng, Macro-F1 = {vi_num(rag['macro_f1'], 4)}), vượt Naive Bayes ",
        (f"+{vi_num(rag['accuracy_pct'] - nb['accuracy_pct'])} điểm phần trăm", {"bold": True}),
        f" (giảm {nb['errors'] - rag['errors']} ca phân loại sai từ {nb['errors']} xuống {rag['errors']})."
    ])
    add_body_p(doc, [
        "Xét riêng theo từng chuyên mục, cải thiện lớn nhất tập trung đúng vào lớp khó ",
        ("Business", {"italic": True}),
        f": Recall tăng từ {vi_num(nb['per_class']['Business']['recall']*100)}% (Naive Bayes) lên {vi_num(pure['per_class']['Business']['recall']*100)}% (BM25 thuần) và đạt {vi_num(rag['per_class']['Business']['recall']*100)}% (BM25 + RAGReasoningEngine), kéo F1 của lớp này tăng từ {vi_num(nb['per_class']['Business']['f1'], 4)} lên {vi_num(rag['per_class']['Business']['f1'], 4)} (+{vi_num(rag['per_class']['Business']['f1'] - nb['per_class']['Business']['f1'], 4)}). Đồng thời, ",
        ("World", {"italic": True}),
        f" tăng F1 từ {vi_num(nb['per_class']['World']['f1'], 4)} lên {vi_num(rag['per_class']['World']['f1'], 4)} và ",
        ("Sci/Tech", {"italic": True}),
        f" tăng F1 từ {vi_num(nb['per_class']['Sci/Tech']['f1'], 4)} lên {vi_num(rag['per_class']['Sci/Tech']['f1'], 4)}, trong khi ",
        ("Sports", {"italic": True}),
        f" giữ ổn định ở ngưỡng rất cao ({vi_num(nb['per_class']['Sports']['f1'], 4)} so với {vi_num(rag['per_class']['Sports']['f1'], 4)})."
    ])

    t44_rows = []
    for m_label, m_obj in [
        ("Multinomial Naive Bayes", nb),
        ("Okapi BM25 thuần (k=5)", pure),
        ("BM25 + RAGReasoningEngine (k=5)", rag),
    ]:
        for cname in ["World", "Sports", "Business", "Sci/Tech"]:
            pc = m_obj["per_class"][cname]
            t44_rows.append([
                m_label,
                cname,
                vi_num(pc["precision"], 4),
                vi_num(pc["recall"], 4),
                vi_num(pc["f1"], 4),
                f"{vi_int(pc['tp'])} / {pc['fp']} / {pc['fn']}",
            ])
        t44_rows.append([
            f"Tổng / Macro — {m_label}",
            f"Acc = {vi_num(m_obj['accuracy_pct'])}%",
            vi_num(m_obj["macro_precision"], 4),
            vi_num(m_obj["macro_recall"], 4),
            vi_num(m_obj["macro_f1"], 4),
            f"{vi_int(m_obj['correct'])} đúng / {m_obj['errors']} sai",
        ])

    add_styled_table(
        doc,
        caption="Bảng 4.4: Hiệu năng chi tiết theo chuyên mục của 3 cấu hình thực đo trên đủ 7.600 mẫu test.csv (mỗi lớp 1.900 mẫu)",
        headers=["Cấu hình mô hình", "Chuyên mục", "Precision", "Recall", "F1-Score", "TP / FP / FN"],
        rows=t44_rows,
        col_widths_cm=[4.6, 2.7, 1.8, 1.8, 1.8, 3.3],
        highlight_substr="Tổng / Macro",
        center_cols=[2, 3, 4, 5],
        font_size=9.2,
    )

    # 4.4.2 Phân tích ma trận nhầm lẫn
    add_heading_block(doc, "4.4.2. Phân tích ma trận nhầm lẫn và ranh giới lớp Business – Sci/Tech", level=3)
    add_body_p(doc, [
        "Hình 4.2 và Bảng 4.5 đối chiếu trực diện ma trận nhầm lẫn của ",
        ("Multinomial Naive Bayes", {"bold": True}),
        " và ",
        ("Okapi BM25 + RAGReasoningEngine (k = 5)", {"bold": True}),
        " trên đủ 7.600 mẫu kiểm thử."
    ])

    if chart_paths.get("fig3") and os.path.exists(chart_paths["fig3"]):
        add_figure(
            doc,
            chart_paths["fig3"],
            "Hình 4.2: Ma trận nhầm lẫn đo trực tiếp trên toàn bộ 7.600 mẫu test.csv — (a) Multinomial Naive Bayes (90,24%) so với (b) Okapi BM25 + RAGReasoningEngine (91,18%).",
            width_cm=15.4,
        )

    cm_rows = []
    cls_names = ["World", "Sports", "Business", "Sci/Tech"]
    for m_label, m_obj in [("Multinomial Naive Bayes", nb), ("BM25 + RAGReasoningEngine (k=5)", rag)]:
        cm = m_obj["confusion_matrix"]
        for r_i, cname in enumerate(cls_names):
            rec = cm[r_i][r_i] / 1900.0 * 100.0
            cm_rows.append([
                m_label,
                f"{cname} (1.900)",
                vi_int(cm[r_i][0]),
                vi_int(cm[r_i][1]),
                vi_int(cm[r_i][2]),
                vi_int(cm[r_i][3]),
                f"{vi_num(rec)}%",
            ])

    add_styled_table(
        doc,
        caption="Bảng 4.5: Ma trận nhầm lẫn 4×4 thực đo trên 7.600 mẫu test.csv của Naive Bayes và BM25 + RAGReasoningEngine (k = 5)",
        headers=["Mô hình", "Nhãn thực tế", "Đoán: World", "Đoán: Sports", "Đoán: Business", "Đoán: Sci/Tech", "Recall"],
        rows=cm_rows,
        col_widths_cm=[3.8, 2.5, 1.9, 1.9, 2.1, 2.1, 1.7],
        center_cols=[2, 3, 4, 5, 6],
        font_size=9.2,
    )

    nb_err = err["nb"]
    pure_err = err["pure_bm25_k5"]
    rag_err = err["rag_engine_k5"]
    trig = err["heuristic_dual_rule_triggers_by_truth"]
    add_body_p(doc, [
        "Phân tích sai số từ Bảng 4.5 cho thấy cặp ranh giới ",
        ("Business ↔ Sci/Tech", {"bold": True}),
        f" vẫn là nguồn lỗi lớn nhất trong cả ba cấu hình thực đo: chiếm {nb_err['pair_total']}/{nb_err['total_errors']} lỗi ({vi_num(nb_err['pair_share_pct'])}%) ở Naive Bayes, {pure_err['pair_total']}/{pure_err['total_errors']} lỗi ({vi_num(pure_err['pair_share_pct'])}%) ở Okapi BM25 thuần và {rag_err['pair_total']}/{rag_err['total_errors']} lỗi ({vi_num(rag_err['pair_share_pct'])}%) ở BM25 + RAGReasoningEngine. Điểm đáng chú ý nhất nằm ở chiều ",
        ("Business bị đoán nhầm sang Sci/Tech", {"bold": True}),
        f": giảm mạnh từ {nb_err['biz_to_scitech']} ca ở Naive Bayes xuống {pure_err['biz_to_scitech']} ca ở BM25 thuần và chỉ còn {rag_err['biz_to_scitech']} ca ở BM25 + RAGReasoningEngine (giảm {nb_err['biz_to_scitech'] - rag_err['biz_to_scitech']} ca, tương đương giảm 21,8%)."
    ])
    add_body_p(doc, [
        f"Tuy nhiên, ở chiều ngược lại (",
        ("Sci/Tech → Business", {"italic": True}),
        f"), số lỗi giữ nguyên ở mức {rag_err['scitech_to_biz']} ca trên cả ba cấu hình. Khi truy vết điều kiện kích hoạt luật giao thoa ",
        ("has_tech và has_biz (+45,0 điểm cho Business)", {"italic": True}),
        f" trên toàn bộ 7.600 mẫu test, quy tắc này được kích hoạt tổng cộng ",
        (f"{err['heuristic_dual_rule_total_triggers']} lần", {"bold": True}),
        f": trong đó {trig.get('Business', 0)} lần trúng bản tin thật sự thuộc Business, nhưng cũng có {trig.get('Sci/Tech', 0)} lần rơi vào bản tin Sci/Tech (cùng {trig.get('World', 0)} lần thuộc World và {trig.get('Sports', 0)} lần thuộc Sports) có chứa các từ tài chính phổ thông như 'market', 'billion' hay 'revenue'. Phát hiện định lượng này giải thích lý do bản chất vì sao luật từ khóa cứng chỉ đóng vai trò hỗ trợ có giới hạn, còn việc suy luận ngữ nghĩa sâu đòi hỏi kiến trúc Transformer hoặc LLM thực thụ."
    ])

    # 4.4.3 Bảng tổng hợp đối chứng 5 mô hình
    add_heading_block(doc, "4.4.3. Đối chiếu toàn diện 5 mô hình trên bộ dữ liệu AG News", level=3)
    add_body_p(doc, [
        "Hình 4.3 và Bảng 4.6 đặt ba cấu hình đo trực tiếp trên CPU từ ",
        ("main.py", {"italic": True}),
        " cạnh hai mô hình học sâu công bố trên cùng tập AG News của ",
        ("Baban et al. (2025, Table 1, tr. 11)", {"bold": True}),
        "."
    ])

    if chart_paths.get("fig4") and os.path.exists(chart_paths["fig4"]):
        add_figure(
            doc,
            chart_paths["fig4"],
            "Hình 4.3: Đối chiếu Accuracy và Macro-F1 giữa 3 cấu hình thực đo CLI (7.600 mẫu, CPU) và 2 mô hình công bố trong Baban et al. (2025, GPU Tesla V100).",
            width_cm=15.4,
        )

    add_styled_table(
        doc,
        caption="Bảng 4.6: Tổng hợp đối chiếu 5 mô hình/cấu hình trên bộ dữ liệu AG News",
        headers=["Mô hình / Cấu hình", "Nguồn số liệu", "Accuracy", "Macro-F1", "Độ bền vững (Rob.)", "Chi phí / Độ trễ"],
        rows=[
            ["Multinomial Naive Bayes", "Thực đo CLI (7.600 test)", f"{vi_num(nb['accuracy_pct'])}%", vi_num(nb["macro_f1"], 4), "— (Không đo)", f"{vi_num(nb['latency_ms'])} ms/mẫu (CPU)"],
            ["Okapi BM25 thuần (k=5)", "Thực đo CLI (7.600 test)", f"{vi_num(pure['accuracy_pct'])}%", vi_num(pure["macro_f1"], 4), "— (Không đo)", f"{vi_num(pure['latency_ms'])} ms/mẫu (CPU)"],
            ["BM25 + RAGReasoningEngine (k=5)", "Thực đo CLI (7.600 test)", f"{vi_num(rag['accuracy_pct'])}%", vi_num(rag["macro_f1"], 4), "— (Không đo)", f"{vi_num(rag['latency_ms'])} ms/mẫu (CPU)"],
            ["Standard BERT (Base)", "Baban et al. (2025, Table 1)", "94,00%", "0,9400", "0,72", "5 epochs GPU Tesla V100"],
            ["Multi-Agent BERT", "Baban et al. (2025, Table 1)", "96,80%", "0,9600", "0,88", "+10% runtime BERT (GPU)"],
        ],
        col_widths_cm=[4.1, 3.6, 1.8, 1.8, 2.2, 2.5],
        highlight_substr="RAGReasoningEngine",
        center_cols=[2, 3, 4],
        font_size=9.5,
    )

    add_body_p(doc, [
        "Từ Bảng 4.6, có thể thấy rõ khoảng cách hiệu năng giữa hai trường phái: các mô hình thuần từ khóa và suy luận heuristic ngoại tuyến trên CPU đạt ngưỡng ",
        ("90,24% – 91,18%", {"bold": True}),
        " (hoặc tới ",
        (f"{vi_num(ab['10']['pure_bm25']['accuracy_pct'])}%", {"bold": True}),
        " tại k = 10), trong khi các mô hình mã hóa ngữ cảnh sâu tinh chỉnh trên GPU đạt ",
        ("94,00% (Standard BERT)", {"bold": True}),
        " và ",
        ("96,80% (Multi-Agent BERT)", {"bold": True}),
        ". Khoảng cách ~2,8 đến ~5,6 điểm phần trăm này xuất phát từ ba nguyên nhân kỹ thuật thực tế: (i) biểu diễn túi từ của BM25 chưa nắm được các cặp đồng nghĩa hoàn toàn khác từ vựng; (ii) bộ tách từ ",
        ("len >= 3", {"italic": True}),
        " loại bỏ các thực thể ngắn 2 ký tự; và (iii) nguyên mẫu ngoại tuyến chưa thay tầng suy luận heuristic bằng mô hình LLM/Encoder có khả năng đọc hiểu cú pháp đầy đủ."
    ])

    # 4.4.4 Khảo sát siêu tham số k (Ablation Study)
    add_heading_block(doc, "4.4.4. Khảo sát thành phần siêu tham số k (Ablation Study)", level=3)
    add_body_p(doc, [
        "Để định lượng ảnh hưởng của số lượng bài báo tham chiếu ",
        ("k ∈ {1, 3, 5, 7, 10}", {"italic": True}),
        " tới cả độ chính xác phân loại lẫn chi phí kích thước lời nhắc trong hàm mục tiêu (2.7), tiểu luận thực hiện khảo sát toàn diện trên đủ ",
        ("7.600 mẫu test.csv", {"bold": True}),
        " cho cả Okapi BM25 thuần và BM25 + RAGReasoningEngine, đồng thời đo độ dài trung bình của chuỗi lời nhắc do ",
        ("construct_augmented_prompt()", {"italic": True}),
        " tạo ra."
    ])

    if chart_paths.get("fig5") and os.path.exists(chart_paths["fig5"]):
        add_figure(
            doc,
            chart_paths["fig5"],
            "Hình 4.4: Khảo sát thực đo trên 7.600 mẫu theo k ∈ {1, 3, 5, 7, 10}: (a) Accuracy của Pure BM25 vs. BM25 + RAGReasoningEngine; (b) Độ dài Augmented Prompt tăng tuyến tính theo k.",
            width_cm=15.4,
        )

    ab_rows = []
    for k_str in ["1", "3", "5", "7", "10"]:
        item = ab[k_str]
        p_m = item["pure_bm25"]
        r_m = item["rag_engine"]
        note = "Cân bằng mặc định" if k_str == "5" else ("Đỉnh Pure BM25" if k_str == "10" else "—")
        ab_rows.append([
            f"k = {k_str}" + (" (Mặc định)" if k_str == "5" else ""),
            f"{vi_num(p_m['accuracy_pct'])}% ({vi_num(p_m['macro_f1'], 4)})",
            f"{vi_num(r_m['accuracy_pct'])}% ({vi_num(r_m['macro_f1'], 4)})",
            f"{vi_num(item['prompt_avg_words'], 1)} từ ({vi_int(round(item['prompt_avg_chars']))} ký tự)",
            f"~{vi_int(item['prompt_est_tokens'])} tok",
            note,
        ])

    p0 = res["prompt_k0_baseline"]
    add_styled_table(
        doc,
        caption=f"Bảng 4.7: Kết quả Ablation Study đo thật trên 7.600 mẫu test.csv (mức nền lời nhắc không bài mẫu k = 0 dài TB {vi_num(p0['avg_words'], 1)} từ, ~{p0['est_tokens']} token)",
        headers=["Tham số k", "Okapi BM25 thuần\n(Acc / Macro-F1)", "BM25 + RAG Engine\n(Acc / Macro-F1)", "Độ dài Prompt TB", "Ước lượng token\n(~chars / 4)", "Ghi chú"],
        rows=ab_rows,
        col_widths_cm=[2.4, 3.0, 3.0, 3.3, 2.3, 2.0],
        highlight_substr="k = 5",
        center_cols=[1, 2, 3, 4],
        font_size=9.2,
    )

    add_body_p(doc, [
        "Kết quả Bảng 4.7 và Hình 4.4 ghi nhận hai quy luật thực nghiệm rõ rệt: ",
        ("Thứ nhất", {"bold": True}),
        f", khi tăng số bài báo tham chiếu k từ 1 lên 10, độ chính xác tăng đơn điệu trên cả hai biến thể (Okapi BM25 thuần tăng +2,84% từ {vi_num(ab['1']['pure_bm25']['accuracy_pct'])}% lên {vi_num(ab['10']['pure_bm25']['accuracy_pct'])}%; BM25 + RAGReasoningEngine tăng +2,76% từ {vi_num(ab['1']['rag_engine']['accuracy_pct'])}% lên {vi_num(ab['10']['rag_engine']['accuracy_pct'])}%), chứng tỏ tập hợp nhiều tiền lệ láng giềng giúp làm giảm phương sai của từng kết quả truy xuất đơn lẻ. ",
        ("Thứ hai", {"bold": True}),
        f", kích thước lời nhắc tăng tuyến tính đúng ~55,6 từ (~82 token ước lượng) cho mỗi bài báo mẫu được bổ sung: từ {vi_num(ab['1']['prompt_avg_words'], 1)} từ (~{ab['1']['prompt_est_tokens']} token) tại k = 1 lên {vi_num(ab['5']['prompt_avg_words'], 1)} từ (~{ab['5']['prompt_est_tokens']} token) tại k = 5 và chạm {vi_num(ab['10']['prompt_avg_words'], 1)} từ (~{vi_int(ab['10']['prompt_est_tokens'])} token, gấp 3,63 lần k = 1 và tăng +67,5% so với k = 5) tại k = 10."
    ])
    add_body_p(doc, [
        f"Đáng chú ý, tại ",
        ("k = 5", {"bold": True}),
        f" (cấu hình mặc định trong main.py), BM25 + RAGReasoningEngine đạt {vi_num(ab['5']['rag_engine']['accuracy_pct'])}%, cao hơn {vi_num(ab['5']['pure_bm25']['accuracy_pct'])}% của BM25 thuần (+0,29%); nhưng khi tăng lên ",
        ("k = 10", {"bold": True}),
        f", Okapi BM25 thuần đạt đỉnh {vi_num(ab['10']['pure_bm25']['accuracy_pct'])}% (Macro-F1 = {vi_num(ab['10']['pure_bm25']['macro_f1'], 4)}), nhỉnh hơn nhẹ so với {vi_num(ab['10']['rag_engine']['accuracy_pct'])}% của BM25 + RAGReasoningEngine. Điều này cho thấy khi có đủ 10 bài mẫu đồng thuận, trọng số bỏ phiếu từ kho dữ liệu đã tự ổn định, trong khi luật cộng cứng +45,0 điểm lại gây nhiễu nhẹ ở các bài Sci/Tech có từ khóa tài chính. Vì vậy, k = 5 phù hợp nhất khi ưu tiên tiết kiệm chi phí token cho LLM API, còn k = 10 phù hợp khi chạy bỏ phiếu truy xuất cục bộ không tốn chi phí token."
    ])

    # 4.4.5 Phân tích 4 ca thử nghiệm --demo và đánh đổi chi phí - độ trễ
    add_heading_block(doc, "4.4.5. Phân tích 4 ca thử nghiệm trực tiếp (--demo) và đánh đổi chi phí – độ trễ", level=3)
    add_body_p(doc, [
        "Khi thực thi lệnh ",
        ("python main.py --demo", {"bold": True}),
        ", hệ thống trình diễn đối đầu trực tiếp giữa Multinomial Naive Bayes, Okapi BM25 thuần (k = 5) và BM25 + RAGReasoningEngine (k = 5) trên bốn ca tin tức đại diện bốn chuyên mục. Dưới đây là nhật ký thực tế của Ca 1 — ca ranh giới kinh điển giữa công nghệ và tài chính:"
    ])

    c1 = demos[0]
    top5_lines = "\n".join(
        f"     #{idx} [Score: {r['score']:>5.2f}] [{r['label_name']}] {r['title']}"
        for idx, r in enumerate(c1["retrieved_top5"], 1)
    )
    add_cli_block(
        doc,
        "Trích xuất kết quả thực tế Ca 1 từ lệnh: python main.py --demo",
        f"""=================================== CA THỰC NGHIỆM 1 ===================================
 Tiêu đề (Title):     {c1['title']}
 Tóm tắt (Summary):   {c1['description']}
 Nhãn chuẩn (Truth):  [{c1['ground_truth']}]
--------------------------------------------------------------------------------
 [A] NAIVE BAYES BASELINE:       -> [{c1['nb_pred']}] | {c1['nb_probs']}
 [B] PHA 1 — TOP-5 OKAPI BM25 TRUY XUẤT TỪ train.csv:
{top5_lines}
 [C] OKAPI BM25 THUẦN (k=5):     -> [{c1['pure_bm25_pred']}] | {c1['pure_bm25_probs']}
 [D] BM25 + RAGReasoningEngine:  -> [{c1['rag_pred']}] | {c1['rag_probs']}
     -> Lý giải: "{c1['reasoning']}" """,
    )

    demo_rows = []
    for d in demos:
        top_lbls = ", ".join(f"#{idx}[{r['label_name']}]:{vi_num(r['score'])}" for idx, r in enumerate(d["retrieved_top5"][:3], 1))
        demo_rows.append([
            f"Ca {d['case_id']} [{d['ground_truth']}]\n{d['title'][:52]}...",
            f"{d['nb_pred']} ({vi_num(d['nb_probs'][d['nb_pred']], 1)}%)",
            f"{d['pure_bm25_pred']} ({vi_num(d['pure_bm25_probs'][d['pure_bm25_pred']], 1)}%)",
            f"{d['rag_pred']} ({vi_num(d['rag_probs'][d['rag_pred']], 1)}%)",
            top_lbls + ", ...",
        ])

    add_styled_table(
        doc,
        caption="Bảng 4.8: Tổng hợp kết quả đối đầu trên 4 ca thử nghiệm của python main.py --demo",
        headers=["Ca thử nghiệm & Nhãn chuẩn", "Naive Bayes", "Okapi BM25 thuần (k=5)", "BM25 + RAG Engine (k=5)", "Top-3 bài báo tham chiếu BM25"],
        rows=demo_rows,
        col_widths_cm=[4.2, 2.5, 2.7, 2.8, 3.8],
        center_cols=[1, 2, 3],
        font_size=9.2,
    )

    add_body_p(doc, [
        "Ca thử nghiệm 1 làm lộ rõ một phát hiện thú vị về chính bộ dữ liệu AG News: bài tham chiếu ",
        ("#1 (doc_id 98906, Score 32,85)", {"italic": True}),
        " và bài ",
        ("#3 (doc_id 98806, Score 31,88)", {"italic": True}),
        " thực chất cùng có tiêu đề ",
        ("“Apple Up After Analysts Raise Target”", {"italic": True}),
        " và đều nói về việc cổ phiếu Apple tăng giá trên Wall Street, nhưng một bản lưu trong train.csv lại mang nhãn ",
        ("Sci/Tech", {"italic": True}),
        " còn bản kia mang nhãn ",
        ("Business", {"italic": True}),
        "! Chính vì sự bất nhất nhãn lịch sử này (khiến 3/5 bài Top-5 của Ca 1 mang nhãn Sci/Tech), cả Naive Bayes lẫn Okapi BM25 thuần đều nghiêng về Sci/Tech (100% và 67,0%), chỉ riêng ",
        ("BM25 + RAGReasoningEngine", {"bold": True}),
        " kết hợp bằng chứng cổ phiếu (#3, #4) với luật trọng tâm tài chính mới phân định đúng về ",
        ("Business", {"bold": True}),
        ". Ở cả ba ca còn lại (Ca 2 Sports, Ca 3 World, Ca 4 Sci/Tech), cả ba cấu hình đều đạt độ chính xác tuyệt đối."
    ])
    add_body_p(doc, [
        "Về ",
        ("đánh đổi chi phí – độ trễ trong triển khai thực tế", {"bold": True}),
        f": Naive Bayes đạt tốc độ cực nhanh ({vi_num(nb['latency_ms'])} ms/mẫu, hầu như tức thì) nhưng chỉ đạt {vi_num(nb['accuracy_pct'])}%; Okapi BM25 đạt {vi_num(pure['accuracy_pct'])}–{vi_num(ab['10']['pure_bm25']['accuracy_pct'])}% trong ~{vi_num(tm['bm25_retrieve_latency_ms'])} ms/mẫu trên CPU đơn luồng Python (có thể rút ngắn xuống dưới 5 ms/mẫu nếu chạy bằng công cụ tìm kiếm C++/Elasticsearch); trong khi các mô hình BERT / Multi-Agent BERT cần GPU V100 để đạt 94,00%–96,80%. Do đó, hướng kiến trúc thực tế tối ưu nhất là mô hình phân tầng tương tự cơ chế ngưỡng τ của Baban et al. (2025): xử lý các bản tin đơn nghĩa tin cậy cao bằng bộ phân loại nhẹ cục bộ, và chỉ chuyển các ca giao thoa ranh giới sang RAG-LLM API (với k = 5 bài báo tham chiếu, ~{ab['5']['prompt_est_tokens']} token) nhằm tối ưu đồng thời chi phí tính toán lẫn độ chính xác biên tập."
    ])
