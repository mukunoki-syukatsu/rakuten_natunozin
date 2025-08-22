import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import requests

from design import apply_custom_css, show_header, show_sidebar
from data import initialize_data

API_BASE_URL = "http://127.0.0.1:8000"

initialize_data()
if not st.session_state.get("supporter_logged_in"):
    st.error("このページにアクセスするにはログインが必要です。")
    st.page_link("pages/1_Supporter_Login.py", label="支援者ログインページへ", icon="💖")
    st.stop()
    
# デザイン適用
apply_custom_css()
show_header()
show_sidebar()

# status 
if 'selected_shelter_name' not in st.session_state:
    st.session_state.selected_shelter_name = ""

# logic
@st.cache_data
def get_shelter_and_item_data():
    try:
        shelters_res = requests.get(f"{API_BASE_URL}/shelter/shelters/")
        shelters_res.raise_for_status()
        shelters_data = pd.DataFrame(shelters_res.json())

        items_res = requests.get(f"{API_BASE_URL}/item/")
        items_res.raise_for_status()
        items_data = pd.DataFrame(items_res.json())
        
        wishlists_res = requests.get(f"{API_BASE_URL}/wishlist/")
        wishlists_res.raise_for_status()
        wishlists_data = pd.DataFrame(wishlists_res.json())

        return shelters_data, items_data, wishlists_data
    except requests.exceptions.RequestException as e:
        st.error(f"初期データの取得に失敗しました: {e}")
        return None, None, None

@st.cache_data
def get_wishlist_for_shelter_api(shelter_id: int):
    try:
        response = requests.get(f"{API_BASE_URL}/wishlist/shelter/{shelter_id}")
        if response.status_code == 404:
            return pd.DataFrame()
        response.raise_for_status()
        return pd.DataFrame(response.json())
    except requests.exceptions.RequestException:
        return pd.DataFrame()

# --- page content ---
st.markdown("<h2>避難所マップ</h2>", unsafe_allow_html=True)
st.write("支援を必要としている避難所を探しましょう。赤色のピンは「欲しいものリスト」が登録されている避難所です。")

shelters_df, items_df, wishlists_df = get_shelter_and_item_data()

if shelters_df is None or items_df is None:
    st.error("データの読み込みに失敗したため、ページを表示できません。")
    st.stop()

wish_list_shelter_ids = set(wishlists_df['shelter_id']) if not wishlists_df.empty else set()
shelters_df['pin_color'] = shelters_df['id'].apply(lambda x: 'red' if x in wish_list_shelter_ids else 'blue')
try:
    coords_df = pd.read_csv("shelters.csv")[['id', 'latitude', 'longitude']]
    shelters_df = pd.merge(shelters_df, coords_df, on='id', how='left')
except FileNotFoundError:
    st.error("座標データファイル(shelters.csv)が見つかりません。")
    st.stop()


col1, col2 = st.columns([1, 2])
with col1:
    st.subheader("避難所を検索・選択")
    
    def on_selectbox_change():
        st.session_state.selected_shelter_name = st.session_state.shelter_selector

    st.selectbox(
        "名前で選択",
        options=[""] + shelters_df['name'].tolist(),
        key="shelter_selector",
        on_change=on_selectbox_change,
        format_func=lambda x: "選択してください" if x == "" else x
    )
    
    st.markdown("---")
    st.subheader("避難所リスト")
    for index, row in shelters_df.iterrows():
        icon = "🔴" if row['pin_color'] == 'red' else "🔵"
        if st.button(f"{icon} {row['name']}", key=f"list_{row['id']}"):
            st.session_state.selected_shelter_name = row['name']
            st.rerun()

with col2:
    if 'latitude' in shelters_df.columns and not shelters_df['latitude'].isnull().all():
        map_center = [shelters_df['latitude'].mean(), shelters_df['longitude'].mean()]
        m = folium.Map(location=map_center, zoom_start=9)

        for index, row in shelters_df.iterrows():
            if pd.notna(row['latitude']) and pd.notna(row['longitude']):
                popup_html = f"<b>{row['name']}</b><br>{row['address']}"
                popup = folium.Popup(popup_html, max_width=300)
                folium.Marker(
                    [row['latitude'], row['longitude']],
                    popup=popup,
                    tooltip=row['name'],
                    icon=folium.Icon(color=row['pin_color'])
                ).add_to(m)
        st_folium(m, width='100%', height=500)
    else:
        st.warning("避難所の座標情報が見つからないため、マップを表示できません。")


if st.session_state.selected_shelter_name:
    selected_shelter_series = shelters_df.loc[shelters_df['name'] == st.session_state.selected_shelter_name]
    
    if not selected_shelter_series.empty:
        selected_shelter = selected_shelter_series.iloc[0]
        st.markdown("---")
        st.subheader(f"📍 {selected_shelter['name']} の詳細")
        st.write(f"**住所:** {selected_shelter['address']}")
        
        if selected_shelter['pin_color'] == 'red':
            st.success("✅ この避難所は欲しいものリストを登録しています。")
            
            shelter_wish_list_df = get_wishlist_for_shelter_api(selected_shelter['id'])
            
            if not shelter_wish_list_df.empty and (items_df is not None and not items_df.empty):
                items_df_renamed = items_df.rename(columns={"name": "item_name"})
                display_df = pd.merge(shelter_wish_list_df, items_df_renamed, left_on='item_id', right_on='id', how='left')
                
                st.write("---")
                st.subheader("欲しいものリスト")
                
                display_df_sorted = display_df.sort_values(by='priority', ascending=True)
                
                for idx, item_row in display_df_sorted.iterrows():
                    with st.container(border=True):
                        c1, c2 = st.columns([3, 1])
                        with c1:
                            st.markdown(f"**{item_row['item_name']}** (`{item_row['category']}`)")
                            st.markdown(f"**必要数:** <span style='color:red; font-size:1.2em; font-weight:bold;'>{item_row['needed_quantity'] - item_row['received_quantity']}</span>", unsafe_allow_html=True)
                            st.markdown(f"**優先度:** {'★' * item_row['priority']}{'☆' * (3 - item_row['priority'])}")
                            if pd.notna(item_row['user_note']) and item_row['user_note']:
                                st.info(f"📝 **コメント:** {item_row['user_note']}")
                        with c2:
                            rakuten_url = item_row['rakuten_search_url']
                            st.link_button("楽天市場で探す 🛒", url=rakuten_url, use_container_width=True)
            else:
                 st.info("ℹ️ この避難所は欲しいものリストを登録していますが、現在リストは空か、取得に失敗しました。")
        else:
            st.info("ℹ️ この避難所はまだ欲しいものリストを登録していません。")