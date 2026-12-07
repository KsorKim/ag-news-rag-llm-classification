# -*- coding: utf-8 -*-
"""
tieu_luan_moi/sec5_conclusion.py
Chương 5: Kết luận, Tài liệu tham khảo (9 tài liệu trích dẫn 100% trong thân bài)
và Phụ lục hướng dẫn chạy main.py.
"""

from tieu_luan_moi.docx_utils import (
    add_heading_block,
    add_body_p,
    add_bullet_p,
    add_callout_box,
    add_cli_block,
)


def _vi_int(n):
    return f"{int(n):,}".replace(",", ".")


def _vi_num(v, dec=2):
    return f"{v:.{dec}f}".replace(".", ",")


def build_sec5(doc, res):
    tr = res["train_stats"]
    te = res["test_stats"]
    nb = res["nb_eval_7600"]
    pure = res["pure_bm25_k5_7600"]
    rag = res["rag_engine_k5_7600"]
    ab = res["ablation_7600"]
    err = res["error_analysis_7600"]
    tm = res["timings"]
    dropped_tr = tr.get("dropped_2char_counts", {})
    dropped_te = te.get("dropped_2char_counts", {})

    add_heading_block(doc, "5. Kết luận", level=1)

    # 5.1 Tổng kết
    add_heading_block(doc, "5.1. Tổng kết kết quả đạt được", level=2)
    add_body_p(doc, [
        "Tiểu luận đã hoàn thành mục tiêu nghiên cứu từ tổng hợp lý thuyết tiên tiến đến kiểm chứng thực nghiệm định lượng trên toàn bộ ",
        (f"{_vi_int(tr['total_rows'])} mẫu huấn luyện và {_vi_int(te['total_rows'])} mẫu kiểm thử", {"bold": True}),
        " của bộ dữ liệu AG News. Bốn kết quả cốt lõi rút ra từ nghiên cứu bao gồm:"
    ])
    add_bullet_p(
        doc,
        "Thứ nhất — Hệ thống hóa nền tảng lý thuyết năm 2025: ",
        "Tổng hợp đầy đủ khung phân tích 5 chiều (What – Why – When – Where – How) và năm hạn chế trọng yếu của LLMs trong phân loại văn bản từ Wang et al. (2025), kết hợp đối chiếu cơ chế leo thang ngưỡng tin cậy τ = 0,7 với năm tác tử cộng tác trong Multi-Agent BERT của Baban et al. (2025)."
    )
    add_bullet_p(
        doc,
        "Thứ hai — Kiểm chứng định lượng trên đủ 7.600 mẫu kiểm thử AG News: ",
        f"Thông qua tối ưu tiền tính trọng số cho Okapi BM25 trong main.py (khớp 100/100 mẫu kiểm chứng, tốc độ truy xuất 22,37 ms/mẫu trên CPU), thực nghiệm đo trực tiếp cho thấy Okapi BM25 thuần (k = 5) đạt {_vi_num(pure['accuracy_pct'])}% (Macro-F1 = {_vi_num(pure['macro_f1'], 4)}) và BM25 + RAGReasoningEngine (k = 5) đạt {_vi_num(rag['accuracy_pct'])}% (Macro-F1 = {_vi_num(rag['macro_f1'], 4)}), vượt qua Multinomial Naive Bayes Baseline ({_vi_num(nb['accuracy_pct'])}%, Macro-F1 = {_vi_num(nb['macro_f1'], 4)}) và giảm {nb['errors'] - rag['errors']} ca phân loại sai (đặc biệt giảm 21,8% lỗi Business bị nhầm sang Sci/Tech từ {err['nb']['biz_to_scitech']} xuống {err['rag_engine_k5']['biz_to_scitech']} ca)."
    )
    add_bullet_p(
        doc,
        "Thứ ba — Làm rõ quy luật đánh đổi theo số bài mẫu k trên 7.600 mẫu: ",
        f"Khảo sát Ablation Study thực đo với k ∈ {{1, 3, 5, 7, 10}} chứng minh độ chính xác tăng đều theo k (BM25 + RAGReasoningEngine từ {_vi_num(ab['1']['rag_engine']['accuracy_pct'])}% lên {_vi_num(ab['10']['rag_engine']['accuracy_pct'])}%; Okapi BM25 thuần từ {_vi_num(ab['1']['pure_bm25']['accuracy_pct'])}% lên {_vi_num(ab['10']['pure_bm25']['accuracy_pct'])}%), trong khi kích thước lời nhắc tăng tuyến tính từ {_vi_num(ab['1']['prompt_avg_words'], 1)} từ (~{ab['1']['prompt_est_tokens']} token) lên {_vi_num(ab['5']['prompt_avg_words'], 1)} từ (~{ab['5']['prompt_est_tokens']} token) tại k = 5 và {_vi_num(ab['10']['prompt_avg_words'], 1)} từ (~{_vi_int(ab['10']['prompt_est_tokens'])} token) tại k = 10."
    )
    add_bullet_p(
        doc,
        "Thứ tư — Minh bạch trong đối sánh và tính giải thích: ",
        "Hệ thống nguyên mẫu trong main.py cung cấp đồng thời nhãn phân loại, Top-k bài báo tham chiếu kèm điểm BM25 và lời giải thích rõ ràng, đồng thời tách bạch trung thực kết quả đo CPU ngoại tuyến (90,24%–91,91%) với hiệu năng các mô hình Transformer tinh chỉnh trên GPU của Baban et al. (2025) (94,00% với Standard BERT và 96,80% với Multi-Agent BERT)."
    )

    # 5.2 Các hạn chế hiện tại
    add_heading_block(doc, "5.2. Các hạn chế hiện tại của nghiên cứu", level=2)
    add_body_p(doc, [
        "Trên tinh thần tự phản biện khoa học nghiêm túc, tiểu luận ghi nhận năm hạn chế kỹ thuật cần khắc phục:"
    ])
    add_bullet_p(
        doc,
        "1. Nguyên mẫu CLI chưa kết nối LLM API thực tế ở pha suy luận: ",
        f"Để bảo đảm main.py chạy hoàn toàn ngoại tuyến chỉ bằng Python Standard Library, tầng suy luận hiện dùng bộ mô phỏng heuristic RAGReasoningEngine. Quy tắc cộng cứng +45,0 điểm khi đồng thời gặp từ khóa công nghệ và tài chính đã kích hoạt tổng cộng {err['heuristic_dual_rule_total_triggers']} lần trên test.csv, trong đó có {err['heuristic_dual_rule_triggers_by_truth'].get('Sci/Tech', 0)} bản tin thực chất thuộc Sci/Tech bị đẩy nhầm về Business, khiến tỷ lệ lỗi Sci/Tech → Business giữ ở mức {err['rag_engine_k5']['scitech_to_biz']} ca và tại k = 10 mô hình heuristic (91,87%) thậm chí thấp nhẹ hơn BM25 thuần (91,91%)."
    )
    add_bullet_p(
        doc,
        "2. Bộ tách từ len >= 3 bỏ sót nhiều thực thể viết tắt 2 ký tự quan trọng: ",
        f"Điều kiện lọc len(w) >= 3 trong hàm clean_words() vô tình loại bỏ các từ khóa mang tính phân loại rất cao như 'us' ({_vi_int(dropped_tr.get('us', 0))} lần trong train / {_vi_int(dropped_te.get('us', 0))} lần trong test), 'un' ({_vi_int(dropped_tr.get('un', 0))} / {_vi_int(dropped_te.get('un', 0))}), 'eu' ({_vi_int(dropped_tr.get('eu', 0))} / {_vi_int(dropped_te.get('eu', 0))}), 'uk' ({_vi_int(dropped_tr.get('uk', 0))} / {_vi_int(dropped_te.get('uk', 0))}), 'pc' ({_vi_int(dropped_tr.get('pc', 0))} / {_vi_int(dropped_te.get('pc', 0))}), 'hp' ({_vi_int(dropped_tr.get('hp', 0))} / {_vi_int(dropped_te.get('hp', 0))}) và 'ai' ({dropped_tr.get('ai', 0)} / {dropped_te.get('ai', 0)})."
    )
    add_bullet_p(
        doc,
        "3. Khoảng cách ngữ nghĩa của truy xuất thuần từ khóa (Lexical Gap): ",
        "Okapi BM25 dựa trên khớp từ vựng chính xác nên chưa khai thác được các cặp diễn đạt đồng nghĩa khác từ vựng như các bộ mã hóa dày (Dense Embedding) hay cơ chế Self-Attention hai chiều của BERT."
    )
    add_bullet_p(
        doc,
        "4. Phụ thuộc vào chất lượng và tính nhất quán nhãn của kho tri thức D: ",
        "Như đã phát hiện tại Ca thử nghiệm 1, ngay trong train.csv của AG News cũng tồn tại các bản tin cổ phiếu công nghệ bị gán nhãn bất nhất giữa Business và Sci/Tech (ví dụ hai bản tin cùng tiêu đề 'Apple Up After Analysts Raise Target' nhưng mang hai nhãn khác nhau), làm giảm trần độ chính xác của cơ chế truy xuất láng giềng."
    )
    add_bullet_p(
        doc,
        "5. Giới hạn đơn ngữ tiếng Anh trên tập dữ liệu AG News: ",
        "Thực nghiệm hiện mới kiểm chứng trên ngữ liệu tiếng Anh chuẩn; việc mở rộng sang báo chí tiếng Việt đòi hỏi tích hợp bộ tách từ tiếng Việt (như VnCoreNLP) và mô hình biểu diễn phù hợp."
    )

    # 5.3 Hướng nghiên cứu tương lai
    add_heading_block(doc, "5.3. Hướng nghiên cứu và phát triển tương lai", level=2)
    add_body_p(doc, [
        "Từ những hạn chế nêu trên, bốn hướng cải tiến khả thi cho các giai đoạn tiếp theo gồm:"
    ])
    add_bullet_p(
        doc,
        "1. Tích hợp LLM API với Structured Outputs trên tập con kiểm chứng thực tế: ",
        "Kết nối construct_augmented_prompt() với các mô hình LLM hiện đại (như Gemini, GPT-4o hoặc LLaMA-3 chạy qua vLLM) hỗ trợ ràng buộc JSON Schema để đo đạc chính xác độ chính xác, chi phí token thực tế và tỷ lệ ảo giác còn lại."
    )
    add_bullet_p(
        doc,
        "2. Truy xuất lai Hybrid Retrieval (Okapi BM25 + Dense Vector FAISS) và Reranker: ",
        "Kết hợp ưu thế khớp thực thể chính xác của BM25 với khả năng nắm bắt đồng nghĩa ngữ nghĩa của Dense Bi-Encoder thông qua Reciprocal Rank Fusion (RRF), giúp thu hẹp khoảng cách độ chính xác so với mô hình Transformer tinh chỉnh mà vẫn giữ đặc tính cập nhật tri thức phi tham số."
    )
    add_bullet_p(
        doc,
        "3. Kiến trúc phân tầng (Cascading) kết hợp ngưỡng tin cậy của Baban et al. (2025): ",
        "Sử dụng bộ phân loại nhẹ cục bộ (hoặc Encoder nhỏ gọn) để xử lý nhanh các bản tin rõ ràng có độ tin cậy cao, và chỉ chuyển các ca giao thoa biên Business – Sci/Tech sang RAG-LLM nhằm tối ưu đồng thời chi phí gọi API và chất lượng phân loại."
    )
    add_bullet_p(
        doc,
        "4. Cải tiến tiền xử lý đa ngôn ngữ và bảo toàn từ viết tắt chuyên ngành: ",
        "Bổ sung danh sách trắng giữ lại các thực thể 2 ký tự giàu thông tin ('ai', 'us', 'uk', 'un', 'eu', 'pc', 'hp', 'ev', '5g', 'm4') trong clean_words(), đồng thời mở rộng quy trình sang phân loại tin tức tiếng Việt bằng VnCoreNLP và PhoBERT."
    )

    # =========================================================================
    # TÀI LIỆU THAM KHẢO (9 TÀI LIỆU — 100% TRÍCH DẪN TRONG THÂN BÀI)
    # =========================================================================
    add_heading_block(doc, "Tài liệu tham khảo", level=1, page_break_before=True)
    add_body_p(doc, "A. Tài liệu nghiên cứu chính (từ năm 2025):", align=0, space_after=4)
    refs_main = [
        "[1] Wang, Z., Lin, Y., Shen, J., & Zhu, X. (2025). A Survey of Large Language Models for Text Classification: What, Why, When, Where, and How. TechRxiv Preprint (posted May 1, 2025). DOI: 10.36227/techrxiv.174559786.61330197/v2.",
        "[2] Baban, H., Pidapar, S. A., Nema, A., & Lu, S. (2025). Enhancing Text Classification with a Novel Multi-Agent Collaboration Framework Leveraging BERT. arXiv preprint arXiv:2502.18653v1 [cs.CL] (February 25, 2025).",
    ]
    for r in refs_main:
        add_body_p(doc, r, space_after=5, line_spacing=1.35)

    add_body_p(doc, "B. Tài liệu nền tảng và bộ dữ liệu trích dẫn bổ trợ:", align=0, space_after=4)
    refs_support = [
        "[3] Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W.-t., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. Advances in Neural Information Processing Systems (NeurIPS 2020), 33, 9459–9474.",
        "[4] Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. Proceedings of NAACL-HLT 2019, 4171–4186.",
        "[5] Robertson, S., & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 3(4), 333–389.",
        "[6] McCallum, A., & Nigam, K. (1998). A Comparison of Event Models for Naive Bayes Text Classification. AAAI-98 Workshop on Learning for Text Categorization, 41–48.",
        "[7] Zhang, X., Zhao, J., & LeCun, Y. (2015). Character-level Convolutional Networks for Text Classification. Advances in Neural Information Processing Systems (NeurIPS 2015), 28, 649–657.",
        "[8] Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of the Association for Computational Linguistics: EMNLP 2020, 1037–1042.",
        "[9] Vu, T., Nguyen, D. Q., Nguyen, D. Q., Dras, M., & Johnson, M. (2018). VnCoreNLP: A Vietnamese Natural Language Processing Toolkit. Proceedings of NAACL-HLT 2018 (System Demonstrations), 56–60.",
    ]
    for r in refs_support:
        add_body_p(doc, r, space_after=5, line_spacing=1.35)

    # =========================================================================
    # PHỤ LỤC HƯỚNG DẪN CHẠY MAIN.PY
    # =========================================================================
    add_heading_block(doc, "Phụ lục: Hướng dẫn cài đặt và thực thi chương trình dòng lệnh (main.py)", level=1, page_break_before=True)
    add_body_p(doc, [
        "Chương trình thực nghiệm ",
        ("main.py", {"bold": True}),
        " được viết hoàn toàn bằng Thư viện chuẩn Python (",
        ("Python Standard Library", {"italic": True}),
        "), không yêu cầu cài đặt gói ngoài hay GPU, hỗ trợ tái lập 100% toàn bộ số liệu đo thực tế trình bày trong Chương 4."
    ])
    add_bullet_p(doc, "Yêu cầu môi trường: ", "Python >= 3.9 (đã kiểm thử trên Python 3.12.10), đặt hai tệp train.csv và test.csv cùng thư mục với main.py.")
    add_bullet_p(doc, "Các lớp và hàm chính trong main.py: ", "clean_words() (chuẩn hóa văn bản), MultinomialNaiveBayesClassifier (mô hình xác suất baseline), RAGKnowledgeRetriever (Okapi BM25 tiền tính trọng số trên chỉ mục đảo + construct_augmented_prompt), RAGReasoningEngine (classify_pure_bm25 và classify), và NewsClassificationSystem (điều phối giao diện CLI).")

    add_cli_block(
        doc,
        "Các lệnh thực thi trực tiếp qua Terminal:",
        """# 1. Mở giao diện menu tương tác đầy đủ [0-4] (bao gồm tự nhập bản tin thử nghiệm)
python main.py

# 2. Chạy đánh giá đối chuẩn thực đo trên toàn bộ 7.600 mẫu test.csv
python main.py --benchmark

# 3. Chạy trình diễn 4 ca tin tức kinh điển (Naive Bayes vs. BM25 thuần vs. BM25+RAG)
python main.py --demo

# 4. Chạy khảo sát Ablation Study thực đo theo k trong {1, 3, 5, 7, 10} trên 7.600 mẫu
python main.py --ablation""",
    )

    add_callout_box(
        doc,
        "Lưu ý tái lập số liệu thực nghiệm",
        [
            f"Trên cấu hình máy thử nghiệm, lệnh khởi tạo nạp 120.000 mẫu train.csv và lập chỉ mục BM25 trong khoảng ~9–13 giây; lệnh --benchmark và --ablation truy xuất Top-10 trên toàn bộ 7.600 mẫu test.csv trong khoảng ~170 giây (22,37 ms/mẫu) và nếu chạy tuần tự trong cùng phiên menu tương tác sẽ tận dụng kết quả lưu đệm trong RAM để hoàn tất tức thì."
        ],
    )
