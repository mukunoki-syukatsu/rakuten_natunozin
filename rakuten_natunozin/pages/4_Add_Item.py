import streamlit as st
import pandas as pd
from collections import defaultdict
import requests

from design import apply_custom_css, show_header, show_sidebar

#【重要】st.set_page_config() は app.py のみで呼び出すため、このファイルからは削除しました。

# API from backend
API_BASE_URL = "http://127.0.0.1:8000"


# --- 初期化・認証チェック ---
if not st.session_state.get("shelter_user_logged_in"):
    st.error("このページにアクセスするには避難所としてログインが必要です。")
    st.page_link("pages/2_Shelter_Login.py", label="避難所ログインページへ", icon="🏠")
    st.stop()

# --- For double-check
if 'confirm_add_duplicate' not in st.session_state:
    st.session_state.confirm_add_duplicate = False
    st.session_state.item_to_add = None 

# --- Logic ---
@st.cache_data #like shelter map, use $ here
def get_all_items():
    try:
        response = requests.get(f"{API_BASE_URL}/item/")
        response.raise_for_status()
        items_data = response.json()
        
        categories = defaultdict(list)
        item_map = {} # name -> ID
        for item in items_data:
            categories[item['category']].append(item['name'])
            item_map[item['name']] = item['id']
        return categories, item_map
    except requests.exceptions.RequestException:
        st.error("Failed when fetch item list")
        return {}, {}    

@st.cache_data 
def get_current_wishlist(shelter_id, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/wishlist/shelter/{shelter_id}", headers=headers)
        if response.status_code == 404:
            return []
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        st.error("Failed when fetch wish list")
        return []

def call_create_api(token, payload, selected_item_name):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.post(f"{API_BASE_URL}/wishlist/", json=payload, headers=headers)
        response.raise_for_status()
        st.success(f"「{selected_item_name}」を欲しいものリストに追加しました！")
        st.cache_data.clear()
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"リストへの追加に失敗しました: {e.response.text if e.response else e}")
        return False

# --- デザイン適用 ---
apply_custom_css()
show_header()
show_sidebar()

# --- ページコンテンツ ---
st.markdown(f"<h2>欲しいものリスト登録</h2>", unsafe_allow_html=True)
st.markdown("---")
st.write("必要な支援物資の情報を入力してください。")

# item list from API
PRODUCT_CATEGORIES, ITEM_NAME_TO_ID_MAP = get_all_items()
if not PRODUCT_CATEGORIES:
    st.stop()

selected_category = st.selectbox(
    "1. 支援物資のカテゴリを選ぶ",
    options=list(PRODUCT_CATEGORIES.keys())
)

selected_item_name = ""
if selected_category:
    available_items = PRODUCT_CATEGORIES[selected_category]
    selected_item_name = st.selectbox(
        "2. 商品を選ぶ",
        options=available_items
    )

with st.form("add_item_details_form", clear_on_submit=True):
    st.markdown("---")
    st.markdown(f"**選択中の商品:** `{selected_item_name}`")
    
    needed_count = st.number_input("3. アイテムの必要数", min_value=1, step=1, value=10)
    priority_level = st.select_slider("4. 優先度（3が高い）", options=[1, 2, 3], value=2)
    user_note = st.text_area(
        "5. コメント（任意）",
        placeholder="サイズや種類、用途など補足情報があればご記入ください。\n例：単三電池、Lサイズのオムツ"
    )

    submitted = st.form_submit_button("リストに追加する")

    if submitted and selected_item_name:
        token = st.session_state.get("token")
        shelter_id = st.session_state.get("shelter_id")
        item_id = ITEM_NAME_TO_ID_MAP.get(selected_item_name)

        if token and shelter_id and item_id:
            # send to DB via API
            payload = {
                "item_id": item_id,
                "needed_quantity": needed_count,
                "priority": priority_level,
                "user_note": user_note
            }

            # A front-end check of if this item already in wishlist
            current_wishlist = get_current_wishlist(shelter_id, token)
            is_duplicate = any(item['item_id'] == item_id for item in current_wishlist)

            if is_duplicate:
                st.session_state.confirm_add_duplicate = True
                st.session_state.item_to_add = (payload, selected_item_name)
                st.rerun() 
            else:
                if call_create_api(token, payload, selected_item_name):
                    st.rerun()

if st.session_state.get('confirm_add_duplicate'):
    payload_to_add, item_name_to_add = st.session_state.get("item_to_add")
    
    st.warning(f"**「{item_name_to_add}」は既にリストに存在します。** 本当に再度追加しますか？\n\n(理由が異なる場合などは、再度追加してください。例：「大人用」と「子供用」など)")
    
    col1, col2, _ = st.columns([1, 1, 4])
    with col1:
        if st.button("はい", type="primary"):
            token = st.session_state.get("token")
            if call_create_api(token, payload_to_add, item_name_to_add):
                st.session_state.confirm_add_duplicate = False
                st.session_state.item_to_add = None
                st.rerun()

    with col2:
        if st.button("いいえ"):
            st.session_state.confirm_add_duplicate = False
            st.session_state.item_to_add = None
            st.rerun()

# --- show current list ---
st.markdown("---")
st.subheader("現在登録されている欲しいものリスト")

shelter_id = st.session_state.get("shelter_id")
token = st.session_state.get("token")
# read from $
my_wish_list_data = get_current_wishlist(shelter_id, token)
all_items_categories, all_items_map = get_all_items()

if not my_wish_list_data:
    st.info("まだ何も登録されていません。")
else:
    # wishlist data frame
    wishlist_df = pd.DataFrame(my_wish_list_data)

    # item list data frame
    items_list = []
    for category, names in all_items_categories.items():
        for name in names:
            items_list.append({
                "item_id": all_items_map.get(name),
                "item_name": name,
                "category": category
            })
    items_df = pd.DataFrame(items_list)

    # merge by item-id
    merged_df = pd.merge(
        wishlist_df, 
        items_df, 
        on='item_id', 
        how='left'
    )

    merged_df['remaining_needed'] = merged_df['needed_quantity'] - merged_df['received_quantity']

    st.dataframe(
        merged_df[['category', 'item_name', 'remaining_needed', 'priority', 'user_note']],
        use_container_width=True,
        hide_index=True,
        column_config={
            "category": "カテゴリ",
            "item_name": "商品名",
            "remaining_needed": "残り必要数",
            "priority": "優先度",
            "user_note": "コメント"
        }
    )