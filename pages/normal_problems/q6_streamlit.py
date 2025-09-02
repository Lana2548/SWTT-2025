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
    st.header(":red[疾風の鬼] 〜Streamlitの呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"データを美しく、素早く可視化する風の如き技。
    アプリケーションの力で、複雑なデータを誰もが理解できる形に変える。"</i><br/><br/>

    Streamlit in Snowflakeの機能について出題する。<br/>
    Streamlitアプリケーションの作成と展開の秘技を習得せよ。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    st.write("#### Streamlit in Snowflakeに関する問題:")
    
    st.code("""
# 以下のコードは正しく動作するでしょうか？

import streamlit as st
import snowflake.snowpark.session as Session

# Snowflakeセッションを取得
session = st.connection("snowflake").session()

# データの取得
df = session.sql("SELECT * FROM MY_TABLE").to_pandas()

# データフレームの表示
st.dataframe(df)
    """, language="python")
    
    options = [
        "正しく動作する",
        "st.connection()の使い方が間違っている", 
        "session.sql()の構文が間違っている",
        "Streamlit in Snowflakeでは外部接続は不可"
    ]
    
    answer = st.radio(
        "上記のコードについて正しい評価を選択してください:",
        options=options,
        key=f"{tab_name}_streamlit_choice"
    )
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    correct_answer = "正しく動作する"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** Streamlitの奥義を体得した！データアプリの構築力が向上している。")
        st.info("**解説**: このコードは正しく動作します。st.connection()でSnowflakeセッションを取得し、SQLでデータを取得してStreamlitで表示する基本的なパターンです。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** Streamlitの修行が不足している。アプリ開発の基礎を学び直せ！")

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