import hashlib
from datetime import datetime

import pandas as pd
import streamlit as st
import snowflake.snowpark.functions as F
from snowflake.snowpark import Session
from snowflake.snowpark.exceptions import SnowparkSQLException

from utils.attempt_limiter import check_is_failed, update_failed_status


TAB_TITLES = {
    "q1_history": "⌛️過去忘却の鬼 ~ 歴史の呼吸 ~",
    "q2_icon": "🧩不規則の鬼 ~ 判別の呼吸 ~",
    "q3_marketplace": "🧭混迷の鬼 ~ 法則の呼吸 ~",
    "q4_arunashi": "🔍️真偽の鬼 ~ 見極めの呼吸 ~",
    "q5_aisql": "🤖機械の鬼 ~ AI SQLの呼吸 ~",
    "q6_streamlit": "⚡️疾風の鬼 ~ Streamlitの呼吸 ~",
    "q7_community": "🌊波紋の鬼 ~ コミュニティの呼吸 ~",
    "q8_spcs": "🔥炎の鬼 ~ SPCSの呼吸 ~",
}


# Key: 表示されるチーム名（いろは形式）
# Value: secretsに記載されているチームID
TEAMS = {
    "": "",
    "い": "い_team",
    "ろ": "ろ_team", 
    "は": "は_team",
    "に": "に_team",
    "ほ": "ほ_team",
    "へ": "へ_team",
    "と": "と_team",
    "ち": "ち_team",
    "り": "り_team",
    "ぬ": "ぬ_team",
    "る": "る_team",
    "を": "を_team",
    "わ": "わ_team",
    "か": "か_team",
    "よ": "よ_team",
    "た": "た_team",
    "れ": "れ_team",
    "そ": "そ_team",
    "つ": "つ_team",
    "ね": "ね_team",
    "な": "な_team",
    "ら": "ら_team",
    "む": "む_team",
    "う": "う_team",
}


def create_session(team_id: str, is_info: bool = True) -> Session:
    try:
        session = st.connection(team_id, type="snowflake", max_entries=1).session()
        session.sql("SELECT 1").collect()
        print("セッションの作成に成功しました。")
        if is_info:
            st.success("鬼との戦いの準備は整った！いざ、決戦の地へ！")
        return session

    except SnowparkSQLException as e:
        print(e)
        print("セッションの有効期限切れエラーが発生しました。")
        print("セッションの再作成を試みます。")
        session = st.connection(team_id, type="snowflake", max_entries=1).session()
        session.sql("SELECT 1").collect()
        print("セッションの再作成に成功しました。")
        if is_info:
            st.success("鬼との戦いの準備は整った！いざ、決戦の地へ！")
        return session

    except Exception as e:
        if is_info:
            st.error("複雑空城の結界が強固すぎる...！なにか問題が発生したようだ。")
            print(e)
            st.stop()


def get_session():
    if "snow_session" not in st.session_state:
        st.warning("そなたらは、まだ討伐隊として誓いが結ばれていないようだの・・・。")
        if st.button("討伐隊の結成に戻る"):
            st.switch_page("app.py")
        st.stop()
    else:
        session = st.session_state.snow_session
        return session


def display_page_titles_sidebar():
    with st.sidebar:
        st.page_link("app.py", label="討伐隊の結成", icon="🤝")
        st.page_link("pages/01_normal_problems.py", label="柱の試練", icon="⚔️")
        st.page_link(
            "pages/03_aggregate_results.py", label="鬼討伐進捗の帳", icon="📜"
        )


def display_team_id_sidebar():
    with st.sidebar:
        try:
            st.divider()
            if "team_id" in st.session_state:
                st.write(f"討伐隊名: {st.session_state.team_id}")
            else:
                st.write(f"討伐隊名: 未結成")
        except AttributeError as e:
            print(e)


def display_team_id():
    st.write(f"そなたらの討伐隊は 「**{st.session_state.team_id}**」 だ。")


def get_team_id():
    if "team_id" not in st.session_state:
        st.warning("そなたらは、まだ討伐隊として誓いが結ばれていないようだの・・・。")
        if st.button("討伐隊の結成に戻る"):
            st.switch_page("app.py")
        st.stop()
    else:
        return st.session_state.team_id


def init_state(tab_name: str, session: Session, max_attempts: int = 3):
    state_name = f"{tab_name}_state"
    if state_name not in st.session_state:
        st.session_state.state = {}

    state = st.session_state.state

    state["team_id"] = session.get_current_user()[1:-1]
    state["problem_id"] = tab_name

    state["is_clear"] = check_is_clear(session, state)
    state["max_attempts"] = max_attempts

    return state


def save_table(state: dict, session: Session):
    df = pd.DataFrame(
        [
            {
                "team_id": state["team_id"],
                "problem_id": state["problem_id"],
                "timestamp": datetime.now(),
                "is_clear": state["is_clear"],
                "key": "main",
                "max_attempts": state["max_attempts"],
            }
        ],
        columns=[
            "team_id",
            "problem_id",
            "timestamp",
            "is_clear",
            "key",
            "max_attempts",
        ],
    )

    with st.spinner("鬼と激闘中..."):
        # session.write_pandas(df, "SUBMIT2", auto_create_table=False, overwrite=False)
        snow_df = session.create_dataframe(df)
        snow_df.write.mode("append").save_as_table("submit2")

        if state["is_clear"]:
            # はじめてのクリアの場合、if文内のロジックを実行する。
            if not st.session_state[
                f"{state['problem_id']}_{state['team_id']}_is_clear"
            ]:
                update_clear_status(session, state)
                st.session_state[f"{state['problem_id']}_{state['team_id']}_title"] = (
                    "✅️ "
                    + st.session_state[
                        f"{state['problem_id']}_{state['team_id']}_title"
                    ]
                )
                st.session_state[
                    f"{state['problem_id']}_{state['team_id']}_is_clear"
                ] = True

                st.rerun()

        else:
            update_failed_status(session, state)
            # 制限に到達している かつ クリアしていない 場合、if文内のロジックを実行する。
            if (
                check_is_failed(session, state)
                and not st.session_state[
                    f"{state['problem_id']}_{state['team_id']}_is_clear"
                ]
            ):
                st.session_state[f"{state['problem_id']}_{state['team_id']}_title"] = (
                    "❌️ "
                    + st.session_state[
                        f"{state['problem_id']}_{state['team_id']}_title"
                    ]
                )
                st.session_state[
                    f"{state['problem_id']}_{state['team_id']}_is_failed"
                ] = True

                st.rerun()


def update_clear_status(session: Session, state: dict) -> None:
    submit_table = session.table("submit2")

    try:
        result = submit_table.filter(
            (F.col("team_id") == state["team_id"])
            & (F.col("problem_id") == state["problem_id"])
            & (F.col("is_clear") == True)
        ).count()

        st.session_state[f"{state['problem_id']}_{state['team_id']}_is_clear"] = (
            result > 0
        )

    except IndexError as e:
        print(e)
        st.session_state[f"{state['problem_id']}_{state['team_id']}_is_clear"] = False


def check_is_clear(session: Session, state: dict):
    # 呼び出し側が session 引数を入力しているため、一旦この関数では使っていないが定義する。
    return st.session_state[f"{state['problem_id']}_{state['team_id']}_is_clear"]


def reset_problem_status() -> None:
    team_id = TEAMS[get_team_id()]

    for problem_id in st.session_state["problem_ids"]:
        # if f"{problem_id}_{team_id}_title" in st.session_state:
        del st.session_state[f"{problem_id}_{team_id}_title"]

    st.session_state[f"{team_id}_display_preparation_message"] = True


def clear_submit_button(placeholder, state):
    if st.session_state[f"{state['problem_id']}_{state['team_id']}_is_clear"]:
        placeholder.empty()
        placeholder.success("そなたらはすでにこの鬼を討伐している！")
    elif st.session_state[f"{state['problem_id']}_{state['team_id']}_is_failed"]:
        placeholder.empty()
        placeholder.error("そなたらは敗北してしまったようだ。呼吸の力が尽きてしまった...")


def string_to_hash_int(base_string: str) -> int:
    # 文字列をUTF-8でエンコードし、SHA256ハッシュを計算
    hash_object = hashlib.sha256(base_string.encode("utf-8"))
    hash_hex = hash_object.hexdigest()

    # 16進数の文字列を整数に変換
    hash_int = int(hash_hex, 16)

    # 整数値をシードとして返す
    return hash_int


# ===== 新機能: 問題進捗管理システム =====

def get_completion_count(problem_id: str, session: Session) -> int:
    """指定問題の完了チーム数を取得"""
    try:
        result = session.table("submit2").filter(
            (F.col("problem_id") == problem_id)
            & (F.col("is_clear") == True)
        ).group_by("team_id").count().collect()
        
        return len(result)
    except Exception as e:
        print(f"完了チーム数取得エラー: {e}")
        return 0


def check_problem_closed(problem_id: str) -> bool:
    """問題のクローズ状況を判定（12チーム完了でクローズ）"""
    completion_count = st.session_state.get(f"completion_count_{problem_id}", 0)
    return completion_count >= 12


def update_completion_count(problem_id: str, session: Session):
    """完了チーム数を更新し、必要に応じてクローズ処理"""
    count = get_completion_count(problem_id, session)
    st.session_state[f"completion_count_{problem_id}"] = count
    
    if count >= 12 and problem_id not in st.session_state.get("closed_problems", []):
        if "closed_problems" not in st.session_state:
            st.session_state["closed_problems"] = []
        st.session_state["closed_problems"].append(problem_id)
        st.info(f"🔒 {TAB_TITLES[problem_id]} が12チーム完了によりクローズされました！")


def display_demon_image(problem_id: str):
    """鬼画像表示"""
    demon_image_path = f"pages/common/images/demons/{problem_id}.png"
    
    try:
        # 鬼画像表示枠
        with st.container():
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.image(
                    demon_image_path, 
                    caption=f"討伐対象: {TAB_TITLES.get(problem_id, '未知の鬼')}",
                    use_container_width=True
                )
    except Exception as e:
        # 画像がない場合はプレースホルダーを表示
        st.info(f"👹 {TAB_TITLES.get(problem_id, '未知の鬼')} が現れた！")


def display_completion_status(problem_id: str):
    """完了状況表示"""
    completion_count = st.session_state.get(f"completion_count_{problem_id}", 0)
    total_teams = len([k for k in TEAMS.keys() if k != ""])
    
    progress_ratio = completion_count / total_teams if total_teams > 0 else 0
    
    st.write(f"**討伐状況**: {completion_count}/{total_teams} チームが完了")
    st.progress(progress_ratio)
    
    if completion_count >= 12:
        st.warning("⚠️ この問題は半数のチームが完了したため、間もなくクローズされます。")


def display_closed_message(problem_id: str):
    """クローズメッセージ表示"""
    st.error(f"🔒 **{TAB_TITLES.get(problem_id, '未知の鬼')}** は既に12チームが討伐完了したため、封印されました。")
    st.info("他の鬼の討伐に挑戦してください。")


def get_problem_display_title(problem_id: str, session: Session) -> str:
    """問題選択用の表示タイトルを取得（完了チーム数付き）"""
    base_title = TAB_TITLES.get(problem_id, problem_id)
    completion_count = get_completion_count(problem_id, session)
    total_teams = len([k for k in TEAMS.keys() if k != ""])
    
    display_title = f"{base_title} ({completion_count}/{total_teams}チーム完了)"
    
    if completion_count >= 12:
        display_title += " [封印済み]"
    
    return display_title
