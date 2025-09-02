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
    st.header(":red[不規則の鬼] 〜判別の呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"似て非なるもの、真と偽を見分ける目が試される。
    細部に宿る真実を見極め、混沌から秩序を見出せ。"</i><br/><br/>

    Snowflakeの様々なサービスアイコンの中に、一つだけ偽物が紛れ込んでいる。<br/>
    データの呼吸で真のアイコンを見極め、偽物を討伐せよ。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    # アイコン画像のパス（実際の画像が用意されるまでプレースホルダー）
    st.write("#### 疑わしいアイコンたち:")
    
    cols = st.columns(4)
    options = ["Snowflake", "Snowpark", "Streamlit", "偽のSnowflake"]
    
    for i, (col, option) in enumerate(zip(cols, options)):
        with col:
            icon_path = f"pages/normal_problems/resources/q2_icon/icon_{i+1}.png"
            if os.path.exists(icon_path):
                st.image(icon_path, caption=f"選択肢 {i+1}", use_container_width=True)
            else:
                st.info(f"アイコン {i+1}\n[{option}]")
    
    st.write("---")
    st.write("#### 偽物はどれか？:")
    
    answer = st.radio(
        "偽のアイコンを選択してください:",
        options=["選択肢 1", "選択肢 2", "選択肢 3", "選択肢 4"],
        key=f"{tab_name}_icon_choice"
    )
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    correct_answer = "選択肢 4"  # 偽のSnowflake
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** 偽物を見破った！データの眼力が光っている。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** 鬼の幻惑に騙された。真実を見極める力が不足している。")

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