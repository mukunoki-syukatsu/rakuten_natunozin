import streamlit as st
import pandas as pd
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

# --- デザイン適用 ---
apply_custom_css()
show_header()
show_sidebar()

# --- get data from db ---
def get_my_wishlist(token: str, shelter_id: int):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        # shelter API
        response = requests.get(f"{API_BASE_URL}/wishlist/shelter/{shelter_id}", headers=headers)
        if response.status_code == 404:
            return []
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        st.error("ほしいものリストの取得に失敗しました。")
        return []

def update_wishlist_item_api(token: str, wishlist_item_id: int, payload: dict):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        # shelter API
        # current_id is required by the securtiy check of this PUT API
        payload['current_shelter_id'] = st.session_state.get("shelter_id")

        response = requests.put(f"{API_BASE_URL}/wishlist/{wishlist_item_id}", json=payload, headers=headers)
        response.raise_for_status()
        return True, ""
    except requests.exceptions.RequestException as e:
        error_detail = e.response.json().get("detail", "不明なエラー") if e.response else str(e)
        return False, error_detail

def delete_wishlist_item_api(token: str, wishlist_item_id: int):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.delete(f"{API_BASE_URL}/wishlist/{wishlist_item_id}", headers=headers)
        response.raise_for_status()
        return True, ""
    except requests.exceptions.RequestException as e:
        error_detail = e.response.json().get("detail", "不明なエラー") if e.response else str(e)
        return False, error_detail

@st.cache_data    
def get_all_items():
    try:
        # item API
        items_res = requests.get(f"{API_BASE_URL}/item/")
        items_res.raise_for_status()
        return pd.DataFrame(items_res.json())
    except requests.exceptions.RequestException:
        return pd.DataFrame()

# --- ページコンテンツ ---
st.markdown("<h2>登録内容の更新</h2>", unsafe_allow_html=True)
st.markdown("---")

token = st.session_state.get("token")
shelter_id = st.session_state.get("shelter_id")

if not token or not shelter_id:
    st.error("ログイン情報が見つかりません。再度ログインしてください。")
    st.stop()

my_wish_list = get_my_wishlist(token, shelter_id)
my_wish_list_df = pd.DataFrame(my_wish_list)

if my_wish_list_df.empty:
    st.warning("更新するアイテムが登録されていません。先に「欲しいものを登録」ページから登録してください。")
    st.stop()

items_df = get_all_items()
if not items_df.empty:
    # merge wishlist(contains id) and item-name
    my_wish_list_df = pd.merge(my_wish_list_df, items_df[['id', 'name']], left_on='item_id', right_on='id', how='left')
    # wishlist_id as index
    my_wish_list_df = my_wish_list_df.set_index('id_x')

# selection
item_options = {
    index: f"EID{index} - {row['name']} (残り: {row['needed_quantity']- row['received_quantity']})" 
    # index: f"{row['name']} (残り: {row['needed_quantity']- row['received_quantity']})" 
    for index, row in my_wish_list_df.iterrows()}

selected_index = st.selectbox(
    "更新するアイテムを選択してください",
    options=list(item_options.keys()),
    format_func=lambda x: item_options.get(x, "選択してください")
)

if selected_index is not None:
    selected_item = my_wish_list_df.loc[selected_index]
    st.markdown("---")
    
    with st.form(key=f"form_{selected_index}"):
        st.subheader(f"「{selected_item['name']}」の情報を更新")

        # current state
        needed_current = selected_item['needed_quantity'] - selected_item['received_quantity']
        st.write(f"現在の残り必要数: **{needed_current}** (合計必要数: {selected_item['needed_quantity']}, 受領済: {selected_item['received_quantity']})")

        arrived_count = st.number_input(
            "届いた数量を入力してください",
            min_value=0, max_value=int(needed_current),
            step=1, value=0,
            key=f"arrived_count_{selected_index}"
        )
        
        new_priority = st.select_slider(
            "優先度を更新（1が高い）",
            options=[1, 2, 3], value=int(selected_item['priority']),
            key=f"priority_{selected_index}"
        )
        
        new_note = st.text_area(
            "コメントを更新", 
            value=str(selected_item.get('user_note', '')),
            key=f"note_{selected_index}"
        )

        submitted = st.form_submit_button("更新する")

        if submitted:
            # payload for API
            payload = {
                "needed_quantity": int(selected_item['needed_quantity']),
                "received_quantity": int(selected_item['received_quantity'] + arrived_count),
                "priority": new_priority,
                "user_note": new_note
            }
            success, error_message = update_wishlist_item_api(token, selected_index, payload)
            
            if success:
                st.success("情報を更新しました！")
                st.cache_data.clear() # clean $ for next round data
                st.rerun()
            else:
                st.error(f"更新に失敗しました: {error_message}")

    # Delete feat
    def start_delete_confirmation():
        st.session_state.confirm_delete = True

    if not st.session_state.get('confirm_delete', False):
        st.button("このアイテムをリストから削除", on_click=start_delete_confirmation, type="primary")
    
    if st.session_state.get('confirm_delete', False):
        st.warning(f"**本当に「{selected_item['name']}」をリストから削除しますか？** この操作は取り消せません。")
        
        col1, col2, _ = st.columns([1, 1, 4])
        with col1:
            if st.button("はい", type="primary"):
                success, error_message = delete_wishlist_item_api(token, selected_index)
                if success:
                    st.success("アイテムを削除しました。")
                    st.session_state.confirm_delete = False 
                    st.cache_data.clear() 
                    st.rerun() 
                else:
                    st.error(f"削除に失敗しました: {error_message}")
                    st.session_state.confirm_delete = False

        with col2:
            if st.button("いいえ"):
                st.session_state.confirm_delete = False # 
                st.rerun() 