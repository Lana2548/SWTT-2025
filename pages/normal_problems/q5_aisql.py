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
    st.header(":red[機械の鬼] 〜AI SQLの呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"人工知能の力を借りて、データの言語を操る。
    機械と人の知恵を合わせ、複雑なクエリを生み出せ。"</i><br/><br/>

    Snowflakeの強力なCortex AI機能について出題する。<br/>
    AI SQLの機能を正しく理解し、データの新たな可能性を拓け。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    st.write("#### Snowflake Cortex AIに関する問題:")
    
    st.write("""
    以下のうち、Snowflake Cortex AIで**実際に利用可能な機能**はどれでしょうか？
    """)
    
    options = [
        "SNOWFLAKE.CORTEX.COMPLETE() - テキスト生成",
        "SNOWFLAKE.CORTEX.EXTRACT_ANSWER() - テキストから回答抽出", 
        "SNOWFLAKE.CORTEX.SUMMARIZE() - テキスト要約",
        "SNOWFLAKE.CORTEX.TRANSLATE() - 言語翻訳",
        "上記全て利用可能"
    ]
    
    answer = st.radio(
        "正しい選択肢を選んでください:",
        options=options,
        key=f"{tab_name}_aisql_choice"
    )
    
    # 選択肢の説明
    if answer:
        descriptions = {
            "SNOWFLAKE.CORTEX.COMPLETE() - テキスト生成": "LLMを使ったテキスト生成機能",
            "SNOWFLAKE.CORTEX.EXTRACT_ANSWER() - テキストから回答抽出": "質問に対する回答をテキストから抽出", 
            "SNOWFLAKE.CORTEX.SUMMARIZE() - テキスト要約": "長いテキストの要約機能",
            "SNOWFLAKE.CORTEX.TRANSLATE() - 言語翻訳": "多言語間でのテキスト翻訳",
            "上記全て利用可能": "全ての機能がSnowflake Cortex AIで提供されている"
        }
        st.info(f"**説明**: {descriptions[answer]}")
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    correct_answer = "上記全て利用可能"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** AI SQLの奥義を体得した！Cortexの全機能を理解している。")
        st.info("**解説**: Snowflake Cortex AIは、COMPLETE, EXTRACT_ANSWER, SUMMARIZE, TRANSLATEなど多くのAI機能をSQL内で直接利用できます。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** AI SQLの修行が不足している。Cortexの真の力を学び直せ！")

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