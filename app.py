import streamlit as st
import pandas as pd
import random

# 페이지 설정

st.set_page_config(
    page_title="한자 준3급 퀴즈",
    page_icon="📖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# CSS
st.markdown(
    """
    <style>
    /* 흰 배경 */
    .stApp {
        background-color: #fffff0;
        color: #111111;
    }
    /* 기본 텍스트 검정 */
    body, p, span, div, label, .stMarkdown, .stRadio label {
        color: #000000 !important;
    }
    /* 카드 */
    .card {
        background: #f7f7f7;
        border: 1px solid #e0e0e0;
        border-radius: 14px;
        padding: 28px 32px;
        margin: 16px 0;
    }
    /* 한자 표시 박스 */
    .hanja-box {
        font-size: 6rem;
        text-align: center;
        padding: 24px 0;
        color: #111111;
        letter-spacing: 0.05em;
    }
    /* 제출자 헤더 */
    .submitter-header {
        font-size: 5rem;
        font-weight: 900;
        color: #333333 !important;
    }
    /* 버튼 */
    .stButton > button {
        background-color: #AA704A;
        border: none;
        border-radius: 8px;
        font-size: 1rem;
        font-weight: 600;
        padding: 10px 28px;
        width: 100%;
        transition: background-color 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #78503E;
    }
    /* 헤더 버튼: */
    .header-btn button {
        padding: 4px 14px !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        width: auto !important;
        white-space: nowrap !important;
    }
    /* 진행 바 텍스트 */
    .progress-label {
        font-size: 0.9rem;
        color: #555555;
        margin-bottom: 4px;
    }
    /* 구분선 */
    hr { border-color: #dddddd; }
    </style>
    """,
    unsafe_allow_html=True,
)

# [1] 최상단: 제출자 정보

st.markdown(
    '<p class="submitter-header"> 제출자: 2024404018 이지연 </p>',
    unsafe_allow_html=True,
)

st.markdown("---")
st.markdown(
    "<h1 style='text-align:center; color:#EB6E23;'>한자어문회 준3급 퀴즈</h1>",
    unsafe_allow_html=True,
)


# [2] 데이터 로딩 
@st.cache_data
def load_data() -> pd.DataFrame:
    """3급Ⅱ.csv를 읽어 DataFrame으로 반환. @st.cache_data로 캐싱."""
    df = pd.read_csv("3급Ⅱ.csv", encoding="utf-8-sig")
    return df


# [3] session_state 초기화
defaults = {
    "logged_in":      False,   # 로그인 여부
    "quiz_questions": None,    # 퀴즈 문제 목록
    "current_idx":    0,       # 현재 문제 번호 (0-based)
    "answers":        [],      # 사용자 답변 저장 리스트
    "submitted":      False,   # 최종 결과 화면 여부
    "selected":       None,    # 현재 문제에서 선택한 답
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val


# [4] 퀴즈 생성 헬퍼
def generate_quiz(df: pd.DataFrame, n: int = 10) -> list[dict]:
    """
    DataFrame에서 n개 한자를 랜덤 추출하여 4지선다 문제 리스트 생성.
    각 문제는 dict: {hanja, correct, choices}
    """
    sampled = df.sample(n=n, random_state=None).reset_index(drop=True)
    all_sounds = df["main_sound"].tolist()
    questions = []

    for _, row in sampled.iterrows():
        correct = row["main_sound"]
        distractors = random.sample(
            [s for s in all_sounds if s != correct], 3
        )
        choices = distractors + [correct]
        random.shuffle(choices)
        questions.append(
            {
                "hanja":   row["hanja"],
                "correct": correct,
                "choices": choices,
            }
        )
    return questions


def reset_quiz():
    """퀴즈 상태 초기화."""
    st.session_state.quiz_questions = None
    st.session_state.current_idx    = 0
    st.session_state.answers        = []
    st.session_state.submitted      = False
    st.session_state.selected       = None


# [5] 로그인 화면
def show_login():
    """로그인 폼 렌더링 및 인증 처리."""
    st.subheader("로그인")
    st.caption("아이디와 비밀번호를 입력하세요.")

    with st.form("login_form", clear_on_submit=False):
        user_id  = st.text_input("아이디", placeholder="아이디를 입력하세요")
        password = st.text_input("비밀번호", type="password", placeholder="비밀번호를 입력하세요")
        submit   = st.form_submit_button("로그인")

    if submit:
        VALID_ID = "admin"
        VALID_PW = "1234"
        if user_id == VALID_ID and password == VALID_PW:
            st.session_state.logged_in = True
            st.success(" 로그인 성공! 퀴즈 화면으로 이동합니다.")
            st.rerun()
        else:
            if not user_id or not password:
                st.error("⛔ 아이디와 비밀번호를 모두 입력해주세요.")
            else:
                st.error("❌ 아이디 또는 비밀번호가 올바르지 않습니다.")

    st.caption("힌트: 아이디 `admin` / 비밀번호 `1234`")


# [6] 퀴즈 화면 – 한 문제씩 표시
def show_quiz(df: pd.DataFrame):
    # 문제가 아직 없으면 새로 생성
    if st.session_state.quiz_questions is None:
        st.session_state.quiz_questions = generate_quiz(df, n=10)
        st.session_state.current_idx    = 0
        st.session_state.answers        = []
        st.session_state.selected       = None

    questions = st.session_state.quiz_questions
    total     = len(questions)
    idx       = st.session_state.current_idx

    # 결과 화면으로 전환
    if st.session_state.submitted:
        show_result(questions)
        return

    q = questions[idx]

    # ── 진행 상황 표시 ─────
    st.markdown(
        f"<p class='progress-label'>문제 {idx + 1} / {total}</p>",
        unsafe_allow_html=True,
    )
    st.progress((idx) / total)

    # ── 한자 표시 ───-
    st.markdown(
        f"<div class='hanja-box'>{q['hanja']}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='text-align:center; font-size:1.05rem; color:#333;'>"
        f"이 한자의 <strong>음(音)</strong>은 무엇인가요?</p>",
        unsafe_allow_html=True,
    )

    # ── 4지선다 ─────
    chosen = st.radio(
        label="답을 선택하세요",
        options=q["choices"],
        index=None,                   # 초기 선택 없음
        horizontal=True,
        key=f"radio_{idx}",           # 문제마다 고유 key
    )

    # ── 다음 / 제출 버튼 ─────
    is_last = (idx == total - 1)
    btn_label = "제출하기" if is_last else "다음 문제 →"

    col1, col2, col3 = st.columns([2, 3, 2])
    with col2:
        if st.button(btn_label, use_container_width=True):
            if chosen is None:
                st.warning("답을 선택한 뒤 진행해 주세요.")
            else:
                st.session_state.answers.append(chosen)
                if is_last:
                    st.session_state.submitted = True
                else:
                    st.session_state.current_idx += 1
                    st.session_state.selected = None
                st.rerun()


# [7] 결과 화면
def show_result(questions: list[dict]):
    """채점 결과 및 시각화 표시."""
    answers = st.session_state.answers
    score   = sum(1 for i, q in enumerate(questions) if answers[i] == q["correct"])
    total   = len(questions)
    wrong   = total - score

    st.markdown(
        "<h2 style='text-align:center;'>🏆 퀴즈 결과 🏆</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<h3 style='text-align:center;'>{score} / {total} 정답</h3>",
        unsafe_allow_html=True,
    )

    # ── 점수별 메시지 ─────
    if score >= 8:
        st.balloons()
        st.success("완벽합니다! 준 3급 합격권입니다.😎")
    elif score >= 5:
        st.success("조금만 더 노력하면 합격할 수 있어요!😁")
    else:
        st.warning("기초부터 다시 복습합시다.😅")
    # ── Progress bar ──────
    st.markdown("**정답률**")
    st.progress(score / total)

    # ── st.metric으로 핵심 수치 강조 표시 ─────
    m1, m2 = st.columns(2)
    m1.metric("✅ 정답", f"{score}문제")
    m2.metric("❌ 오답", f"{wrong}문제")

    # ── 정답 / 오답 막대 차트 ─────
    st.markdown("**정답 / 오답 현황**")
    chart_data = pd.DataFrame(
        {"개수": [score, wrong]},
        index=["✅ 정답", "❌ 오답"],
    )
    st.bar_chart(chart_data)

    # ── 문제별 상세 해설 ───────
    st.markdown("---")
    st.markdown("### 문제별 결과")
    for i, q in enumerate(questions):
        user_ans   = answers[i]
        is_correct = user_ans == q["correct"]
        icon       = "✅" if is_correct else "❌"
        ans_color  = "#27ae60" if is_correct else "#e74c3c"

        st.markdown(
            f"""
            <div class='card'>
              <b>Q{i+1}. <span style='font-size:1.8rem;'>{q['hanja']}</span></b>
              &nbsp;→ 정답: <b style='color:#27ae60;'>{q['correct']}</b>
              &nbsp;&nbsp;
              {icon} 내 답: <b style='color:{ans_color};'>{user_ans}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 다시 풀기 버튼 ──────
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 3, 2])
    with col2:
        if st.button("다시 풀기 (새 문제)", use_container_width=True):
            reset_quiz()
            st.rerun()


# [8] 메인 라우터
def main():
    df = load_data()  # 캐싱된 데이터 로드

    if not st.session_state.logged_in:
        show_login()
    else:
        # 로그아웃 버튼 표시
        _, col_logout = st.columns([6, 1])
        with col_logout:
            st.markdown('<div class="header-btn">', unsafe_allow_html=True)
            if st.button("로그아웃", key="logout"):
                st.session_state.logged_in = False
                reset_quiz()
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        show_quiz(df)


main()
