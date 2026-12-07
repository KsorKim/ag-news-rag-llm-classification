# -*- coding: utf-8 -*-
"""
tieu_luan_moi/generate_charts.py
Tạo 5 hình minh họa và biểu đồ PNG 300 DPI mới hoàn toàn trong tieu_luan_moi/charts/
dựa 100% trên số liệu đo thật trong tieu_luan_moi/exp_results.json và bài báo Baban et al. (2025).
"""

import os
import sys
import json
import pymupdf
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)


def render_svg_to_png(svg_str, filename, dpi=300):
    out_path = os.path.join(CHARTS_DIR, filename)
    doc = pymupdf.open(stream=svg_str.encode("utf-8"), filetype="svg")
    mat = pymupdf.Matrix(dpi / 96.0, dpi / 96.0)
    pix = doc[0].get_pixmap(matrix=mat, alpha=False)
    pix.save(out_path)
    doc.close()
    im = Image.open(out_path)
    im.save(out_path, dpi=(dpi, dpi))
    print(f"Saved {out_path}: {im.size[0]}x{im.size[1]} px @ {dpi} DPI")


def fmt_vi(val, dec=2):
    return f"{val:.{dec}f}".replace(".", ",")


def generate_fig1(res):
    pure_acc = fmt_vi(res["pure_bm25_k5_7600"]["accuracy_pct"], 2)
    rag_acc = fmt_vi(res["rag_engine_k5_7600"]["accuracy_pct"], 2)
    rag_f1 = fmt_vi(res["rag_engine_k5_7600"]["macro_f1"], 4)
    rag_lat = fmt_vi(res["rag_engine_k5_7600"]["latency_ms"], 2)
    p5_words = fmt_vi(res["ablation_7600"]["5"]["prompt_avg_words"], 1)
    p5_tok = res["ablation_7600"]["5"]["prompt_est_tokens"]

    W, H = 1180, 560
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arrow-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrow-emerald" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
  </defs>

  <rect width="{W}" height="{H}" fill="#ffffff"/>

  <text x="{W/2}" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18.5" font-weight="bold" fill="#0f172a">
    KIẾN TRÚC HỆ THỐNG PHÂN LOẠI TIN TỨC RAG-LLM (2 PHA) &amp; NGUYÊN MẪU CLI
  </text>
  <text x="{W/2}" y="56" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#475569">
    Pha 1: Lập chỉ mục &amp; Truy xuất Okapi BM25 (mở rộng Dense Vector) — Pha 2: Tăng cường lời nhắc JSON &amp; Suy luận ngữ cảnh
  </text>

  <!-- Input Box -->
  <rect x="28" y="210" width="178" height="145" rx="10" fill="#f1f5f9" stroke="#334155" stroke-width="2"/>
  <text x="117" y="238" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#0f172a">BẢN TIN ĐẦU VÀO</text>
  <text x="117" y="257" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" fill="#334155">(Truy vấn x = (t, s))</text>
  <line x1="44" y1="270" x2="190" y2="270" stroke="#cbd5e1" stroke-width="1"/>
  <text x="117" y="292" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">• Tiêu đề (Title)</text>
  <text x="117" y="312" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">• Tóm tắt (Description)</text>
  <text x="117" y="335" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" font-style="italic" fill="#64748b">clean_words() &amp; 47 Stopwords</text>

  <!-- Main Container -->
  <rect x="248" y="96" width="900" height="414" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="268" y="121" font-family="Arial, sans-serif" font-size="12.8" font-weight="bold" fill="#1e3a8a">
    KIẾN TRÚC ĐỀ XUẤT: TRUY XUẤT TĂNG CƯỜNG (TRAINING-FREE — KHÔNG CẦN FINE-TUNE TRỌNG SỐ)
  </text>

  <!-- Phase 1 -->
  <rect x="268" y="142" width="392" height="348" rx="10" fill="#ffffff" stroke="#3b82f6" stroke-width="1.6"/>
  <rect x="268" y="142" width="392" height="32" rx="8" fill="#1d4ed8"/>
  <text x="464" y="163" text-anchor="middle" font-family="Arial, sans-serif" font-size="12.2" font-weight="bold" fill="#ffffff">
    PHA 1: LẬP CHỈ MỤC &amp; TRUY XUẤT TRI THỨC
  </text>

  <rect x="288" y="192" width="352" height="80" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>
  <text x="464" y="214" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#0f172a">
    Kho Tri Thức Lịch Sử (Knowledge Base D)
  </text>
  <text x="464" y="233" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#334155">
    120.000 bài báo gán nhãn chuẩn (AG News train.csv)
  </text>
  <text x="464" y="251" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#64748b">
    4 lớp cân bằng: World, Sports, Business, Sci/Tech (V = 64.108)
  </text>

  <rect x="288" y="292" width="352" height="86" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="1.5"/>
  <text x="464" y="314" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#1e3a8a">
    RAGKnowledgeRetriever (Okapi BM25)
  </text>
  <text x="464" y="333" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    Chỉ mục đảo tiền tính trọng số: k₁ = 1,5, b = 0,75
  </text>
  <text x="464" y="351" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    Xếp hạng Top-k bằng IDF-TF chuẩn hóa độ dài (22,37 ms/mẫu)
  </text>
  <text x="464" y="367" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-style="italic" fill="#475569">
    (Hướng mở rộng: kết hợp Dense Vector / FAISS Hybrid Search)
  </text>

  <rect x="288" y="398" width="352" height="74" rx="8" fill="#ecfdf5" stroke="#059669" stroke-width="1.5"/>
  <text x="464" y="420" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#065f46">
    Tập Bài Báo Tham Chiếu R_k(x) (mặc định k = 5)
  </text>
  <text x="464" y="439" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#064e3b">
    Trích xuất k cặp (Tiêu đề, Tóm tắt, Nhãn chuẩn, BM25 Score)
  </text>
  <text x="464" y="456" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#047857">
    Bộ nhớ phi tham số — cập nhật bài báo mới tức thì
  </text>

  <line x1="464" y1="272" x2="464" y2="286" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrow-blue)"/>
  <line x1="464" y1="378" x2="464" y2="392" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <!-- Phase 2 -->
  <rect x="692" y="142" width="424" height="348" rx="10" fill="#ffffff" stroke="#059669" stroke-width="1.6"/>
  <rect x="692" y="142" width="424" height="32" rx="8" fill="#047857"/>
  <text x="904" y="163" text-anchor="middle" font-family="Arial, sans-serif" font-size="12.2" font-weight="bold" fill="#ffffff">
    PHA 2: TĂNG CƯỜNG LỜI NHẮC &amp; SUY LUẬN
  </text>

  <rect x="712" y="192" width="384" height="88" rx="8" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
  <text x="904" y="213" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#14532d">
    Đóng Gói Lời Nhắc Tăng Cường (construct_augmented_prompt)
  </text>
  <text x="904" y="232" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    [Chỉ dẫn hệ thống] + [Top-k Mẫu] + [Bản tin truy vấn x]
  </text>
  <text x="904" y="250" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#166534">
    Ràng buộc 4 nhãn chuẩn &amp; định dạng JSON (k=5: TB {p5_words} từ, ~{p5_tok} tok)
  </text>
  <text x="904" y="266" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-style="italic" fill="#475569">
    Học theo ngữ cảnh (In-Context Few-Shot Demonstrations)
  </text>

  <rect x="712" y="298" width="384" height="86" rx="8" fill="#ecfdf5" stroke="#047857" stroke-width="1.6"/>
  <text x="904" y="319" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#064e3b">
    Bộ Suy Luận Ngữ Cảnh (RAGReasoningEngine / LLM)
  </text>
  <text x="904" y="338" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    Bỏ phiếu trọng số 1/√(r+1) + Phân tích từ khóa miền &amp; Luật ranh giới
  </text>
  <text x="904" y="356" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#065f46">
    Ca biên: "M4 Chip + Stock Surges" → Gỡ nhập nhằng về [Business]
  </text>
  <text x="904" y="372" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-style="italic" fill="#475569">
    Nguyên mẫu ngoại tuyến main.py (có thể thay bằng LLM API thực tế)
  </text>

  <rect x="712" y="402" width="384" height="70" rx="8" fill="#0f172a" stroke="#047857" stroke-width="1.6"/>
  <text x="904" y="422" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#34d399">
    Kết Quả Thực Đo (Toàn Bộ 7.600 Mẫu test.csv, k = 5)
  </text>
  <text x="904" y="441" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#e2e8f0">
    BM25 thuần: {pure_acc}% | BM25 + RAG Engine: {rag_acc}% (Macro-F1 = {rag_f1})
  </text>
  <text x="904" y="459" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="#94a3b8">
    Độ trễ CPU: {rag_lat} ms/mẫu | Kèm bằng chứng Top-k &amp; Lời giải thích
  </text>

  <line x1="904" y1="280" x2="904" y2="292" stroke="#047857" stroke-width="2" marker-end="url(#arrow-emerald)"/>
  <line x1="904" y1="384" x2="904" y2="396" stroke="#047857" stroke-width="2" marker-end="url(#arrow-emerald)"/>

  <!-- Routing arrows -->
  <path d="M 206 335 L 282 335" fill="none" stroke="#1d4ed8" stroke-width="2.2" marker-end="url(#arrow-blue)"/>
  <path d="M 117 210 L 117 75 L 1130 75 L 1130 236 L 1102 236" fill="none" stroke="#475569" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arrow-slate)"/>
  <rect x="445" y="63" width="370" height="20" rx="4" fill="#ffffff"/>
  <text x="630" y="77" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" font-style="italic" fill="#334155">
    Bản tin gốc được đưa trực tiếp vào lời nhắc mục tiêu ở Pha 2
  </text>

  <path d="M 640 435 L 676 435 L 676 236 L 706 236" fill="none" stroke="#047857" stroke-width="2.2" marker-end="url(#arrow-emerald)"/>

  <text x="28" y="538" font-family="Arial, sans-serif" font-size="11" font-style="italic" fill="#64748b">
    Nguồn: Kiến trúc cài đặt và đo đạc trực tiếp từ main.py trên 120.000 mẫu train.csv và 7.600 mẫu test.csv (AG News).
  </text>
</svg>'''
    render_svg_to_png(svg, "fig1_rag_architecture.png", dpi=300)


def generate_fig2(res):
    classes = ["World", "Sports", "Business", "Sci/Tech"]
    tr = res["train_stats"]["per_class"]
    te = res["test_stats"]["per_class"]
    tr_ov = res["train_stats"]["overall"]
    te_ov = res["test_stats"]["overall"]

    W, H = 1180, 580
    ax0, ax1, ay0, ay1 = 78, 490, 105, 435
    bx0, bx1, by0, by1 = 630, 1135, 105, 435

    def py_tr(v):
        return ay1 - (v / 36000.0) * (ay1 - ay0)

    def py_te(v):
        return ay1 - (v / 2280.0) * (ay1 - ay0)

    grid_a = ""
    for val_tr, val_te in [(0, 0), (10000, 633), (20000, 1267), (30000, 1900), (36000, 2280)]:
        y = py_tr(val_tr)
        grid_a += f'<line x1="{ax0}" y1="{y:.1f}" x2="{ax1}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>'
        grid_a += f'<text x="{ax0-8}" y="{y+4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="10.5" fill="#1d4ed8">{val_tr:,}</text>'.replace(",", ".")
        grid_a += f'<text x="{ax1+8}" y="{y+4:.1f}" text-anchor="start" font-family="Arial, sans-serif" font-size="10.5" fill="#0d9488">{val_te:,}</text>'.replace(",", ".")

    bars_a = ""
    bw = 34
    for i, c in enumerate(classes):
        cx = ax0 + (i + 0.5) * ((ax1 - ax0) / 4.0)
        y_tr = py_tr(tr[c]["count"])
        y_te = py_te(te[c]["count"])
        bars_a += f'<rect x="{cx-bw-3:.1f}" y="{y_tr:.1f}" width="{bw}" height="{ay1-y_tr:.1f}" fill="#3b82f6" stroke="#1e40af" stroke-width="1.2"/>'
        bars_a += f'<text x="{cx-bw/2-3:.1f}" y="{y_tr-6:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#1e3a8a">30.000</text>'
        bars_a += f'<rect x="{cx+3:.1f}" y="{y_te:.1f}" width="{bw}" height="{ay1-y_te:.1f}" fill="#2dd4bf" stroke="#0f766e" stroke-width="1.2"/>'
        bars_a += f'<text x="{cx+bw/2+3:.1f}" y="{y_te-6:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#0f766e">1.900</text>'
        bars_a += f'<text x="{cx:.1f}" y="{ay1+18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#1e293b">{c}</text>'
        bars_a += f'<text x="{cx:.1f}" y="{ay1+33}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" fill="#64748b">(25,0%)</text>'

    def py_len(v):
        return by1 - ((v - 10.0) / 55.0) * (by1 - by0)

    grid_b = ""
    for val in [10, 20, 30, 40, 50, 60, 65]:
        y = py_len(val)
        grid_b += f'<line x1="{bx0}" y1="{y:.1f}" x2="{bx1}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>'
        grid_b += f'<text x="{bx0-8}" y="{y+4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="10.5" fill="#334155">{val}</text>'

    boxes_b = ""
    for i, c in enumerate(classes):
        cx = bx0 + (i + 0.5) * ((bx1 - bx0) / 4.0)
        for offset, d_cls, fill_c, stroke_c in [
            (-19, tr[c], "#bfdbfe", "#1d4ed8"),
            (19, te[c], "#ccfbf1", "#0f766e"),
        ]:
            d = d_cls["raw_words"]
            x = cx + offset
            yp5 = py_len(d["p5"])
            yq1 = py_len(d["q1"])
            ymed = py_len(d["median"])
            yq3 = py_len(d["q3"])
            yp95 = py_len(d["p95"])
            ymean = py_len(d["mean"])
            boxes_b += f'<line x1="{x:.1f}" y1="{yp95:.1f}" x2="{x:.1f}" y2="{yp5:.1f}" stroke="{stroke_c}" stroke-width="1.5"/>'
            boxes_b += f'<line x1="{x-8:.1f}" y1="{yp95:.1f}" x2="{x+8:.1f}" y2="{yp95:.1f}" stroke="{stroke_c}" stroke-width="1.5"/>'
            boxes_b += f'<line x1="{x-8:.1f}" y1="{yp5:.1f}" x2="{x+8:.1f}" y2="{yp5:.1f}" stroke="{stroke_c}" stroke-width="1.5"/>'
            boxes_b += f'<rect x="{x-13:.1f}" y="{yq3:.1f}" width="26" height="{yq1-yq3:.1f}" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.5"/>'
            boxes_b += f'<line x1="{x-13:.1f}" y1="{ymed:.1f}" x2="{x+13:.1f}" y2="{ymed:.1f}" stroke="#0f172a" stroke-width="2.2"/>'
            boxes_b += f'<polygon points="{x:.1f},{ymean-4.5:.1f} {x+4.5:.1f},{ymean:.1f} {x:.1f},{ymean+4.5:.1f} {x-4.5:.1f},{ymean:.1f}" fill="#dc2626" stroke="#ffffff" stroke-width="0.8"/>'
            boxes_b += f'<text x="{x:.1f}" y="{yp95-5:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.5" fill="{stroke_c}">{d["p95"]}</text>'
            boxes_b += f'<text x="{x:.1f}" y="{yp5+13:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.5" font-weight="bold" fill="#b91c1c">{fmt_vi(d["mean"], 1)}</text>'

        boxes_b += f'<text x="{cx:.1f}" y="{by1+18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#1e293b">{c}</text>'
        boxes_b += f'<text x="{cx:.1f}" y="{by1+33}" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.5" fill="#475569">({fmt_vi(tr[c]["clean_words"]["mean"], 1)} từ sạch)</text>'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <text x="{W/2}" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18.5" font-weight="bold" fill="#0f172a">
    PHÂN BỐ MẪU VÀ ĐỘ DÀI VĂN BẢN THEO CHỦ ĐỀ (BỘ DỮ LIỆU AG NEWS)
  </text>
  <text x="{W/2}" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#475569">
    Tập Train (120.000 mẫu, V = 64.108 từ sạch) &amp; Tập Test (7.600 mẫu, V = 21.377 từ sạch) — Cân bằng tuyệt đối 25,0%/lớp
  </text>

  <text x="{(ax0+ax1)/2}" y="86" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.2" font-weight="bold" fill="#1e293b">
    (a) Số lượng bài báo theo 4 chủ đề (Train vs. Test)
  </text>
  {grid_a}
  <line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{ax1}" y1="{ay0}" x2="{ax1}" y2="{ay1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{ax0}" y1="{ay1}" x2="{ax1}" y2="{ay1}" stroke="#334155" stroke-width="1.5"/>
  {bars_a}
  <text x="20" y="{(ay0+ay1)/2}" text-anchor="middle" transform="rotate(-90 20 {(ay0+ay1)/2})" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#1d4ed8">Số mẫu tập Train</text>
  <text x="546" y="{(ay0+ay1)/2}" text-anchor="middle" transform="rotate(90 546 {(ay0+ay1)/2})" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#0f766e">Số mẫu tập Test</text>

  <rect x="{ax0+10}" y="{ay0+6}" width="215" height="28" rx="5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="{ax0+20}" y="{ay0+14}" width="12" height="12" fill="#3b82f6" stroke="#1e40af"/>
  <text x="{ax0+37}" y="{ay0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#0f172a">Train (120.000)</text>
  <rect x="{ax0+125}" y="{ay0+14}" width="12" height="12" fill="#2dd4bf" stroke="#0f766e"/>
  <text x="{ax0+142}" y="{ay0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#0f172a">Test (7.600)</text>

  <text x="{(bx0+bx1)/2}" y="86" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.2" font-weight="bold" fill="#1e293b">
    (b) Phân phối độ dài văn bản (Từ thô: P5 – Q1 – Median – Q3 – P95)
  </text>
  {grid_b}
  <line x1="{bx0}" y1="{by0}" x2="{bx0}" y2="{by1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{bx0}" y1="{by1}" x2="{bx1}" y2="{by1}" stroke="#334155" stroke-width="1.5"/>
  {boxes_b}
  <text x="590" y="{(by0+by1)/2}" text-anchor="middle" transform="rotate(-90 590 {(by0+by1)/2})" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#334155">Số từ thô (Title + Description)</text>

  <rect x="{bx0+12}" y="{by0+6}" width="475" height="28" rx="5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="{bx0+22}" y="{by0+14}" width="14" height="12" fill="#bfdbfe" stroke="#1d4ed8"/>
  <text x="{bx0+41}" y="{by0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#0f172a">Train (Q1–Q3)</text>
  <rect x="{bx0+128}" y="{by0+14}" width="14" height="12" fill="#ccfbf1" stroke="#0f766e"/>
  <text x="{bx0+147}" y="{by0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#0f172a">Test (Q1–Q3)</text>
  <line x1="{bx0+230}" y1="{by0+20}" x2="{bx0+248}" y2="{by0+20}" stroke="#0f172a" stroke-width="2.2"/>
  <text x="{bx0+253}" y="{by0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#0f172a">Median</text>
  <polygon points="{bx0+310},{by0+15} {bx0+315},{by0+20} {bx0+310},{by0+25} {bx0+305},{by0+20}" fill="#dc2626"/>
  <text x="{bx0+320}" y="{by0+24}" font-family="Arial, sans-serif" font-size="10.5" fill="#b91c1c">Trung bình (Mean ở dưới P5)</text>

  <text x="35" y="535" font-family="Arial, sans-serif" font-size="11" fill="#334155">
    Thống kê toàn cục: Train TB = {fmt_vi(tr_ov['raw_words']['mean'])} từ thô ({fmt_vi(tr_ov['clean_words']['mean'])} từ sạch; {fmt_vi(tr_ov['chars']['mean'])} ký tự) | Test TB = {fmt_vi(te_ov['raw_words']['mean'])} từ thô ({fmt_vi(te_ov['clean_words']['mean'])} từ sạch; {fmt_vi(te_ov['chars']['mean'])} ký tự).
  </text>
  <text x="35" y="555" font-family="Arial, sans-serif" font-size="11" font-style="italic" fill="#64748b">
    Nguồn: Đo trực tiếp trên toàn bộ train.csv (120.000 mẫu) và test.csv (7.600 mẫu) bằng hàm clean_words() của main.py.
  </text>
</svg>'''
    render_svg_to_png(svg, "fig2_dataset_distribution.png", dpi=300)


def draw_cm_panel(cm, labels, x0, y0, cell_w, cell_h, title, subtitle, vmax):
    out = f'<text x="{x0 + 2*cell_w}" y="{y0-36}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.2" font-weight="bold" fill="#0f172a">{title}</text>'
    out += f'<text x="{x0 + 2*cell_w}" y="{y0-18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#475569">{subtitle}</text>'
    for r in range(4):
        row_sum = sum(cm[r])
        out += f'<text x="{x0-10}" y="{y0 + r*cell_h + cell_h/2 + 4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#1e293b">{labels[r]}</text>'
        for c in range(4):
            val = cm[r][c]
            pct = val / row_sum * 100.0 if row_sum else 0.0
            ratio = val / vmax if vmax else 0.0
            if r == c:
                rr = int(239 - ratio * (239 - 29))
                gg = int(246 - ratio * (246 - 78))
                bb = int(255 - ratio * (255 - 216))
                fill = f"rgb({rr},{gg},{bb})"
                txt_col = "#ffffff" if ratio > 0.45 else "#0f172a"
            else:
                err_ratio = min(1.0, val / (vmax * 0.12)) if vmax else 0.0
                rr = 255
                gg = int(250 - err_ratio * 95)
                bb = int(248 - err_ratio * 115)
                fill = f"rgb({rr},{gg},{bb})"
                txt_col = "#991b1b" if err_ratio > 0.4 else "#334155"

            cx = x0 + c * cell_w
            cy = y0 + r * cell_h
            out += f'<rect x="{cx}" y="{cy}" width="{cell_w}" height="{cell_h}" fill="{fill}" stroke="#cbd5e1" stroke-width="1.2"/>'
            fw = "bold" if (r == c or val >= 100) else "normal"
            val_str = f"{val:,}".replace(",", ".")
            out += f'<text x="{cx + cell_w/2}" y="{cy + cell_h/2 - 3:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.5" font-weight="{fw}" fill="{txt_col}">{val_str}</text>'
            out += f'<text x="{cx + cell_w/2}" y="{cy + cell_h/2 + 15:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" fill="{txt_col}">({fmt_vi(pct, 1)}%)</text>'

    for c in range(4):
        out += f'<text x="{x0 + c*cell_w + cell_w/2}" y="{y0 + 4*cell_h + 20}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#1e293b">{labels[c]}</text>'

    out += f'<text x="{x0 + 2*cell_w}" y="{y0 + 4*cell_h + 44}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#334155">Nhãn dự đoán (Predicted Label)</text>'
    out += f'<text x="{x0 - 80}" y="{y0 + 2*cell_h}" text-anchor="middle" transform="rotate(-90 {x0 - 80} {y0 + 2*cell_h})" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#334155">Nhãn thực tế (True Label)</text>'
    return out


def generate_fig3(res):
    labels = ["World", "Sports", "Business", "Sci/Tech"]
    nb = res["nb_eval_7600"]
    rag = res["rag_engine_k5_7600"]
    err = res["error_analysis_7600"]

    W, H = 1180, 560
    cell_w, cell_h = 104, 72

    p1 = draw_cm_panel(
        nb["confusion_matrix"], labels, 120, 128, cell_w, cell_h,
        "(a) Multinomial Naive Bayes (N = 7.600)",
        f"Accuracy = {fmt_vi(nb['accuracy_pct'])}% ({nb['correct']:,}/7.600) | Macro-F1 = {fmt_vi(nb['macro_f1'], 4)}".replace(",", "."),
        1900.0,
    )
    # Fix comma replaced inside subtitle
    sub1 = f"Accuracy = {fmt_vi(nb['accuracy_pct'])}% (6.858/7.600) | Macro-F1 = {fmt_vi(nb['macro_f1'], 4)} | 0,10 ms/mẫu"
    sub2 = f"Accuracy = {fmt_vi(rag['accuracy_pct'])}% (6.930/7.600) | Macro-F1 = {fmt_vi(rag['macro_f1'], 4)} | {fmt_vi(rag['latency_ms'])} ms/mẫu"

    p1 = draw_cm_panel(nb["confusion_matrix"], labels, 120, 128, cell_w, cell_h,
                       "(a) Multinomial Naive Bayes (N = 7.600)", sub1, 1900.0)
    p2 = draw_cm_panel(rag["confusion_matrix"], labels, 700, 128, cell_w, cell_h,
                       "(b) Okapi BM25 + RAGReasoningEngine (k = 5, N = 7.600)", sub2, 1900.0)

    nb_bs = err["nb"]["biz_to_scitech"]
    nb_sb = err["nb"]["scitech_to_biz"]
    rag_bs = err["rag_engine_k5"]["biz_to_scitech"]
    rag_sb = err["rag_engine_k5"]["scitech_to_biz"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <text x="{W/2}" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18.5" font-weight="bold" fill="#0f172a">
    SO SÁNH MA TRẬN NHẦM LẪN TRÊN ĐỦ 7.600 MẪU KIỂM THỬ (AG NEWS)
  </text>
  <text x="{W/2}" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#475569">
    Đối chiếu trực tiếp Multinomial Naive Bayes Baseline với Okapi BM25 + RAGReasoningEngine (k = 5)
  </text>

  {p1}
  {p2}

  <rect x="35" y="484" width="1110" height="58" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
  <text x="50" y="505" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#0f172a">
    Phân tích thực đo (7.600 mẫu):
  </text>
  <text x="235" y="505" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    • Tổng lỗi giảm từ 742 ca (Naive Bayes) xuống còn 670 ca (BM25 + RAGReasoningEngine), cải thiện +0,94 điểm phần trăm (+72 ca đúng).
  </text>
  <text x="50" y="526" font-family="Arial, sans-serif" font-size="11" fill="#1e293b">
    • Cặp giao thoa Business ↔ Sci/Tech giảm từ {nb_bs + nb_sb} lỗi ({nb_bs} Biz→Sci/Tech + {nb_sb} Sci/Tech→Biz) xuống {rag_bs + rag_sb} lỗi ({rag_bs} + {rag_sb}); riêng chiều Business→Sci/Tech giảm 21,8%.
  </text>
</svg>'''
    render_svg_to_png(svg, "fig3_confusion_matrices.png", dpi=300)


def generate_fig4(res):
    nb = res["nb_eval_7600"]
    pure = res["pure_bm25_k5_7600"]
    rag = res["rag_engine_k5_7600"]

    models = [
        {"name": "Multinomial Naive Bayes", "tag": "[Thực đo CLI, N=7.600]", "prov": "nb",
         "acc": nb["accuracy_pct"], "f1": nb["macro_f1"] * 100.0, "info": f"{fmt_vi(nb['latency_ms'])} ms/mẫu (CPU)"},
        {"name": "Okapi BM25 thuần (k=5)", "tag": "[Thực đo CLI, N=7.600]", "prov": "pure",
         "acc": pure["accuracy_pct"], "f1": pure["macro_f1"] * 100.0, "info": f"{fmt_vi(pure['latency_ms'])} ms/mẫu (CPU)"},
        {"name": "BM25 + RAGReasoningEngine (k=5)", "tag": "[Thực đo CLI, N=7.600]", "prov": "rag",
         "acc": rag["accuracy_pct"], "f1": rag["macro_f1"] * 100.0, "info": f"{fmt_vi(rag['latency_ms'])} ms/mẫu (CPU)"},
        {"name": "Standard BERT (Base)", "tag": "[Baban et al., 2025]", "prov": "paper",
         "acc": 94.00, "f1": 94.00, "info": "Tesla V100 | Rob: 0,72"},
        {"name": "Multi-Agent BERT", "tag": "[Baban et al., 2025]", "prov": "paper",
         "acc": 96.80, "f1": 96.00, "info": "+10% BERT | Rob: 0,88"},
    ]

    prov_colors = {
        "nb": ("#64748b", "#cbd5e1", "#334155"),
        "pure": ("#0284c7", "#bae6fd", "#0369a1"),
        "rag": ("#059669", "#6ee7b7", "#065f46"),
        "paper": ("#7c3aed", "#c4b5fd", "#5b21b6"),
    }

    W, H = 1180, 560
    ax0, ax1, ay0, ay1 = 295, 895, 125, 435

    def px_acc(v):
        return ax0 + ((v - 84.0) / 16.0) * (ax1 - ax0)

    grid_a = ""
    for v in [84, 88, 92, 96, 100]:
        x = px_acc(v)
        grid_a += f'<line x1="{x:.1f}" y1="{ay0}" x2="{x:.1f}" y2="{ay1}" stroke="#e2e8f0" stroke-width="1"/>'
        grid_a += f'<text x="{x:.1f}" y="{ay1+18}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" fill="#334155">{v}%</text>'

    rows_svg = ""
    row_h = (ay1 - ay0) / len(models)
    for i, m in enumerate(models):
        cy = ay0 + (i + 0.5) * row_h
        c_dark, c_light, c_txt = prov_colors[m["prov"]]

        if m["prov"] == "rag":
            rows_svg += f'<rect x="24" y="{cy - row_h/2 + 3:.1f}" width="1128" height="{row_h - 6:.1f}" rx="5" fill="#ecfdf5" opacity="0.7"/>'
        elif m["prov"] == "pure":
            rows_svg += f'<rect x="24" y="{cy - row_h/2 + 3:.1f}" width="1128" height="{row_h - 6:.1f}" rx="5" fill="#f0f9ff" opacity="0.7"/>'

        rows_svg += f'<text x="{ax0-12}" y="{cy-3:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#0f172a">{m["name"]}</text>'
        rows_svg += f'<text x="{ax0-12}" y="{cy+13:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="{c_txt}">{m["tag"]}</text>'

        w_acc = px_acc(m["acc"]) - ax0
        w_f1 = px_acc(m["f1"]) - ax0
        rows_svg += f'<rect x="{ax0}" y="{cy-17:.1f}" width="{w_acc:.1f}" height="15" rx="2" fill="{c_dark}"/>'
        rows_svg += f'<text x="{ax0+w_acc+8:.1f}" y="{cy-5:.1f}" font-family="Arial, sans-serif" font-size="10.8" font-weight="bold" fill="{c_txt}">{fmt_vi(m["acc"], 2)}%</text>'

        rows_svg += f'<rect x="{ax0}" y="{cy+2:.1f}" width="{w_f1:.1f}" height="14" rx="2" fill="{c_light}" stroke="{c_dark}" stroke-width="0.9"/>'
        rows_svg += f'<text x="{ax0+w_f1+8:.1f}" y="{cy+13:.1f}" font-family="Arial, sans-serif" font-size="10.2" fill="#334155">F1: {fmt_vi(m["f1"]/100.0, 4)}</text>'

        rows_svg += f'<text x="1142" y="{cy+4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="10.8" font-weight="bold" fill="#1e293b">{m["info"]}</text>'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <text x="{W/2}" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18.5" font-weight="bold" fill="#0f172a">
    SO SÁNH HIỆU NĂNG CÁC MÔ HÌNH PHÂN LOẠI TIN TỨC TRÊN AG NEWS (7.600 MẪU)
  </text>
  <text x="{W/2}" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#475569">
    Đối chiếu 3 cấu hình đo trực tiếp từ main.py (CPU, không GPU) và 2 mô hình công bố từ Baban et al. (2025, Table 1)
  </text>

  <rect x="90" y="70" width="1000" height="28" rx="6" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="112" y="78" width="14" height="12" rx="2" fill="#64748b"/>
  <text x="132" y="88" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#334155">Naive Bayes (Thực đo CLI)</text>
  <rect x="335" y="78" width="14" height="12" rx="2" fill="#0284c7"/>
  <text x="355" y="88" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#0369a1">BM25 thuần (Thực đo CLI)</text>
  <rect x="575" y="78" width="14" height="12" rx="2" fill="#059669"/>
  <text x="595" y="88" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#065f46">BM25 + RAG Engine (Thực đo CLI)</text>
  <rect x="855" y="78" width="14" height="12" rx="2" fill="#7c3aed"/>
  <text x="875" y="88" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#5b21b6">Baban et al. (2025)</text>

  <text x="{(ax0+ax1)/2}" y="116" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#1e293b">
    Độ chính xác Accuracy (%) [Thanh đậm] &amp; Macro-F1 [Thanh nhạt]
  </text>
  <text x="1142" y="116" text-anchor="end" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#1e293b">
    Độ trễ / Bền vững (Rob.)
  </text>

  {grid_a}
  {rows_svg}

  <line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{ax0}" y1="{ay1}" x2="{ax1}" y2="{ay1}" stroke="#334155" stroke-width="1.5"/>
  <text x="{(ax0+ax1)/2}" y="{ay1+40}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#334155">Độ chính xác (%) / Macro-F1 (×100)</text>

  <text x="28" y="508" font-family="Arial, sans-serif" font-size="10.8" fill="#334155">
    Ghi chú khoa học: 3 cấu hình CLI chạy hoàn toàn trên CPU không GPU và không dùng khóa API LLM, đều vượt mốc 90% (BM25 + RAG Engine đạt {fmt_vi(rag['accuracy_pct'])}%).
  </text>
  <text x="28" y="528" font-family="Arial, sans-serif" font-size="10.8" font-style="italic" fill="#64748b">
    Standard BERT (94,00%) và Multi-Agent BERT (96,80%) trích nguyên bản từ Baban et al. (2025, Table 1) huấn luyện trên NVIDIA Tesla V100 (không công bố độ trễ ms).
  </text>
</svg>'''
    render_svg_to_png(svg, "fig4_model_comparison.png", dpi=300)


def generate_fig5(res):
    ks = [1, 3, 5, 7, 10]
    k_labels = ["k=1", "k=3", "k=5*", "k=7", "k=10"]
    ab = res["ablation_7600"]
    acc_pure = [ab[str(k)]["pure_bm25"]["accuracy_pct"] for k in ks]
    acc_rag = [ab[str(k)]["rag_engine"]["accuracy_pct"] for k in ks]
    words = [ab[str(k)]["prompt_avg_words"] for k in ks]
    toks = [ab[str(k)]["prompt_est_tokens"] for k in ks]

    W, H = 1160, 560
    lx0, lx1, ly0, ly1 = 78, 545, 105, 425
    rx0, rx1, ry0, ry1 = 665, 1115, 105, 425

    def px_x(i, x0, x1, pad=45):
        return (x0 + pad) + (i / (len(ks) - 1)) * (x1 - x0 - 2 * pad)

    def py_acc(v):
        # scale 88.0 to 93.0
        return ly1 - ((v - 88.0) / 5.0) * (ly1 - ly0)

    def py_tok(v):
        return ry1 - (v / 1200.0) * (ry1 - ry0)

    grid_left = ""
    for v in [88, 89, 90, 91, 92, 93]:
        y = py_acc(v)
        grid_left += f'<line x1="{lx0}" y1="{y:.1f}" x2="{lx1}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>'
        grid_left += f'<text x="{lx0-8}" y="{y+4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" fill="#334155">{v}%</text>'

    grid_right = ""
    for v in [0, 300, 600, 900, 1200]:
        y = py_tok(v)
        grid_right += f'<line x1="{rx0}" y1="{y:.1f}" x2="{rx1}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>'
        grid_right += f'<text x="{rx0-8}" y="{y+4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" fill="#0f766e">{v:,}</text>'.replace(",", ".")

    rag_pts = " ".join(f"{px_x(i, lx0, lx1):.1f},{py_acc(acc_rag[i]):.1f}" for i in range(len(ks)))
    pure_pts = " ".join(f"{px_x(i, lx0, lx1):.1f},{py_acc(acc_pure[i]):.1f}" for i in range(len(ks)))
    tok_pts = " ".join(f"{px_x(i, rx0, rx1):.1f},{py_tok(toks[i]):.1f}" for i in range(len(ks)))

    k5_x = px_x(2, lx0, lx1)

    dots_left = ""
    x_ticks_left = ""
    x_ticks_right = ""
    bars_right = ""

    # Carefully separate label offsets so rag & pure values never collide with lines
    rag_offsets = [(18, -14), (24, 15), (-22, -14), (-14, -14), (0, 20)]
    pure_offsets = [(0, 20), (-20, -14), (22, 16), (14, 18), (0, -14)]

    for i, lbl in enumerate(k_labels):
        xl = px_x(i, lx0, lx1)
        xr = px_x(i, rx0, rx1)
        fw = "bold" if i == 2 else "normal"
        col = "#b45309" if i == 2 else "#334155"
        x_ticks_left += f'<text x="{xl:.1f}" y="{ly1+20}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" font-weight="{fw}" fill="{col}">{lbl}</text>'
        x_ticks_right += f'<text x="{xr:.1f}" y="{ry1+20}" text-anchor="middle" font-family="Arial, sans-serif" font-size="11.5" font-weight="{fw}" fill="{col}">{lbl}</text>'

        yr = py_acc(acc_rag[i])
        yp = py_acc(acc_pure[i])

        # Pure BM25 square marker + pill label
        dots_left += f'<rect x="{xl-4:.1f}" y="{yp-4:.1f}" width="8" height="8" fill="#0284c7" stroke="#ffffff" stroke-width="1.2"/>'
        dxp, dyp = pure_offsets[i]
        dots_left += f'<rect x="{xl+dxp-24:.1f}" y="{yp+dyp-11:.1f}" width="48" height="14" rx="3" fill="#ffffff" opacity="0.88"/>'
        dots_left += f'<text x="{xl+dxp:.1f}" y="{yp+dyp:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.2" font-weight="bold" fill="#0369a1">{fmt_vi(acc_pure[i], 2)}%</text>'

        # RAG Engine circle marker + pill label
        dots_left += f'<circle cx="{xl:.1f}" cy="{yr:.1f}" r="5" fill="#059669" stroke="#ffffff" stroke-width="1.4"/>'
        dxr, dyr = rag_offsets[i]
        dots_left += f'<rect x="{xl+dxr-25:.1f}" y="{yr+dyr-11:.1f}" width="50" height="14" rx="3" fill="#ffffff" opacity="0.88"/>'
        dots_left += f'<text x="{xl+dxr:.1f}" y="{yr+dyr:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" font-weight="bold" fill="#065f46">{fmt_vi(acc_rag[i], 2)}%</text>'

        # Right panel token bars: token count above bar, word count neatly inside top of bar
        yt = py_tok(toks[i])
        bh = ry1 - yt
        bar_col = "#0d9488" if i == 2 else "#99f6e4"
        in_txt_col = "#ffffff" if i == 2 else "#134e4a"
        tok_str = f"~{toks[i]:,}".replace(",", ".") + " tok"
        bars_right += f'<rect x="{xr-24:.1f}" y="{yt:.1f}" width="48" height="{bh:.1f}" fill="{bar_col}" stroke="#0f766e" stroke-width="1.3"/>'
        bars_right += f'<text x="{xr:.1f}" y="{yt-8:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10.5" font-weight="bold" fill="#0f766e">{tok_str}</text>'
        bars_right += f'<text x="{xr:.1f}" y="{yt+16:.1f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="9.2" font-weight="bold" fill="{in_txt_col}">({fmt_vi(words[i], 0)} từ)</text>'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="#ffffff"/>
  <text x="{W/2}" y="34" text-anchor="middle" font-family="Arial, sans-serif" font-size="18" font-weight="bold" fill="#0f172a">
    KHẢO SÁT SIÊU THAM SỐ k (ABLATION STUDY THỰC ĐO TRÊN 7.600 MẪU)
  </text>
  <text x="{W/2}" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#475569">
    Ảnh hưởng của k ∈ {{1, 3, 5, 7, 10}} đến Accuracy (Pure BM25 vs. BM25 + RAGReasoningEngine) và Độ dài Augmented Prompt
  </text>

  <text x="{(lx0+lx1)/2}" y="86" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.2" font-weight="bold" fill="#1e293b">
    (a) Độ chính xác Accuracy (%) theo số bài tham chiếu k
  </text>

  <rect x="{k5_x-28:.1f}" y="{ly0}" width="56" height="{ly1-ly0}" fill="#fef3c7" opacity="0.65"/>
  <line x1="{k5_x:.1f}" y1="{ly0}" x2="{k5_x:.1f}" y2="{ly1}" stroke="#d97706" stroke-width="1.4" stroke-dasharray="5,4"/>
  <text x="{k5_x:.1f}" y="{ly0+15}" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#b45309">Mặc định (k=5)</text>

  {grid_left}
  <line x1="{lx0}" y1="{ly0}" x2="{lx0}" y2="{ly1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{lx0}" y1="{ly1}" x2="{lx1}" y2="{ly1}" stroke="#334155" stroke-width="1.5"/>

  <polyline points="{pure_pts}" fill="none" stroke="#0284c7" stroke-width="2.4" stroke-dasharray="6,3"/>
  <polyline points="{rag_pts}" fill="none" stroke="#059669" stroke-width="2.8"/>
  {dots_left}
  {x_ticks_left}

  <text x="22" y="{(ly0+ly1)/2}" text-anchor="middle" transform="rotate(-90 22 {(ly0+ly1)/2})" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#1e293b">Độ chính xác Accuracy (%)</text>
  <text x="{(lx0+lx1)/2}" y="{ly1+42}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#334155">Số lượng bài báo truy xuất (k)</text>

  <rect x="278" y="346" width="254" height="58" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2"/>
  <line x1="290" y1="365" x2="320" y2="365" stroke="#059669" stroke-width="2.8"/>
  <circle cx="305" cy="365" r="4" fill="#059669"/>
  <text x="328" y="369" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#065f46">BM25 + RAGReasoningEngine</text>
  <line x1="290" y1="388" x2="320" y2="388" stroke="#0284c7" stroke-width="2.4" stroke-dasharray="5,3"/>
  <rect x="301" y="384" width="8" height="8" fill="#0284c7"/>
  <text x="328" y="392" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#0369a1">Okapi BM25 thuần</text>

  <text x="{(rx0+rx1)/2}" y="86" text-anchor="middle" font-family="Arial, sans-serif" font-size="13.2" font-weight="bold" fill="#1e293b">
    (b) Độ dài Augmented Prompt tăng tuyến tính theo k
  </text>

  {grid_right}
  <line x1="{rx0}" y1="{ry0}" x2="{rx0}" y2="{ry1}" stroke="#334155" stroke-width="1.5"/>
  <line x1="{rx0}" y1="{ry1}" x2="{rx1}" y2="{ry1}" stroke="#334155" stroke-width="1.5"/>
  {bars_right}
  {x_ticks_right}

  <rect x="{rx0+14}" y="{ry0+10}" width="295" height="72" rx="6" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.2"/>
  <text x="{rx0+24}" y="{ry0+29}" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#0f766e">Đánh đổi đo thực tế (k=5 vs. k=10):</text>
  <text x="{rx0+24}" y="{ry0+48}" font-family="Arial, sans-serif" font-size="10.5" fill="#1e293b">• Accuracy tăng thêm +0,69% (91,18% → 91,87%)</text>
  <text x="{rx0+24}" y="{ry0+66}" font-family="Arial, sans-serif" font-size="10.5" fill="#b91c1c">• Kích thước Prompt tăng +67,5% (609 → 1.020 tok)</text>

  <text x="610" y="{(ry0+ry1)/2}" text-anchor="middle" transform="rotate(-90 610 {(ry0+ry1)/2})" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#0f766e">Số Token ước lượng (~chars / 4)</text>
  <text x="{(rx0+rx1)/2}" y="{ry1+42}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#334155">Số lượng bài báo truy xuất (k)</text>

  <text x="32" y="532" font-family="Arial, sans-serif" font-size="11" font-style="italic" fill="#64748b">
    Nguồn: Đo trực tiếp trên đủ 7.600 mẫu test.csv bằng construct_augmented_prompt() và main.py (*k = 5 là cấu hình mặc định; số token ước lượng theo chars / 4).
  </text>
</svg>'''
    render_svg_to_png(svg, "fig5_ablation_k.png", dpi=300)


def main():
    json_path = os.path.join(BASE_DIR, "exp_results.json")
    with open(json_path, "r", encoding="utf-8") as f:
        res = json.load(f)

    generate_fig1(res)
    generate_fig2(res)
    generate_fig3(res)
    generate_fig4(res)
    generate_fig5(res)
    print("ALL 5 NEW CHARTS GENERATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
