import streamlit as st
import pandas as pd

# 商品カテゴリとアイテムのデータ
PRODUCT_CATEGORIES = {
    "防災セット": ["防災セット", "ヘルメット", "防災ずきん", "懐中電灯", "予備電池", "軍手", "携帯ラジオ", "レインウェア", "モバイルバッテリー", "マッチやろうそく", "筆記用具"],
    "飲料水・食料品": ["カップ麺", "缶詰", "ビスケット", "チョコレート", "水"],
    "救急用品": ["ばんそうこう", "包帯", "消毒液", "常備薬"],
    "衣類・防寒": ["衣類", "下着", "毛布", "使い捨てカイロ", "タオル", "紐なしのズック靴"],
    "貴重品": ["預金通帳", "印鑑", "現金", "健康保険証"],
    "衛生用品": ["マスク", "体温計", "手指の消毒", "携帯トイレ", "ハンドソープ", "洗面用具", "ウェットティッシュ"],
    "子供がいる方": ["ミルク", "おしりふき", "哺乳瓶", "抱っこ紐", "離乳食", "子供の靴", "紙おむつ", "携帯カトラリー", "携帯用おしり洗浄機", "ネックライト"],
    "女性の方": ["生理用品", "サニタリーショーツ", "基礎化粧品", "おりものシート", "中身の見えないゴミ袋", "防犯ブザー"],
    "高齢者の方": ["大人用紙パンツ", "介護食", "デリケートゾーンの洗浄剤", "杖", "入れ歯用洗浄機", "持病の薬", "補聴器", "吸水パッド", "お薬手帳のコピー"]
}

def initialize_data():
    """セッションデータ（欲しいものリスト、ログイン状態）を初期化する"""
    if 'supporter_logged_in' not in st.session_state:
        st.session_state.supporter_logged_in = False
    if 'shelter_logged_in' not in st.session_state:
        st.session_state.shelter_logged_in = False
        
    if 'wish_list' not in st.session_state:
        st.session_state.wish_list = pd.DataFrame(columns=[
            'shelter_id', 
            'category', 
            'item', 
            'needed_total', # 最初に必要だった数
            'needed_current', # 現在の残り必要数
            'priority', 
            'note'
        ])

def add_to_wish_list(shelter_id, category, item, needed, priority, note):
    """欲しいものリストにアイテムを追加する"""
    new_item = pd.DataFrame([{
        'shelter_id': shelter_id,
        'category': category,
        'item': item,
        'needed_total': needed,
        'needed_current': needed,
        'priority': priority,
        'note': note
    }])
    st.session_state.wish_list = pd.concat([st.session_state.wish_list, new_item], ignore_index=True)

def update_wish_list_item(index, new_needed_current, new_priority):
    """欲しいものリストのアイテムを更新する"""
    st.session_state.wish_list.loc[index, 'needed_current'] = new_needed_current
    st.session_state.wish_list.loc[index, 'priority'] = new_priority