# Phân loại văn bản tin tức dựa trên RAG-LLM và Học theo ngữ cảnh (AG News Benchmark)

Mã nguồn và dữ liệu thực nghiệm cho tiểu luận học phần **Học máy (Machine Learning)** — Trường Đại học Quy Nhơn, Khoa Sư phạm (Ngành Sư phạm Tin học).

- **Sinh viên thực hiện:** Ksor Kim (`4651130060` — Lớp SP Tin K46)
- **Giảng viên hướng dẫn:** TS. Lê Quang Hùng

---

## 1. Cấu trúc mã nguồn & dữ liệu thực nghiệm

- `main.py`: Chương trình dòng lệnh (CLI) độc lập bằng **Python Standard Library**, triển khai đầy đủ:
  - Tiền xử lý văn bản `clean_words()` (khử HTML entity, URL, ký tự đặc biệt, lọc 47 stopwords, chuẩn hóa chữ thường).
  - Baseline **Multinomial Naive Bayes** (`MultinomialNaiveBayesClassifier`, làm mịn Laplace $\alpha = 1{,}0$).
  - Bộ truy xuất **Okapi BM25** (`RAGKnowledgeRetriever`, $k_1 = 1{,}5$, $b = 0{,}75$) tiền tính trọng số trên chỉ mục đảo của `120.000` bài báo huấn luyện, kèm `construct_augmented_prompt()` định dạng JSON.
  - Hai chế độ suy luận ngoại tuyến trên `RAGReasoningEngine`: **Okapi BM25 thuần** (`classify_pure_bm25`) và **BM25 + RAGReasoningEngine** (`classify`).
- `train.csv` & `test.csv`: Bộ dữ liệu chuẩn **AG News** (`120.000` mẫu huấn luyện, `7.600` mẫu kiểm thử chia đều 4 lớp `World`, `Sports`, `Business`, `Sci/Tech`).
- `tieu_luan_moi/`:
  - `run_experiments.py` & `exp_results.json`: Tập lệnh chạy thực nghiệm và toàn bộ số liệu đo thật trên `7.600` mẫu kiểm thử.
  - `generate_charts.py` & `charts/`: Mã nguồn sinh 5 biểu đồ 300 DPI minh họa kiến trúc, phân bố dữ liệu, ma trận nhầm lẫn, so sánh mô hình và Ablation Study.
  - `build_essay.py`, `docx_utils.py`, `sec1_intro.py`..`sec5_conclusion.py`: Bộ mã nguồn tổng hợp tiểu luận Word/PDF.

---

## 2. Hướng dẫn chạy thực nghiệm

Yêu cầu **Python >= 3.9** (đã kiểm thử trên Python `3.12.10`). Không cần cài đặt thư viện ngoài hay GPU để chạy `main.py`.

```bash
# 1. Mở menu tương tác đầy đủ [0-4] (bao gồm nhập bản tin tự do)
python main.py

# 2. Chạy trình diễn 4 ca tin tức kinh điển (Naive Bayes vs. BM25 thuần vs. BM25+RAG)
python main.py --demo

# 3. Chạy đánh giá đối chuẩn thực đo trên toàn bộ 7.600 mẫu test.csv
python main.py --benchmark

# 4. Chạy khảo sát Ablation Study thực đo theo k trong {1, 3, 5, 7, 10}
python main.py --ablation
```

---

## 3. Kết quả thực đo trên toàn bộ 7.600 mẫu kiểm thử AG News

| Mô hình / Cấu hình | Nguồn số liệu | Accuracy | Macro-F1 | Độ trễ (CPU) |
| :--- | :--- | :-: | :-: | :-: |
| Multinomial Naive Bayes | Thực đo CLI (`main.py`) | 90,24% | 0,9021 | 0,09–0,10 ms/mẫu |
| Okapi BM25 thuần (`k=5`) | Thực đo CLI (`main.py`) | 90,89% | 0,9088 | ~22,38 ms/mẫu |
| **BM25 + RAGReasoningEngine (`k=5`)** | **Thực đo CLI (`main.py`)** | **91,18%** | **0,9117** | **~22,40 ms/mẫu** |
| Standard BERT (Base) | Baban et al. (2025, Table 1) | 94,00% | 0,9400 | 5 epochs (GPU V100) |
| Multi-Agent BERT | Baban et al. (2025, Table 1) | 96,80% | 0,9600 | +10% runtime BERT (GPU) |

> **Lưu ý:** `BM25 + RAGReasoningEngine` trong `main.py` là nguyên mẫu mô phỏng suy luận ngoại tuyến trên CPU; hai mốc `Standard BERT` và `Multi-Agent BERT` được trích dẫn nguyên bản từ công bố của Baban et al. (2025) để đối chiếu học thuật.

---

## 4. Tài liệu tham khảo chính

1. Wang, Z., Lin, Y., Shen, J., & Zhu, X. (2025). *A Survey of Large Language Models for Text Classification: What, Why, When, Where, and How*. TechRxiv Preprint. DOI: `10.36227/techrxiv.174559786.61330197/v2`.
2. Baban, H., Pidapar, S. A., Nema, A., & Lu, S. (2025). *Enhancing Text Classification with a Novel Multi-Agent Collaboration Framework Leveraging BERT*. `arXiv:2502.18653v1`.
