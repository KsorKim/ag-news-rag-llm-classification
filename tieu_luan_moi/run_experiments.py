# -*- coding: utf-8 -*-
"""
tieu_luan_moi/run_experiments.py
Chạy thực nghiệm toàn diện và trung thực 100% trên toàn bộ 120.000 mẫu train.csv
và 7.600 mẫu test.csv của bộ dữ liệu AG News (Python Standard Library).
Lưu kết quả vào tieu_luan_moi/exp_results.json.
"""

import os
import sys
import re
import csv
import math
import time
import json
import heapq
import platform
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import main as orig_main

LABELS = [1, 2, 3, 4]
LABEL_MAP = orig_main.LABEL_MAP
NAME_TO_ID = {v: k for k, v in LABEL_MAP.items()}


class FastBM25Retriever:
    """
    Okapi BM25 tương đương toán học tuyệt đối với RAGKnowledgeRetriever trong main.py,
    tiền tính trọng số posting khi lập chỉ mục để truy xuất nhanh trên toàn bộ 7.600 mẫu.
    """
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus = []
        self.inv_index = {}
        self.doc_lens = []
        self.avg_dl = 0.0
        self.N = 0

    def index_corpus(self, raw_data):
        raw_postings = defaultdict(list)
        for doc_id, (label, title, desc) in enumerate(raw_data):
            self.corpus.append((label, title, desc))
            words = orig_main.clean_words(title + " " + desc)
            self.doc_lens.append(len(words))
            for w, c in Counter(words).items():
                raw_postings[w].append((doc_id, c))

        self.N = len(self.corpus)
        self.avg_dl = sum(self.doc_lens) / self.N if self.N > 0 else 1.0

        k1 = self.k1
        b = self.b
        avg_dl = self.avg_dl
        doc_lens = self.doc_lens
        doc_norms = [k1 * (1.0 - b + b * (dl / avg_dl)) for dl in doc_lens]

        inv_index = {}
        for w, postings in raw_postings.items():
            n_w = len(postings)
            idf = math.log((self.N - n_w + 0.5) / (n_w + 0.5) + 1.0)
            idf_k1p1 = idf * (k1 + 1.0)
            inv_index[w] = [
                (doc_id, idf_k1p1 * tf / (tf + doc_norms[doc_id]))
                for doc_id, tf in postings
            ]
        self.inv_index = inv_index

    def retrieve(self, query_text, top_k=5):
        q_words = orig_main.clean_words(query_text)
        scores = defaultdict(float)
        inv_index = self.inv_index

        for w in q_words:
            postings = inv_index.get(w)
            if postings is not None:
                for doc_id, weight in postings:
                    scores[doc_id] += weight

        top_results = heapq.nlargest(top_k, scores.items(), key=lambda x: x[1])
        results = []
        for doc_id, s in top_results:
            lab, tit, desc = self.corpus[doc_id]
            results.append({
                "doc_id": doc_id,
                "score": round(s, 2),
                "label_id": lab,
                "label_name": LABEL_MAP[lab],
                "title": tit,
                "description": desc,
            })
        return results

    def construct_augmented_prompt(self, query_title, query_desc, retrieved_contexts):
        samples_text = ""
        for i, ctx in enumerate(retrieved_contexts, 1):
            samples_text += f"[Bài tham chiếu #{i}]\n"
            samples_text += f"• Tiêu đề: {ctx['title']}\n"
            samples_text += f"• Tóm tắt: {ctx['description']}\n"
            samples_text += f"• Chuyên mục chuẩn: {ctx['label_name']} (BM25 Score: {ctx['score']})\n\n"

        prompt = f"""=== CHỈ DẪN HỆ THỐNG (SYSTEM PROMPT) ===
Bạn là chuyên gia phân loại văn bản báo chí quốc tế.
Dưới đây là các bài báo mẫu tương đồng nhất được truy xuất từ cơ sở tri thức AG News:

{samples_text}=== BẢN TIN CẦN PHÂN LOẠI ===
Tiêu đề: {query_title}
Nội dung: {query_desc}

=== YÊU CẦU ĐẦU RA ===
Dựa vào ngữ cảnh các bài báo mẫu trên, hãy xác định chính xác chuyên mục của bản tin.
Chỉ chọn duy nhất 1 trong 4 nhãn chuẩn: [World, Sports, Business, Sci/Tech].
Định dạng JSON:
{{
  "predicted_label": "<Nhãn>",
  "confidence": "<0.0 - 1.0>",
  "reasoning": "<Lý do phân loại đối chiếu với ngữ cảnh mẫu>"
}}"""
        return prompt


def classify_pure_bm25(retrieved_contexts):
    """Bỏ phiếu theo trọng số điểm BM25 suy giảm thứ hạng (không luật từ khóa)."""
    votes = {"World": 0.0, "Sports": 0.0, "Business": 0.0, "Sci/Tech": 0.0}
    for rank, ctx in enumerate(retrieved_contexts):
        votes[ctx["label_name"]] += ctx["score"] / math.sqrt(rank + 1)
    total = sum(votes.values())
    if total <= 0:
        return "World", {k: 25.0 for k in votes}
    probs = {k: round(v / total * 100.0, 1) for k, v in votes.items()}
    pred = max(["World", "Sports", "Business", "Sci/Tech"], key=lambda k: votes[k])
    return pred, probs


def arr_stats(vals):
    s = sorted(vals)
    n = len(s)
    mean = sum(s) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in s) / n)
    return {
        "min": s[0],
        "p5": s[int(0.05 * n)],
        "q1": s[int(0.25 * n)],
        "median": s[int(0.50 * n)],
        "q3": s[int(0.75 * n)],
        "p95": s[int(0.95 * n)],
        "max": s[-1],
        "mean": round(mean, 2),
        "sd": round(sd, 2),
    }


def analyze_dataset_split(path, name):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for idx, row in enumerate(reader):
            rows.append((idx, int(row[0]), row[1], row[2]))

    class_counts = Counter()
    raw_lens = defaultdict(list)
    clean_lens = defaultdict(list)
    char_lens = defaultdict(list)
    title_lens = defaultdict(list)
    desc_lens = defaultdict(list)
    class_vocab = defaultdict(Counter)
    total_vocab = Counter()
    samples = defaultdict(list)

    target_2char = ["us", "uk", "un", "ai", "ip", "pc", "hp", "tv", "eu", "gm", "ge", "m4", "5g", "ev"]
    dropped_2char = Counter()

    for idx, lab, title, desc in rows:
        class_counts[lab] += 1
        full = title + " " + desc
        raw_lens[lab].append(len(full.split()))
        title_lens[lab].append(len(title.split()))
        desc_lens[lab].append(len(desc.split()))
        char_lens[lab].append(len(full))

        cw = orig_main.clean_words(full)
        clean_lens[lab].append(len(cw))
        for w in cw:
            class_vocab[lab][w] += 1
            total_vocab[w] += 1

        cleaned_for_2c = re.sub(r'#\d+;', ' ', full)
        cleaned_for_2c = re.sub(r'http\S+|www\S+', ' ', cleaned_for_2c)
        cleaned_for_2c = re.sub(r'[^a-zA-Z0-9\s]', ' ', cleaned_for_2c).lower().split()
        for tok in cleaned_for_2c:
            if tok in target_2char:
                dropped_2char[tok] += 1

        if len(samples[lab]) < 2:
            samples[lab].append({
                "row_idx": idx,
                "label_id": lab,
                "label": LABEL_MAP[lab],
                "title": title,
                "description": desc,
            })

    all_raw = [x for c in LABELS for x in raw_lens[c]]
    all_clean = [x for c in LABELS for x in clean_lens[c]]
    all_chars = [x for c in LABELS for x in char_lens[c]]
    all_titles = [x for c in LABELS for x in title_lens[c]]
    all_descs = [x for c in LABELS for x in desc_lens[c]]

    out = {
        "name": name,
        "header": header,
        "total_rows": len(rows),
        "vocab_size_clean": len(total_vocab),
        "total_clean_tokens": sum(total_vocab.values()),
        "overall": {
            "raw_words": arr_stats(all_raw),
            "clean_words": arr_stats(all_clean),
            "chars": arr_stats(all_chars),
            "title_words": arr_stats(all_titles),
            "desc_words": arr_stats(all_descs),
        },
        "per_class": {},
        "samples": {},
        "dropped_2char_counts": {k: dropped_2char[k] for k in target_2char if dropped_2char[k] > 0},
    }

    for c in LABELS:
        cname = LABEL_MAP[c]
        out["per_class"][cname] = {
            "label_id": c,
            "count": class_counts[c],
            "pct": round(class_counts[c] / len(rows) * 100.0, 2),
            "raw_words": arr_stats(raw_lens[c]),
            "clean_words": arr_stats(clean_lens[c]),
            "chars": arr_stats(char_lens[c]),
            "title_words": arr_stats(title_lens[c]),
            "desc_words": arr_stats(desc_lens[c]),
            "class_vocab_size": len(class_vocab[c]),
            "top_keywords": class_vocab[c].most_common(15),
        }
        out["samples"][cname] = samples[c]

    return rows, out


def compute_metrics(confusion):
    total = sum(confusion[r][c] for r in LABELS for c in LABELS)
    correct = sum(confusion[c][c] for c in LABELS)
    acc = correct / total if total else 0.0
    per_class = {}
    precs, recs, f1s = [], [], []
    for c in LABELS:
        tp = confusion[c][c]
        fp = sum(confusion[o][c] for o in LABELS if o != c)
        fn = sum(confusion[c][o] for o in LABELS if o != c)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        precs.append(prec)
        recs.append(rec)
        f1s.append(f1)
        per_class[LABEL_MAP[c]] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "support": tp + fn,
            "tp": tp,
            "fp": fp,
            "fn": fn,
        }
    macro_f1 = sum(f1s) / 4.0
    macro_p = sum(precs) / 4.0
    macro_r = sum(recs) / 4.0
    return {
        "total": total,
        "correct": correct,
        "errors": total - correct,
        "accuracy": round(acc, 6),
        "accuracy_pct": round(acc * 100.0, 2),
        "macro_precision": round(macro_p, 4),
        "macro_recall": round(macro_r, 4),
        "macro_f1": round(macro_f1, 4),
        "per_class": per_class,
        "confusion_matrix": [[confusion[r][c] for c in LABELS] for r in LABELS],
    }


def main():
    os.makedirs(os.path.dirname(__file__), exist_ok=True)
    train_path, test_path = orig_main.find_dataset_files()
    if not train_path or not test_path:
        raise FileNotFoundError("Không tìm thấy train.csv hoặc test.csv!")

    print("[1/6] Phân tích dữ liệu train.csv (120.000) và test.csv (7.600)...")
    t0 = time.time()
    train_rows, train_stats = analyze_dataset_split(train_path, "train.csv")
    t_load_train = time.time() - t0

    t1 = time.time()
    test_rows, test_stats = analyze_dataset_split(test_path, "test.csv")
    t_load_test = time.time() - t1

    raw_train = [(lab, title, desc) for _, lab, title, desc in train_rows]
    train_nb_data = [(lab, title + " " + desc) for _, lab, title, desc in train_rows]
    test_nb_data = [(lab, title + " " + desc) for _, lab, title, desc in test_rows]

    print("[2/6] Huấn luyện & đánh giá Multinomial Naive Bayes trên 7.600 mẫu...")
    t2 = time.time()
    nb = orig_main.MultinomialNaiveBayesClassifier(alpha=1.0)
    nb.fit(train_nb_data)
    nb_train_s = time.time() - t2

    t3 = time.time()
    _, _, _, nb_conf, _ = nb.evaluate(test_nb_data)
    nb_eval_s = time.time() - t3
    nb_metrics = compute_metrics(nb_conf)
    nb_metrics["train_time_s"] = round(nb_train_s, 2)
    nb_metrics["eval_time_s"] = round(nb_eval_s, 2)
    nb_metrics["latency_ms"] = round(nb_eval_s / len(test_rows) * 1000.0, 4)
    print(f"      -> NB Accuracy = {nb_metrics['accuracy_pct']:.2f}%, Macro-F1 = {nb_metrics['macro_f1']:.4f} ({nb_eval_s:.2f}s)")

    print("[3/6] Lập chỉ mục BM25 & Kiểm chứng tương đương toán học trên 100 mẫu đầu...")
    t4 = time.time()
    orig_ret = orig_main.RAGKnowledgeRetriever(k1=1.5, b=0.75)
    orig_ret.index_corpus(raw_train)
    orig_index_s = time.time() - t4

    t5 = time.time()
    fast_ret = FastBM25Retriever(k1=1.5, b=0.75)
    fast_ret.index_corpus(raw_train)
    fast_index_s = time.time() - t5

    t6 = time.time()
    orig_top10_100 = [orig_ret.retrieve(t + " " + d, top_k=10) for _, _, t, d in test_rows[:100]]
    t_orig_100 = time.time() - t6

    t7 = time.time()
    fast_top10_100 = [fast_ret.retrieve(t + " " + d, top_k=10) for _, _, t, d in test_rows[:100]]
    t_fast_100 = time.time() - t7

    exact_matches = 0
    max_score_diff = 0.0
    for r_o, r_f in zip(orig_top10_100, fast_top10_100):
        ids_o = [x["doc_id"] for x in r_o]
        ids_f = [x["doc_id"] for x in r_f]
        sc_o = [x["score"] for x in r_o]
        sc_f = [x["score"] for x in r_f]
        if ids_o == ids_f and sc_o == sc_f:
            exact_matches += 1
        for a, b in zip(sc_o, sc_f):
            max_score_diff = max(max_score_diff, abs(a - b))

    speedup = round(t_orig_100 / t_fast_100, 2) if t_fast_100 > 0 else 0.0
    print(f"      -> Kiểm chứng 100 mẫu: khớp chính xác {exact_matches}/100, max_diff={max_score_diff}, tăng tốc {speedup}x ({t_orig_100:.2f}s -> {t_fast_100:.2f}s)")

    # Giải phóng orig_ret trước khi truy xuất toàn bộ 7.600 mẫu
    del orig_ret

    print("[4/6] Truy xuất Top-10 Okapi BM25 cho toàn bộ 7.600 mẫu test.csv...")
    t8 = time.time()
    all_top10 = [fast_ret.retrieve(title + " " + desc, top_k=10) for _, lab, title, desc in test_rows]
    bm25_retrieve_7600_s = time.time() - t8
    bm25_ret_latency_ms = bm25_retrieve_7600_s / len(test_rows) * 1000.0
    print(f"      -> Truy xuất Top-10 trên 7.600 mẫu hoàn tất trong {bm25_retrieve_7600_s:.2f}s ({bm25_ret_latency_ms:.2f} ms/mẫu)")

    print("[5/6] Đánh giá Pure BM25 & BM25 + RAGReasoningEngine trên 7.600 mẫu (k = 1, 3, 5, 7, 10)...")
    ablation = {}
    pure_k5_metrics = None
    rag_k5_metrics = None

    # Đo thêm thời gian chạy riêng cho k = 5 để lấy độ trễ chính xác của 1 lần chạy k = 5
    t_pure5 = time.time()
    for ret in all_top10:
        classify_pure_bm25(ret[:5])
    pure5_cls_s = time.time() - t_pure5

    t_rag5 = time.time()
    for (_, _, title, desc), ret in zip(test_rows, all_top10):
        orig_main.RAGReasoningEngine.classify(title, desc, ret[:5])
    rag5_cls_s = time.time() - t_rag5

    # Thống kê quy tắc giao thoa has_tech & has_biz trên 7.600 mẫu test
    tech_kw = ['chip', 'processor', 'software', 'hardware', 'galaxy', 'telescope', 'algorithm', 'ai', 'nasa', 'robot', 'kernel', 'code']
    biz_kw = ['stock', 'shares', 'revenue', 'wall street', 'profit', 'nasdaq', 'quarterly', 'billion', 'investor', 'market', 'acquisition', 'merger']
    rule_triggers_by_truth = Counter()

    for (_, lab, title, desc) in test_rows:
        ft = (title + " " + desc).lower()
        if any(w in ft for w in tech_kw) and any(w in ft for w in biz_kw):
            rule_triggers_by_truth[LABEL_MAP[lab]] += 1

    for k in [1, 3, 5, 7, 10]:
        conf_pure = defaultdict(lambda: defaultdict(int))
        conf_rag = defaultdict(lambda: defaultdict(int))
        prompt_words_sum = 0
        prompt_chars_sum = 0

        for (_, lab, title, desc), top10 in zip(test_rows, all_top10):
            sub_ctx = top10[:k]
            p_pred, _ = classify_pure_bm25(sub_ctx)
            conf_pure[lab][NAME_TO_ID[p_pred]] += 1

            r_pred, _, _ = orig_main.RAGReasoningEngine.classify(title, desc, sub_ctx)
            conf_rag[lab][NAME_TO_ID[r_pred]] += 1

            pr = fast_ret.construct_augmented_prompt(title, desc, sub_ctx)
            prompt_words_sum += len(pr.split())
            prompt_chars_sum += len(pr)

        m_pure = compute_metrics(conf_pure)
        m_rag = compute_metrics(conf_rag)
        avg_pw = round(prompt_words_sum / len(test_rows), 1)
        avg_pc = round(prompt_chars_sum / len(test_rows), 1)
        est_tok = round(avg_pc / 4.0)

        ablation[str(k)] = {
            "k": k,
            "pure_bm25": m_pure,
            "rag_engine": m_rag,
            "prompt_avg_words": avg_pw,
            "prompt_avg_chars": avg_pc,
            "prompt_est_tokens": est_tok,
        }
        if k == 5:
            pure_k5_metrics = dict(m_pure)
            pure_k5_metrics["classify_time_s"] = round(pure5_cls_s, 4)
            pure_k5_metrics["latency_ms"] = round((bm25_retrieve_7600_s + pure5_cls_s) / len(test_rows) * 1000.0, 2)

            rag_k5_metrics = dict(m_rag)
            rag_k5_metrics["classify_time_s"] = round(rag5_cls_s, 4)
            rag_k5_metrics["latency_ms"] = round((bm25_retrieve_7600_s + rag5_cls_s) / len(test_rows) * 1000.0, 2)

        print(f"      -> k={k:<2}: Pure BM25 = {m_pure['accuracy_pct']:.2f}% (F1={m_pure['macro_f1']:.4f}) | "
              f"BM25+RAGReasoningEngine = {m_rag['accuracy_pct']:.2f}% (F1={m_rag['macro_f1']:.4f}) | "
              f"Prompt = {avg_pw} từ (~{est_tok} tok ước lượng)")

    # Đo prompt k=0 (không bài mẫu tham chiếu) để tham khảo
    p0_chars = 0
    p0_words = 0
    for _, _, title, desc in test_rows:
        pr0 = fast_ret.construct_augmented_prompt(title, desc, [])
        p0_chars += len(pr0)
        p0_words += len(pr0.split())

    print("[6/6] Chạy 4 ca demo kinh điển (--demo)...")
    demos_raw = [
        (
            "Apple Unveils New M4 Chip in Latest MacBook Pro Lineup, Stock Surges 3.5%",
            "Apple Inc. announced its next-generation M4 processor with enhanced neural engine capabilities, sending company shares higher on Wall Street.",
            3,
        ),
        (
            "Real Madrid Claims 15th Champions League Title After Late Victory in London",
            "Real Madrid defeated Borussia Dortmund at Wembley Stadium with second-half goals from Carvajal and Vinicius Junior.",
            2,
        ),
        (
            "United Nations Summit Concludes Historic Agreement on Global Climate Finance",
            "World leaders gathered in Geneva agreed on a landmark multilateral fund to support developing nations combating rising sea levels.",
            1,
        ),
        (
            "NASA James Webb Space Telescope Identifies Oldest Known Galaxy in Deep Space",
            "Astronomers using the James Webb Space Telescope discovered a candidate galaxy existing just 290 million years after the Big Bang.",
            4,
        ),
    ]
    demos_out = []
    for idx, (title, desc, gt) in enumerate(demos_raw, 1):
        nb_pred, nb_probs = nb.predict_one(title + " " + desc)
        ret = fast_ret.retrieve(title + " " + desc, top_k=5)
        pure_pred, pure_probs = classify_pure_bm25(ret)
        rag_pred, rag_probs, reasoning = orig_main.RAGReasoningEngine.classify(title, desc, ret)
        demos_out.append({
            "case_id": idx,
            "title": title,
            "description": desc,
            "ground_truth": LABEL_MAP[gt],
            "nb_pred": nb_pred,
            "nb_probs": nb_probs,
            "pure_bm25_pred": pure_pred,
            "pure_bm25_probs": pure_probs,
            "rag_pred": rag_pred,
            "rag_probs": rag_probs,
            "reasoning": reasoning,
            "retrieved_top5": ret,
        })

    # Phân tích cặp nhầm lẫn Business <-> Sci/Tech
    def biz_sci_errors(cm):
        # index: 0=World, 1=Sports, 2=Business, 3=Sci/Tech
        b2s = cm[2][3]
        s2b = cm[3][2]
        tot_err = sum(cm[r][c] for r in range(4) for c in range(4) if r != c)
        return {
            "biz_to_scitech": b2s,
            "scitech_to_biz": s2b,
            "pair_total": b2s + s2b,
            "total_errors": tot_err,
            "pair_share_pct": round((b2s + s2b) / tot_err * 100.0, 2) if tot_err else 0.0,
        }

    results = {
        "environment": {
            "os": platform.platform(),
            "python_version": platform.python_version(),
            "cpu_count": os.cpu_count(),
            "processor": platform.processor(),
        },
        "train_stats": train_stats,
        "test_stats": test_stats,
        "equivalence_check_100": {
            "checked": 100,
            "exact_matches": exact_matches,
            "max_score_diff": round(max_score_diff, 6),
            "orig_time_s": round(t_orig_100, 3),
            "fast_time_s": round(t_fast_100, 3),
            "speedup_x": speedup,
        },
        "timings": {
            "load_train_s": round(t_load_train, 2),
            "load_test_s": round(t_load_test, 2),
            "nb_train_s": round(nb_train_s, 2),
            "orig_bm25_index_s": round(orig_index_s, 2),
            "fast_bm25_index_s": round(fast_index_s, 2),
            "bm25_retrieve_top10_7600_s": round(bm25_retrieve_7600_s, 2),
            "bm25_retrieve_latency_ms": round(bm25_ret_latency_ms, 2),
        },
        "nb_eval_7600": nb_metrics,
        "pure_bm25_k5_7600": pure_k5_metrics,
        "rag_engine_k5_7600": rag_k5_metrics,
        "ablation_7600": ablation,
        "prompt_k0_baseline": {
            "avg_words": round(p0_words / len(test_rows), 1),
            "avg_chars": round(p0_chars / len(test_rows), 1),
            "est_tokens": round((p0_chars / len(test_rows)) / 4.0),
        },
        "error_analysis_7600": {
            "nb": biz_sci_errors(nb_metrics["confusion_matrix"]),
            "pure_bm25_k5": biz_sci_errors(pure_k5_metrics["confusion_matrix"]),
            "rag_engine_k5": biz_sci_errors(rag_k5_metrics["confusion_matrix"]),
            "heuristic_dual_rule_triggers_by_truth": dict(rule_triggers_by_truth),
            "heuristic_dual_rule_total_triggers": sum(rule_triggers_by_truth.values()),
        },
        "demos": demos_out,
    }

    out_path = os.path.join(os.path.dirname(__file__), "exp_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n[HOÀN TẤT] Đã lưu toàn bộ kết quả đo thật vào: {out_path}")


if __name__ == "__main__":
    main()
