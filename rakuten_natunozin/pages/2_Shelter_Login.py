import streamlit as st
import pandas as pd
from design import apply_custom_css, show_header, show_sidebar
from data import initialize_data
# for API
import requests

#【重要】st.set_page_config() は app.py のみで呼び出すため、このファイルからは削除しました。
# --- 初期化 ---
initialize_data()

# --- デザイン適用 ---
apply_custom_css()
show_header()
show_sidebar()

# API from backend
API_BASE_URL = "http://127.0.0.1:8000"

def get_user_info(token: str):
    """
    get info via token
    """
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/users/me", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

# --- ページコンテンツ ---
if st.session_state.get("shelter_logged_in", False):
    st.switch_page("pages/4_Add_Item.py")

st.markdown("<h2>避難所ご担当者様 ログイン</h2>", unsafe_allow_html=True)
st.markdown("---")

# please register accounts via FASTAPI
# Assume id=shelter1 pw=pw for shelter1, totally 8 accounts 

with st.form("shelter_login_form"):
    user_id = st.text_input("ログインID")
    password = st.text_input("パスワード", type="password")
    submitted = st.form_submit_button("ログイン")

    if submitted:
        try:
            # our API here (/users/token)
            response = requests.post(
                f"{API_BASE_URL}/users/token",
                data={"username": user_id, "password": password}
            )
            # catch up error
            response.raise_for_status()
            # handle success
            token_json = response.json()
            access_token = token_json.get("access_token")

            user_info = get_user_info(access_token)
            if user_info:
                st.session_state.shelter_user_logged_in = True
                st.session_state.token = access_token
                st.session_state.current_user = user_info
                st.session_state.shelter_id = user_info.get("shelter_id")

                st.success(f"ログイン成功！ほしいものリスト追加ページに遷移します。")
                st.switch_page("pages/4_Add_Item.py")            
            else:
                st.error("トークンの検証に失敗しました。再度ログインしてください。")

        except requests.exceptions.HTTPError:
        # 401
            st.error("ログインIDまたはパスワードが正しくありません。")
        except requests.exceptions.RequestException:
        # Network Error
            st.error("APIサーバーへの接続に失敗しました。バックエンドサーバーが起動しているか確認してください。")
