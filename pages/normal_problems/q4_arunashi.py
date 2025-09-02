import streamlit as st
import os
from snowflake.snowpark import Session

from utils.utils import (
    save_table, 
    init_state, 
    clear_submit_button,
    display_demon_image,
    display_completion_status,
    display_closed_message,
    check_problem_closed,
    update_completion_count
)
from utils.attempt_limiter import check_is_failed, init_attempt, process_exceeded_limit
from utils.designs import header_animation, display_problem_statement_swt25

MAX_ATTEMPTS_MAIN = 3


def present_quiz(tab_name: str, max_attempts: int) -> str:
    header_animation()
    st.header(":red[真偽の鬼] 〜見極めの呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"有るものと無いものを分かつ境界線。
    隠された法則を読み解き、真実の扉を開け。"</i><br/><br/>

    以下の「ある」グループと「なし」グループを見て、隠されたルールを見抜け。<br/>
    そして最後の選択肢が「ある」か「なし」かを判定せよ。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    # あるなし問題の表示
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### ✅ **ある**グループ")
        st.write("- **WAREHOUSE**")
        st.write("- **SCHEMA**") 
        st.write("- **ROLE**")
        st.write("- **USER**")
    
    with col2:
        st.write("### ❌ **なし**グループ")
        st.write("- **DATABASE**")
        st.write("- **TABLE**")
        st.write("- **VIEW**") 
        st.write("- **FUNCTION**")
    
    st.write("---")
    st.write("#### 判定問題:")
    st.write("**STAGE** は「ある」「なし」のどちらでしょうか？")
    
    answer = st.radio(
        "STAGEの分類を選択してください:",
        options=["ある", "なし"],
        key=f"{tab_name}_arunashi_choice"
    )
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    # ルール: 文字数が4文字以下のものが「ある」、5文字以上が「なし」
    # STAGE は5文字なので「なし」が正解
    correct_answer = "なし"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** 隠された法則を見抜いた！")
        st.info("**解説**: 「ある」グループは全て4文字以下、「なし」グループは全て5文字以上でした。STAGEは5文字なので「なし」でした。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** 法則の見極めが甘い。もう一度よく観察せよ！")

    save_table(state, session)


def run(tab_name: str, session: Session):
    state = init_state(tab_name, session, MAX_ATTEMPTS_MAIN)
    
    # 問題クローズチェック
    if check_problem_closed(tab_name):
        display_closed_message(tab_name)
        return
    
    # 鬼画像表示
    display_demon_image(tab_name)
    
    # 制限チェック
    if check_is_failed(session, state):
        st.error("そなたらは敗北してしまったようだ。呼吸の力が尽きてしまった...")
        return
        
    main_attempt = init_attempt(
        max_attempts=MAX_ATTEMPTS_MAIN, tab_name=tab_name, session=session, key="main"
    )

    answer = present_quiz(tab_name, MAX_ATTEMPTS_MAIN)

    # 完了状況表示
    display_completion_status(tab_name)

    placeholder = st.empty()
    if check_is_failed(session, state):
        process_exceeded_limit(placeholder, state)
    elif placeholder.button("討伐開始", key=f"{tab_name}_submit"):
        if main_attempt.check_attempt():
            if answer:
                process_answer(answer, state, session)
                update_completion_count(tab_name, session)
            else:
                st.warning("選択肢を選んでください。")
        else:
            st.error("討伐回数制限に達しました。")
    
    clear_submit_button(placeholder, state)