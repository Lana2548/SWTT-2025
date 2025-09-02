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
    st.header(":red[混迷の鬼] 〜法則の呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"知恵と情報が交わる市場で、真の価値を見極める目が求められる。
    混沌とした情報の海から、光る宝石を見つけ出せ。"</i><br/><br/>

    Snowflake Marketplaceには数多くのデータセットが存在する。<br/>
    以下のうち、Snowflake Marketplaceで実際に提供されているデータセットはどれか？
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    st.write("#### データセットの選択肢:")
    
    options = [
        "Cybersyn Economic Essentials",
        "Weather Source LLC: frostbyte", 
        "Starschema COVID-19 Epidemiological Data",
        "全て実在する"
    ]
    
    answer = st.radio(
        "実在するデータセットを選択してください:",
        options=options,
        key=f"{tab_name}_marketplace_choice"
    )
    
    # データセットの説明を表示
    descriptions = {
        "Cybersyn Economic Essentials": "経済指標やマクロ経済データを提供",
        "Weather Source LLC: frostbyte": "天気データとビジネス分析情報を組み合わせ",
        "Starschema COVID-19 Epidemiological Data": "COVID-19の疫学データセット",
        "全て実在する": "上記の全てのデータセットが実際に存在する"
    }
    
    if answer:
        st.info(f"**説明**: {descriptions[answer]}")
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    correct_answer = "全て実在する"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** Marketplaceの知識が豊富だ！データの宝庫を把握している。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** Marketplaceの探索が不足している。もっとデータの海を調べよ！")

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