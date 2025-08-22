import streamlit as st

def apply_custom_css():
    """全ページ共通のCSSを適用する"""
    st.markdown("""
    <style>
    /* 全体の背景 */
    .stApp {
        background-color: #fdeff2;
    }
    /* メインコンテンツエリアのスタイル */
    .main .block-container {
        padding: 2rem;
        background-color: #ffffff;
        border-radius: 15px;
        box-shadow: 0 4px 12px 0 rgba(0,0,0,0.1);
        border: 1px solid #f0f2f6;
    }
    /* ヘッダー・タイトルのスタイル */
    h1, h2 {
        color: #c70039;
        text-align: center;
        font-family: sans-serif;
    }
    h3 {
        color: #c70039;
        border-bottom: 2px solid #ff477e;
        padding-bottom: 5px;
    }
    /* 入力フォームのラベル */
    .stTextInput > label, .stSelectbox > label, .stNumberInput > label, .stTextArea > label {
        font-size: 1.1rem;
        font-weight: bold;
        color: #c70039;
        padding-top: 10px;
    }
    /* st.page_link をカード風ボタンにするためのスタイル */
    [data-testid="stPageLink"] a {
        display: flex;
        align-items: center;
        justify-content: center;
        background-color: #fff0f5;
        color: #c70039;
        font-size: 1.25rem;
        font-weight: bold;
        border-radius: 15px;
        border: 2px solid #ff477e;
        padding: 1.5rem;
        width: 100%;
        height: 150px;
        margin-top: 10px;
        box-shadow: none;
        transition: all 0.3s ease;
        text-decoration: none;
    }
    /* st.page_link ホバー時のエフェクト */
    [data-testid="stPageLink"] a:hover {
        border-color: #c70039;
        background-color: #fdeff2;
        transform: translateY(-5px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.1);
        color: #c70039;
    }
    /* フォーム内のログインボタンのデザイン */
    .stForm div.stButton > button:first-child {
        background-color: #ff477e;
        color: white;
        font-size: 1.2rem;
        height: auto;
        padding: 12px 24px;
        margin-top: 25px;
        border: none;
        border-radius: 10px;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
    }
    .stForm div.stButton > button:first-child:hover {
        background-color: #d63465;
        border: none;
        transform: none;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
    }
    /* サイドバーのスタイル */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
    }
    [data-testid="stSidebar"] .stMarkdown h2 {
        color: #c70039;
    }
    </style>
    """, unsafe_allow_html=True)

def show_header():
    st.markdown("<h1 style='font-family: sans-serif;'>Rakuten Support</h1>", unsafe_allow_html=True)

def show_sidebar():
    with st.sidebar:
        st.markdown("<h2>メニュー</h2>", unsafe_allow_html=True)
        if st.session_state.get("supporter_logged_in"):
            st.page_link("pages/3_Shelter_Map.py", label="避難所マップ", icon="🗺️")
            if st.button("ログアウト"):
                st.session_state.supporter_logged_in = False
                st.switch_page("app.py")
        elif st.session_state.get("shelter_logged_in"):
            shelter_name = st.session_state.get("shelter_name", "")
            st.info(f"**{shelter_name}**様\n\nログイン中")
            st.page_link("pages/4_Add_Item.py", label="欲しいものを登録", icon="✍️")
            st.page_link("pages/5_Update_Item.py", label="登録内容を更新", icon="🔄")
            if st.button("ログアウト"):
                st.session_state.shelter_logged_in = False
                if "shelter_id" in st.session_state: del st.session_state["shelter_id"]
                if "shelter_name" in st.session_state: del st.session_state["shelter_name"]
                st.switch_page("app.py")
        else:
             st.page_link("app.py", label="HOME", icon="🏠")
        st.markdown("---")
        st.info("このアプリはデモです。")