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
    st.header(":red[炎の鬼] 〜SPCSの呼吸〜", divider="red")

    display_problem_statement_swt25(
    """
    <i>"コンテナの炎で、どんなワークロードも動かす。
    クラウドネイティブの力で、無限の可能性を解き放て。"</i><br/><br/>

    Snowpark Container Services (SPCS) の革新的な機能について出題する。<br/>
    コンテナ化されたワークロードの奥義を習得せよ。
    """
    )
    
    st.write(f"**討伐回数制限**: {max_attempts}回まで")

    st.write("#### Snowpark Container Services に関する問題:")
    
    st.write("""
    Snowpark Container Services (SPCS) で実行可能なワークロードは？
    以下のうち**正しいもの**を選択してください。
    """)
    
    options = [
        "GPU集約的な機械学習モデルのトレーニング",
        "カスタムWebアプリケーションのホスティング", 
        "長時間実行されるデータ処理パイプライン",
        "リアルタイムAPIサービスの提供",
        "上記全て実行可能"
    ]
    
    answer = st.radio(
        "SPCSで実行可能なワークロードを選択してください:",
        options=options,
        key=f"{tab_name}_spcs_choice"
    )
    
    # SPCS の特徴説明
    if answer:
        st.write("---")
        st.write("#### 🔥 SPCS の特徴")
        descriptions = {
            "GPU集約的な機械学習モデルのトレーニング": "GPUインスタンスでのML/AIワークロード実行",
            "カスタムWebアプリケーションのホスティング": "独自のWebアプリケーションをSnowflake内で実行", 
            "長時間実行されるデータ処理パイプライン": "バッチ処理やETLパイプラインの実行",
            "リアルタイムAPIサービスの提供": "REST APIやマイクロサービスの提供",
            "上記全て実行可能": "SPCSは多様なコンテナワークロードに対応"
        }
        st.info(f"**説明**: {descriptions[answer]}")
            
    return answer


def process_answer(answer: str, state: dict, session: Session) -> None:
    correct_answer = "上記全て実行可能"
    
    if answer == correct_answer:
        state["is_clear"] = True
        st.success("**討伐成功！** SPCSの炎の呼吸を完全習得した！コンテナの無限の可能性を理解している。")
        st.info("**解説**: Snowpark Container Servicesは、GPU ML訓練、Webアプリ、データパイプライン、APIサービスなど、様々なコンテナワークロードを実行できる強力なプラットフォームです。")
        st.balloons()
    else:
        state["is_clear"] = False
        st.error("**討伐失敗！** SPCSの真の力を理解していない。コンテナの奥義を学び直せ！")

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