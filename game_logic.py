import random

def get_level_config(level):
    """레벨별 배판 크기와 카드 수, 폭탄 개수를 반환합니다."""
    if level == 1:
        return {"grid": 4, "total": 16, "pairs": 7, "bombs": 2}   # 4x4
    elif level == 2:
        return {"grid": 6, "total": 36, "pairs": 16, "bombs": 4}  # 6x6
    else:
        return {"grid": 8, "total": 64, "pairs": 30, "bombs": 4}  # 8x8

def generate_cards(pairs, bombs):
    """이모지 덱을 생성하고 섞어서 반환합니다."""
    emojis = ['🍎', '🍌', '🍒', '🍇', '🍉', '🍓', '🍑', '🍍', '🥭', '🥥', '🥝', '🍅', '🥑', '🍆', '🥔', '🥕', '🌽', '🌶️', '🧄', '🧅', '🍄', '🥜', '🌰', '🍞', '🥐', '🥖', '🥨', '🧀', '🍖', '🍗', '🥩', '🥓']
    cards = (emojis[:pairs] * 2) + (['💣'] * bombs)
    random.shuffle(cards)
    return cards

def evaluate_turn(card1, card2, current_combo, current_score, current_lives):
    """
    두 카드를 비교하여 폭탄, 매칭 성공, 매칭 실패 등의 상태와 수치 변화를 반환합니다.
    """
    # 폭탄이 포함된 경우
    if card1 == '💣' or card2 == '💣':
        return {"status": "bomb", "lives": max(0, current_lives - 1), "combo": 0, "score": current_score}
        
    # 같은 카드일 경우
    if card1 == card2:
        new_combo = current_combo + 1
        new_score = current_score + (100 * new_combo)
        return {"status": "match", "lives": current_lives, "combo": new_combo, "score": new_score}
    
    # 다른 카드일 경우
    else:
        return {"status": "mismatch", "lives": max(0, current_lives - 1), "combo": 0, "score": current_score}

def shuffle_unmatched(cards, matched_indices):
    """폭탄 폭발 등 페널티로 인해 짝을 못 찾은 카드들을 섞습니다."""
    unmatched_indices = [i for i in range(len(cards)) if i not in matched_indices]
    unmatched_values = [cards[i] for i in unmatched_indices]
    random.shuffle(unmatched_values)
    
    new_cards = cards.copy()
    for idx, val in zip(unmatched_indices, unmatched_values):
        new_cards[idx] = val
    return new_cards

def calculate_grade(score, lives, elapsed_time, level):
    """최종 클리어 점수와 등급(S,A,B,C)을 반환합니다."""
    if lives == 0:
        return "F"
    
    # 빨리 깰수록 보너스 (300초 기준)
    time_bonus = max(0, 300 - int(elapsed_time)) * 10
    total_score = score + time_bonus + (lives * 500) * level
    
    if total_score > 3000 * level: return "S"
    elif total_score > 1500 * level: return "A"
    elif total_score > 500 * level: return "B"
    else: return "C"
