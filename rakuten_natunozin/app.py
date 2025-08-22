import streamlit as st
from design import apply_custom_css, show_header, show_sidebar
from data import initialize_data

# ページの基本設定（ここで一度だけ呼び出す）
st.set_page_config(
    page_title="ようこそ - Rakuten Support",
    layout="centered"
)

# --- 初期化 ---
initialize_data()

# --- デザイン適用 ---
apply_custom_css()
show_header()
show_sidebar()

# --- ページコンテンツ ---
st.markdown("<h2>どちらでご利用ですか？</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>あなたの役割を選択してください。</p>", unsafe_allow_html=True)
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.page_link("pages/1_Supporter_Login.py", label="💖 支援者の方", use_container_width=True)
    
with col2:
    st.page_link("pages/2_Shelter_Login.py", label="🏠 避難所の方", use_container_width=True)

st.info("💡 このページはデモです。実際の楽天グループのサービスとは関係ありません。")