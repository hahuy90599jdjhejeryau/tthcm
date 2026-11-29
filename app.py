from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "questions.json"

st.set_page_config(
    page_title="Ôn tập Tư tưởng Hồ Chí Minh",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_data
def load_questions() -> list[dict[str, Any]]:
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or len(data) != 150:
        raise ValueError("questions.json cần có đủ 150 câu hỏi.")
    return data

questions = load_questions()
question_by_id = {q["id"]: q for q in questions}

# ---------- Session state ----------
def init_state() -> None:
    defaults = {
        "mode": "Luyện tập",
        "practice_answers": {},
        "exam_answers": {},
        "exam_submitted": False,
        "exam_order": list(range(1, 151)),
        "practice_order": list(range(1, 151)),
        "practice_index": 0,
        "exam_index": 0,
        "option_orders": {},
        "shuffle_questions": False,
        "shuffle_options": False,
        "exam_round": 1,
        "practice_round": 1,
        "last_exam_answers": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

# ---------- Styling ----------
st.markdown("""
<style>
:root { color-scheme: light; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1100px; }
.hero {
  padding: 1.25rem 1.45rem; border-radius: 18px;
  background: linear-gradient(120deg, #eaf3ff 0%, #f4f8ff 58%, #eef8f5 100%);
  border: 1px solid #d9e6f5; margin-bottom: 1rem;
}
.hero h1 { margin: 0; color: #17365d; font-size: clamp(1.45rem, 3vw, 2.15rem); }
.hero p { margin: .4rem 0 0; color: #4b6078; }
.question-card {
  padding: 1.1rem 1.25rem; background: #ffffff; border: 1px solid #dce5ef;
  border-radius: 16px; margin: .65rem 0 1rem; box-shadow: 0 2px 12px rgba(20,45,75,.04);
}
.q-number { color: #54718e; font-size: .9rem; font-weight: 700; margin-bottom: .35rem; }
.q-text { color: #1d2d3d; font-size: 1.08rem; line-height: 1.65; font-weight: 600; }
.small-muted { color: #64748b; font-size: .88rem; }
.answer-box { padding: .85rem 1rem; border-radius: 12px; background: #f5f8fc; border: 1px solid #dce5ef; }
div.stButton > button { border-radius: 10px; min-height: 2.6rem; }
[data-testid="stMetric"] { background: #f7f9fc; border: 1px solid #e3eaf2; padding: .8rem; border-radius: 12px; }
@media (max-width: 640px) {
 .block-container { padding-left: .8rem; padding-right: .8rem; }
 .question-card { padding: .9rem; }
 .q-text { font-size: 1rem; }
}
</style>
<div class="hero">
  <h1>📚 Ôn tập Tư tưởng Hồ Chí Minh</h1>
  <p>150 câu trắc nghiệm · Luyện tập có giải thích · Thi thử và xem lại câu sai</p>
</div>
""", unsafe_allow_html=True)

# ---------- Helpers ----------
def option_order_for(q: dict[str, Any]) -> list[dict[str, str]]:
    qid = q["id"]
    cache_key = f"{qid}_{int(st.session_state.shuffle_options)}_{st.session_state.practice_round}_{st.session_state.exam_round}"
    if cache_key not in st.session_state.option_orders:
        options = [dict(o) for o in q["options"]]
        if st.session_state.shuffle_options:
            random.shuffle(options)
        st.session_state.option_orders[cache_key] = options
    return st.session_state.option_orders[cache_key]


def display_options(q: dict[str, Any]) -> tuple[list[str], dict[str, str]]:
    opts = option_order_for(q)
    labels = ["A", "B", "C", "D", "E"]
    choices: list[str] = []
    mapping: dict[str, str] = {}
    for i, op in enumerate(opts):
        display_letter = labels[i]
        choices.append(f"{display_letter}. {op['text']}")
        mapping[display_letter] = op["source_letter"]
    return choices, mapping


def get_source_letter_from_label(value: str | None, mapping: dict[str, str]) -> str | None:
    if not value:
        return None
    letter = value.split(".", 1)[0].strip()
    return mapping.get(letter)


def option_text(q: dict[str, Any], source_letter: str | None) -> str:
    for o in q["options"]:
        if o["source_letter"] == source_letter:
            return o["text"]
    return ""


def feedback(q: dict[str, Any], chosen: str | None) -> None:
    right = q["correct"]
    right_text = option_text(q, right)
    if chosen == right:
        st.success("✅ Chính xác!")
    else:
        st.error("❌ Chưa chính xác. Đáp án theo bảng hiện tại: " + right + ". " + right_text)
    st.markdown("**Giải thích ngắn:** " + q["explanation"])
    if q.get("warning"):
        st.warning("Lưu ý đối chiếu: " + q["warning"])


def stats_row(answers: dict[int, str]) -> None:
    total_done = len(answers)
    correct = sum(1 for qid, ans in answers.items() if question_by_id[qid]["correct"] == ans)
    wrong = total_done - correct
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Đã làm", f"{total_done}/150")
    c2.metric("Đúng", correct)
    c3.metric("Sai", wrong)
    c4.metric("Tỷ lệ đúng", f"{(correct / total_done * 100):.1f}%" if total_done else "—")
    st.progress(total_done / 150)


def reset_all() -> None:
    for key in ["practice_answers", "exam_answers", "last_exam_answers", "exam_submitted", "practice_index", "exam_index", "option_orders"]:
        if key in st.session_state:
            del st.session_state[key]
    st.session_state.practice_answers = {}
    st.session_state.exam_answers = {}
    st.session_state.last_exam_answers = {}
    st.session_state.exam_submitted = False
    st.session_state.practice_index = 0
    st.session_state.exam_index = 0
    st.session_state.option_orders = {}
    st.session_state.exam_round += 1
    st.session_state.practice_round += 1
    ids = list(range(1, 151))
    if st.session_state.shuffle_questions:
        random.shuffle(ids)
    st.session_state.practice_order = ids.copy()
    st.session_state.exam_order = ids.copy()


# ---------- Sidebar ----------
with st.sidebar:
    st.header("⚙️ Cài đặt ôn tập")
    mode = st.radio("Chế độ", ["Luyện tập", "Thi thử", "Ôn câu sai"], key="mode")
    st.divider()
    st.session_state.shuffle_questions = st.checkbox("Xáo trộn thứ tự câu hỏi", value=st.session_state.shuffle_questions)
    st.session_state.shuffle_options = st.checkbox("Xáo trộn thứ tự đáp án", value=st.session_state.shuffle_options)
    st.caption("Khi đổi cách xáo trộn, nhấn Làm mới để áp dụng nhất quán cho lượt mới.")
    if st.button("🔄 Làm mới lượt ôn", use_container_width=True):
        reset_all()
        st.rerun()
    st.divider()
    st.caption("Nguồn dữ liệu: file câu hỏi đã làm sạch và bảng đáp án 150 câu bạn cung cấp.")
    st.caption("Có thể chỉnh câu hỏi, đáp án và phần giải thích trong questions.json.")

# Set order on first load / after state reset.
if len(st.session_state.practice_order) != 150:
    ids = list(range(1, 151))
    if st.session_state.shuffle_questions:
        random.shuffle(ids)
    st.session_state.practice_order = ids
if len(st.session_state.exam_order) != 150:
    ids = list(range(1, 151))
    if st.session_state.shuffle_questions:
        random.shuffle(ids)
    st.session_state.exam_order = ids

# ---------- Practice mode ----------
if mode == "Luyện tập":
    st.subheader("Luyện tập từng câu")
    st.write("Chọn một phương án để xem đúng/sai và giải thích ngay bên dưới.")
    stats_row(st.session_state.practice_answers)
    order = st.session_state.practice_order
    idx = max(0, min(st.session_state.practice_index, len(order)-1))
    qid = order[idx]
    q = question_by_id[qid]
    st.markdown(f'<div class="question-card"><div class="q-number">CÂU {qid} / 150</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)
    choices, mapping = display_options(q)
    selected = st.radio("Các phương án", choices, index=None, key=f"practice_choice_{qid}_{st.session_state.practice_round}", label_visibility="collapsed")
    chosen = get_source_letter_from_label(selected, mapping)
    if chosen:
        st.session_state.practice_answers[qid] = chosen
        feedback(q, chosen)
    elif qid in st.session_state.practice_answers:
        feedback(q, st.session_state.practice_answers[qid])
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("← Câu trước", disabled=(idx == 0), use_container_width=True):
            st.session_state.practice_index = idx - 1
            st.rerun()
    with col2:
        st.caption(f"Đang ở vị trí {idx+1} trong lượt ôn")
    with col3:
        if st.button("Câu tiếp →", disabled=(idx == 149), use_container_width=True):
            st.session_state.practice_index = idx + 1
            st.rerun()
    jump_to = st.selectbox("Đi nhanh đến câu", order, index=idx, format_func=lambda n: f"Câu {n}", key=f"practice_jump_{st.session_state.practice_round}_{idx}")
    if jump_to != qid:
        st.session_state.practice_index = order.index(jump_to)
        st.rerun()

# ---------- Exam mode ----------
elif mode == "Thi thử":
    st.subheader("Thi thử 150 câu")
    st.write("Chọn đáp án cho từng câu. Trong lúc làm bài sẽ chưa hiện đúng/sai; nộp bài để xem điểm và lời giải.")
    if not st.session_state.exam_submitted:
        stats_row(st.session_state.exam_answers)
        order = st.session_state.exam_order
        idx = max(0, min(st.session_state.exam_index, 149))
        qid = order[idx]
        q = question_by_id[qid]
        st.markdown(f'<div class="question-card"><div class="q-number">CÂU {qid} / 150</div><div class="q-text">{q["question"]}</div></div>', unsafe_allow_html=True)
        choices, mapping = display_options(q)
        old_source = st.session_state.exam_answers.get(qid)
        # Reconstruct currently displayed letter from the stable option order.
        default_idx = None
        if old_source:
            for i, op in enumerate(option_order_for(q)):
                if op["source_letter"] == old_source:
                    default_idx = i
                    break
        selected = st.radio("Các phương án", choices, index=default_idx, key=f"exam_choice_{qid}_{st.session_state.exam_round}", label_visibility="collapsed")
        chosen = get_source_letter_from_label(selected, mapping)
        if chosen:
            st.session_state.exam_answers[qid] = chosen
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if st.button("← Câu trước", disabled=(idx == 0), use_container_width=True):
                st.session_state.exam_index = idx - 1
                st.rerun()
        with col2:
            st.caption(f"Đã trả lời {len(st.session_state.exam_answers)}/150 câu")
        with col3:
            if st.button("Câu tiếp →", disabled=(idx == 149), use_container_width=True):
                st.session_state.exam_index = idx + 1
                st.rerun()
        jump_to = st.selectbox("Đi nhanh đến câu", order, index=idx, format_func=lambda n: f"Câu {n}", key=f"exam_jump_{st.session_state.exam_round}_{idx}")
        if jump_to != qid:
            st.session_state.exam_index = order.index(jump_to)
            st.rerun()
        unanswered = 150 - len(st.session_state.exam_answers)
        st.info(f"Còn {unanswered} câu chưa trả lời.")
        if st.button("NỘP BÀI", type="primary", use_container_width=True):
            st.session_state.last_exam_answers = dict(st.session_state.exam_answers)
            st.session_state.exam_submitted = True
            st.rerun()
    else:
        results = st.session_state.last_exam_answers
        correct_ids = [qid for qid, ans in results.items() if question_by_id[qid]["correct"] == ans]
        wrong_ids = [qid for qid, ans in results.items() if question_by_id[qid]["correct"] != ans]
        blank_ids = [qid for qid in range(1, 151) if qid not in results]
        score = len(correct_ids) / 150 * 10
        a, b, c, d = st.columns(4)
        a.metric("Điểm quy đổi", f"{score:.2f}/10")
        b.metric("Đúng", len(correct_ids))
        c.metric("Sai", len(wrong_ids))
        d.metric("Bỏ trống", len(blank_ids))
        st.progress(len(correct_ids) / 150)
        st.success("Đã chấm bài. Phần dưới đây hiển thị các câu sai/bỏ trống và giải thích.")
        if wrong_ids or blank_ids:
            for qid in sorted(wrong_ids + blank_ids):
                q = question_by_id[qid]
                chosen = results.get(qid)
                with st.expander(f"Câu {qid} — {'Bỏ trống' if chosen is None else 'Sai'}"):
                    st.write(q["question"])
                    st.write("**Bạn chọn:** " + (f"{chosen}. {option_text(q, chosen)}" if chosen else "Chưa chọn"))
                    st.write("**Đáp án theo bảng hiện tại:** " + q["correct"] + ". " + option_text(q, q["correct"]))
                    st.write("**Giải thích:** " + q["explanation"])
                    if q.get("warning"):
                        st.warning(q["warning"])
        else:
            st.balloons()
            st.success("Bạn đã trả lời đúng toàn bộ 150 câu!")
        with st.expander("Xem toàn bộ đáp án và giải thích"):
            for qid in range(1, 151):
                q = question_by_id[qid]
                st.markdown(f"**Câu {qid}. Đáp án {q['correct']}** — {option_text(q, q['correct'])}")
                st.caption(q["explanation"])
        if st.button("Làm đề mới", type="primary", use_container_width=True):
            st.session_state.exam_answers = {}
            st.session_state.last_exam_answers = {}
            st.session_state.exam_submitted = False
            st.session_state.exam_index = 0
            st.session_state.exam_round += 1
            st.session_state.option_orders = {}
            ids = list(range(1, 151))
            if st.session_state.shuffle_questions:
                random.shuffle(ids)
            st.session_state.exam_order = ids
            st.rerun()

# ---------- Wrong-answer review ----------
else:
    st.subheader("Ôn lại câu sai")
    wrong_practice = [qid for qid, ans in st.session_state.practice_answers.items() if question_by_id[qid]["correct"] != ans]
    wrong_exam = [qid for qid, ans in st.session_state.last_exam_answers.items() if question_by_id[qid]["correct"] != ans]
    wrong_ids = sorted(set(wrong_practice + wrong_exam))
    if not wrong_ids:
        st.info("Chưa có câu sai được ghi nhận. Hãy làm một lượt luyện tập hoặc thi thử trước nhé.")
    else:
        st.write(f"Có **{len(wrong_ids)} câu** cần ôn lại.")
        for qid in wrong_ids:
            q = question_by_id[qid]
            with st.expander(f"Câu {qid}: {q['question']}"):
                st.write("**Đáp án đúng theo bảng hiện tại:** " + q["correct"] + ". " + option_text(q, q["correct"]))
                st.write("**Giải thích:** " + q["explanation"])
                if q.get("warning"):
                    st.warning(q["warning"])

st.divider()
st.caption("Lưu ý: tiến độ được lưu trong phiên trình duyệt hiện tại. Khi đóng phiên hoặc máy chủ khởi động lại, tiến độ có thể mất. Đáp án được lấy từ file đáp án bạn cung cấp; những câu có cảnh báo cần được đối chiếu với đáp án chính thức.")
