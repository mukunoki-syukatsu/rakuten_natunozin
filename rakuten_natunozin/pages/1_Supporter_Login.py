import streamlit as st
from design import apply_custom_css, show_header, show_sidebar
from data import initialize_data

#【重要】st.set_page_config() は app.py のみで呼び出すため、このファイルからは削除しました。

# --- 初期化 ---
initialize_data()

# --- デザイン適用 ---
apply_custom_css()
show_header()
show_sidebar()

# --- ページコンテンツ ---
if st.session_state.get("supporter_logged_in", False):
    st.switch_page("pages/3_Shelter_Map.py")

st.markdown("<h2>支援者様 ログイン</h2>", unsafe_allow_html=True)
st.markdown("---")

with st.form("supporter_login_form"):
    DEMO_ID = "demo"
    DEMO_PASSWORD = "rakuten"
    user_id = st.text_input("会員ID", help=f"デモID: {DEMO_ID}")
    password = st.text_input("パスワード", type="password", help=f"デモパスワード: {DEMO_PASSWORD}")
    submitted = st.form_submit_button("ログイン")
    if submitted:
        if user_id == DEMO_ID and password == DEMO_PASSWORD:
            st.session_state.supporter_logged_in = True
            st.success("ログイン成功！マップページに遷移します。")
            st.switch_page("pages/3_Shelter_Map.py")
        else:
            st.error("会員IDまたはパスワードが正しくありません。")