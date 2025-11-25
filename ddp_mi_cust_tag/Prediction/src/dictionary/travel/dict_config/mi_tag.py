from typing import List, Dict

mi_tags_data: List[Dict[str, object]] = [
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200, 'name_lvl2': '旅行', 'mi_tag_ctlg3': 200, 'name_lvl3': '旅行', 'lvl': 1}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200, 'name_lvl2': '旅行', 'mi_tag_ctlg3': 200, 'name_lvl3': '旅行','lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200, 'name_lvl2': '旅行', 'mi_tag_ctlg3': 200, 'name_lvl3': '旅行', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001, 'name_lvl3': '亞洲', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200002, 'name_lvl2': '美洲', 'mi_tag_ctlg3': 200002, 'name_lvl3': '美洲', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200003, 'name_lvl2': '歐洲', 'mi_tag_ctlg3': 200003, 'name_lvl3': '歐洲', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200004, 'name_lvl2': '紐澳', 'mi_tag_ctlg3': 200004, 'name_lvl3': '紐澳', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200005, 'name_lvl2': '非洲', 'mi_tag_ctlg3': 200005, 'name_lvl3': '非洲', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200006, 'name_lvl2': '中東', 'mi_tag_ctlg3': 200006, 'name_lvl3': '中東', 'lvl': 2}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001001, 'name_lvl3': '中港澳', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001002, 'name_lvl3': '日本', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001003, 'name_lvl3': '越南', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001004, 'name_lvl3': '南韓', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001005, 'name_lvl3': '泰國', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001006, 'name_lvl3': '菲律賓', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001007, 'name_lvl3': '新加坡', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001008, 'name_lvl3': '台灣', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001009, 'name_lvl3': '土耳其', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200001, 'name_lvl2': '亞洲', 'mi_tag_ctlg3': 200001010, 'name_lvl3': '其他亞洲國家', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200002, 'name_lvl2': '美洲', 'mi_tag_ctlg3': 200002001, 'name_lvl3': '美加', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200002, 'name_lvl2': '美洲', 'mi_tag_ctlg3': 200002002, 'name_lvl3': '中南美洲', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200003, 'name_lvl2': '歐洲', 'mi_tag_ctlg3': 200003001, 'name_lvl3': '歐洲', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200004, 'name_lvl2': '紐澳', 'mi_tag_ctlg3': 200004001, 'name_lvl3': '紐澳', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200005, 'name_lvl2': '非洲', 'mi_tag_ctlg3': 200005001, 'name_lvl3': '非洲', 'lvl': 3}, 
    {'mi_tag_ctlg1': 200, 'name_lvl1': '旅行', 'mi_tag_ctlg2': 200006, 'name_lvl2': '中東', 'mi_tag_ctlg3': 200006001, 'name_lvl3': '中東', 'lvl': 3}
]
