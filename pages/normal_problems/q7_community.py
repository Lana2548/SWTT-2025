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
    st.header(":red[波紋の鬼] 〜コミュニティの呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"知識は分かち合うことで何倍にも増える。
    コミュニティの絆で、より大きな力を生み出せ。"</i><br/><br/>

    SnowVillageコミュニティについての知識を問う。<br/>
    コミュニティの歴史と文化を理解し、仲間との絆を深めよ。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    st.write("#### SnowVillageコミュニティに関する問題:")
    
    st.write("""
    SnowVillageコミュニティで定期的に開催されているイベントの中で、
    **最も正確な説明**はどれでしょうか？
    """)
    
    options = [
        "Snow Drinkup - 毎月開催される技術勉強会",
        "SnowVillage Meetup - 四半期ごとの大規模カンファレンス", 
        "Snow Study - 週次のオンライン勉強会",
        "全て正確ではない"
    ]
    
    answer = st.radio(
        "最も正確な説明を選択してください:",
        options=options,
        key=f"{tab_name}_community_choice"
    )
    
    # コミュニティ情報の補足
    st.write("---")
    st.write("#### 🏔️ SnowVillageコミュニティについて")
    st.write("""
    - 日本最大のSnowflakeコミュニティ
    - エンジニア、データアナリスト、ビジネスユーザーが参加
    - 技術情報の共有と学習の場を提供
    - 定期的な勉強会やイベントを開催
    """)
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    # この問題は参加者の実際の知識に依存するため、柔軟に設定
    # 実際の運用時はコミュニティの正確な情報に基づいて更新する必要がある
    correct_answer = "Snow Drinkup - 毎月開催される技術勉強会"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** コミュニティの絆を理解した！SnowVillageの一員として認められた。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** コミュニティへの理解が不足している。もっと交流を深めよ！")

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