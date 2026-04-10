import time
import streamlit as st
from game_logic import get_level_config, generate_cards

def init_game(level=1):
    """지정된 레벨로 게임의 모든 상태를 초기화합니다."""
    config = get_level_config(level)
    
    st.session_state.level = level
    st.session_state.cards = generate_cards(config['pairs'], config['bombs'])
    st.session_state.matched_cards = []
    st.session_state.flipped_cards = []
    st.session_state.selected_card = None
    
    st.session_state.lives = 5
    st.session_state.combo = 0
    st.session_state.score = 0
    
    st.session_state.start_time = time.time()
    st.session_state.end_time = None
    
    st.session_state.hint_available = True
    st.session_state.hint_active = False
    
    st.session_state.game_over = False
    st.session_state.game_won = False
    st.session_state.wait_clear = False
    st.session_state.bomb_triggered = False
    st.session_state.status_msg = f"🔥 레벨 {level} 시작! 행운을 빕니다."
