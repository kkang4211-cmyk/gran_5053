import streamlit as st
import time
from state import init_game
from game_logic import get_level_config, evaluate_turn, shuffle_unmatched, calculate_grade

st.set_page_config(page_title="기억력 게임", page_icon="🎴", layout="wide")

st.markdown("""
<style>
    h1 {
        text-align: center;
        background: -webkit-linear-gradient(45deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 900;
        margin-bottom: 5px;
    }
    div.stButton > button:not([kind="primary"]) {
        height: 100px;
        font-size: 3rem !important;
        border-radius: 12px;
        background: linear-gradient(145deg, #2b2e35, #3a3f4a);
        border: 2px solid #555c6b;
        transition: all 0.2s;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    div.stButton > button:not([kind="primary"]):hover {
        transform: translateY(-5px);
        border-color: #FF6B6B;
        box-shadow: 0 8px 15px rgba(255, 107, 107, 0.3);
    }
    div.stButton > button:not([kind="primary"]):disabled {
        background: linear-gradient(145deg, #f8f9fa, #e9ecef);
        border: 2px solid #4ECDC4;
        opacity: 1.0 !important;
        color: #333 !important;
        transform: none;
    }
</style>
""", unsafe_allow_html=True)

if 'cards' not in st.session_state:
    init_game(1)

def handle_click(idx):
    """카드 클릭 처리. 렉 없이 즉시 앞면을 보여주는 흐름."""
    if st.session_state.game_over or st.session_state.hint_active:
        return

    if idx in st.session_state.matched_cards:
        return

    # ★ 핵심: 불일치 상태(mismatch_pending)일 때 다른 카드를 클릭하면
    #         기존 2장을 먼저 덮고, 새 턴을 시작한다. (sleep 없음!)
    if st.session_state.get('mismatch_pending', False):
        st.session_state.flipped_cards = []
        st.session_state.selected_card = None
        st.session_state.mismatch_pending = False
        st.session_state.status_msg = f"🔥 레벨 {st.session_state.level} 진행 중!"
        # 폭탄 트리거가 남아있었다면 여기서 섞기 처리
        if st.session_state.get('bomb_triggered', False):
            st.session_state.cards = shuffle_unmatched(
                st.session_state.cards, st.session_state.matched_cards)
            st.session_state.bomb_triggered = False
        # 지금 클릭한 카드를 첫 번째로 사용하지 않고, 새 턴으로 시작만 해줌
        # (클릭한 카드를 바로 뒤집으려면 아래 로직이 이어서 처리함)

    # 이미 뒤집힌 카드면 무시
    if idx in st.session_state.flipped_cards:
        return

    st.session_state.flipped_cards.append(idx)

    # 첫 번째 선택
    if st.session_state.selected_card is None:
        if st.session_state.cards[idx] == '💣':
            st.session_state.lives -= 1
            st.session_state.combo = 0
            st.session_state.status_msg = "💥 폭탄을 건드렸습니다! 다음 클릭 때 보드가 섞입니다."
            st.session_state.bomb_triggered = True
            st.session_state.mismatch_pending = True  # 다음 클릭 시 처리
            if st.session_state.lives <= 0:
                st.session_state.game_over = True
            return
        st.session_state.selected_card = idx

    # 두 번째 선택
    else:
        idx1 = st.session_state.selected_card
        idx2 = idx

        res = evaluate_turn(
            st.session_state.cards[idx1], st.session_state.cards[idx2],
            st.session_state.combo, st.session_state.score, st.session_state.lives
        )

        st.session_state.lives = res['lives']
        st.session_state.combo = res['combo']
        st.session_state.score = res['score']

        if res['status'] == 'bomb':
            st.session_state.status_msg = "💥 폭탄! 다음 클릭 때 보드가 섞입니다."
            st.session_state.bomb_triggered = True
            st.session_state.mismatch_pending = True
            if st.session_state.lives <= 0:
                st.session_state.game_over = True

        elif res['status'] == 'match':
            st.session_state.status_msg = f"✨ 짝을 맞췄습니다! ({st.session_state.combo} 콤보🔥)"
            st.session_state.matched_cards.extend([idx1, idx2])
            st.session_state.flipped_cards = []
            config = get_level_config(st.session_state.level)
            if len(st.session_state.matched_cards) == (config['total'] - config['bombs']):
                st.session_state.game_over = True
                st.session_state.game_won = True
                st.session_state.end_time = time.time()
                st.session_state.status_msg = "🎉 완벽합니다!"

        else:
            # ★ 불일치: sleep 없이 안내문만 띄우고, 다음 클릭 때 덮음
            st.session_state.status_msg = "아쉽네요! 다른 카드를 아무거나 클릭하면 다시 엎어집니다."
            st.session_state.mismatch_pending = True
            if st.session_state.lives <= 0:
                st.session_state.game_over = True

        st.session_state.selected_card = None


# ── UI 렌더링 ───────────────────────────────────────────
st.title(f"🎴 기억력 게임 (LV.{st.session_state.level})")
st.markdown(
    f"<p style='text-align: center; color: #888;'>"
    f"💖 생명력: {'💖' * st.session_state.lives}{'💔' * (5 - st.session_state.lives)}"
    f" &nbsp;|&nbsp; ✨ 점수: {st.session_state.score}</p>",
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("🏆 진행 및 스킬")
    ref_time = st.session_state.get('end_time') or time.time()
    elapsed = int(ref_time - st.session_state.start_time)
    st.metric("진행 시간", f"{elapsed}초")
    st.metric("현재 콤보", f"{st.session_state.combo} 🔥")

    if st.button(
        "🪄 힌트: 카드 잠깐 전체보기",
        disabled=not st.session_state.hint_available or st.session_state.game_over,
        use_container_width=True
    ):
        st.session_state.hint_available = False
        st.session_state.hint_active = True
        st.rerun()

    st.markdown("---")
    st.info("💡 폭탄(💣)을 뒤집으면 하트가 줄고 카드가 섞입니다!")

if st.session_state.game_over:
    if st.session_state.game_won:
        st.balloons()
        grade = calculate_grade(
            st.session_state.score, st.session_state.lives, elapsed, st.session_state.level)
        st.success(
            f"🎊 레벨 {st.session_state.level} 클리어! | 점수: {st.session_state.score}점 | 등급: **{grade}**")
        if st.session_state.level < 3:
            if st.button("➡️ 다음 레벨 도전!", type="primary"):
                init_game(st.session_state.level + 1)
                st.rerun()
        else:
            st.info("🏆 당신은 전설의 기억력 마스터!")
    else:
        st.error("💀 생명력을 모두 소진했습니다. 게임 오버!")

    if st.button("🔄 처음부터 다시 시작"):
        init_game(1)
        st.rerun()

# 불일치 안내문 (sleep 없이 텍스트로만 표시)
if st.session_state.get('mismatch_pending', False) and not st.session_state.game_over:
    st.warning("아쉽네요! 다른 카드를 아무거나 클릭하면 다시 엎어집니다.")
else:
    st.markdown(f"**{st.session_state.status_msg}**")

st.write("")

# 4x4 / 6x6 / 8x8 보드 출력
config = get_level_config(st.session_state.level)
cols = st.columns(config['grid'])

for i in range(config['total']):
    col = cols[i % config['grid']]
    show_front = (
        st.session_state.hint_active
        or i in st.session_state.flipped_cards
        or i in st.session_state.matched_cards
    )
    if show_front:
        col.button(st.session_state.cards[i], key=f"up_{i}",
                   disabled=True, use_container_width=True)
    else:
        col.button("❔", key=f"down_{i}",
                   on_click=handle_click, args=(i,), use_container_width=True)

# 힌트: sleep은 여기만 사용 (2초 전체 공개 후 복구)
if st.session_state.hint_active:
    time.sleep(2)
    st.session_state.hint_active = False
    st.rerun()
