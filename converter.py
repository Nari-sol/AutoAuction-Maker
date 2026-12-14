import pandas as pd
import re
import unicodedata

def get_width(text):
    return sum(0.5 if unicodedata.east_asian_width(c) in ['H', 'Na'] else 1.0 for c in text)

def truncate_text(text, limit):
    count = 0.0
    res = []
    for c in text:
        w = 0.5 if unicodedata.east_asian_width(c) in ['H', 'Na'] else 1.0
        if count + w > limit:
            break
        count += w
        res.append(c)
    return "".join(res)

MAKER_LIST = [
    "ダイハツ", "BMW", "UDトラックス", "いすゞ", "アウディ", "アストンマーティン", "アバルト", 
    "アプリリア", "アルファ ロメオ", "オペル", "カワサキ", "クライスラー", "サーブ", "シトロエン", 
    "シボレー", "ジャガー", "スズキ", "スバル", "テスラ", "トモス", "トヨタ", "トライアンフ", 
    "ドゥカティ", "ハーレーダビッドソン", "ヒュンダイ", "フィアット", "フェラーリ", "フォルクスワーゲン", 
    "フォード", "プジョー", "ベスパ", "ベントレー", "ホンダ", "ボルボ", "ポルシェ", "マセラティ", 
    "マツダ", "メルセデス・ベンツ", "メルセデスベンツ", "ヤマハ", "ランチア", "ランドローバー", 
    "ランボルギーニ", "ルノー", "レクサス", "ロータス", "ローバー", "三菱ふそう", "三菱", 
    "日産", "日野自動車", "汎用タイプ", "スマート", "MINI", "コマツ", "DAIHATSU", "ベンツ",
    "アルファロメオ", "ALFA ROMEO", "OPEL", "ニッサン"
]

MAKER_ALIAS_MAP = {
    "MAZDA": "マツダ",
    "NISSAN": "日産",
    "ニッサン": "日産",
    "TOYOTA": "トヨタ",
    "HONDA": "ホンダ",
    "SUBARU": "スバル",
    "SUZUKI": "スズキ",
    "MITSUBISHI": "三菱",
    "DAIHATSU": "ダイハツ",
    "ISUZU": "いすゞ",
    "LEXUS": "レクサス",
    "MERCEDES": "メルセデス・ベンツ",
    "BENZ": "メルセデス・ベンツ",
    "メルセデスベンツ": "メルセデス・ベンツ",
    "VOLKSWAGEN": "フォルクスワーゲン",
    "VW": "フォルクスワーゲン",
    "AUDI": "アウディ",
    "PEUGEOT": "プジョー",
    "RENAULT": "ルノー",
    "CITROEN": "シトロエン",
    "FIAT": "フィアット",
    "ALFA ROMEO": "アルファ ロメオ",
    "アルファロメオ": "アルファ ロメオ",
    "OPEL": "オペル",
    "VOLVO": "ボルボ",
    "PORSCHE": "ポルシェ",
    "JAGUAR": "ジャガー",
    "LAND ROVER": "ランドローバー",
    "FORD": "フォード",
    "CHEVROLET": "シボレー",
    "CHRYSLER": "クライスラー",
    "JEEP": "ジープ",
    "FERRARI": "フェラーリ",
    "MASERATI": "マセラティ",
    "BENTLEY": "ベントレー",
    "ASTON MARTIN": "アストンマーティン",
    "LAMBORGHINI": "ランボルギーニ",
    "LOTUS": "ロータス",
    "ROVER": "ローバー",
    "SAAB": "サーブ",
    "SMART": "スマート",
    "ABARTH": "アバルト",
    "HYUNDAI": "ヒュンダイ",
    "TESLA": "テスラ",
    "BMW": "BMW",
    "MINI": "MINI",
}

_SOL_NOTICE_PATTERN = re.compile(
    r'(?:<\s*b\s*>\s*)?<\s*a\b[^>]*>\s*SOL商品検索サイト\s*<\s*/a\s*>(?:\s*<\s*/b\s*>)?.*?（検索ボックスに下記の純正品番を入れて下さい）。?\s*(?:<\s*br\s*[^>]*>\s*)*',
    flags=re.IGNORECASE | re.DOTALL,
)

def remove_sol_search_notice(add1: str) -> str:
    """additional1 から SOL商品検索サイト案内文のHTMLブロックを削除する。"""
    return _SOL_NOTICE_PATTERN.sub('', add1)

def extract_clean_maker(target_text: str) -> str:
    """対象テキストから正式なメーカー名（英語表記は日本語へ変換）を抽出する。"""
    if not target_text:
        return ""
    for m in MAKER_LIST:
        if m in target_text:
            return MAKER_ALIAS_MAP.get(m.upper(), MAKER_ALIAS_MAP.get(m, m))
    for alias in sorted(MAKER_ALIAS_MAP.keys(), key=len, reverse=True):
        if re.fullmatch(r'[A-Za-z0-9 ]+', alias):
            if re.search(rf'(?<![A-Za-z]){re.escape(alias)}(?![A-Za-z])', target_text, flags=re.IGNORECASE):
                return MAKER_ALIAS_MAP[alias]
        elif alias in target_text:
            return MAKER_ALIAS_MAP[alias]
    return ""

STORE_1 = "競り1（1号店・送料別）"
STORE_3 = "競り3（3号店・送料込み）"
STORE_4 = "競り4（4号店・送料込み）"

STORE_CONFIG = {
    STORE_1: {
        "is_shipping_included": False,
        "seller_id": "FJ5NeS99SC8HDJ1PhPKRoqDWW62UG",
        "guarantee_url": "https://store.shopping.yahoo.co.jp/solltd/solpage01.html",
        "banner_prefix": "1-",
        "image_dir": "solltd",
        "header_bgcolor": "#302833",
        "label_bgcolor": "#FFF4D6",
        "remove_bordercolor": True,
    },
    STORE_3: {
        "is_shipping_included": True,
        "seller_id": "CYWC2j57DBqjcNEscUthj1EQCzRbG",
        "guarantee_url": "https://store.shopping.yahoo.co.jp/solltd3/solpage01.html",
        "banner_prefix": "",
        "image_dir": "solltd",
        "header_bgcolor": "#B40000",
        "label_bgcolor": "#FFF4D6",
        "remove_bordercolor": False,
    },
    STORE_4: {
        "is_shipping_included": True,
        "seller_id": "dB8iQzJmtyaCDc2KFcm7BTqBCzTX",
        "guarantee_url": "https://store.shopping.yahoo.co.jp/solltd4/solpage01.html",
        "banner_prefix": "4-1-",
        "image_dir": "solltd4",
        "header_bgcolor": "#024675",
        "label_bgcolor": "#8cb3ce",
        "remove_bordercolor": True,
    },
}

def get_store_config(store_type: str) -> dict:
    """店舗種別に対応する設定辞書を返す。"""
    return STORE_CONFIG.get(store_type, STORE_CONFIG[STORE_1])

def build_base_html(html_template: str, store_type: str, add1: str, is_clickpost_row: bool) -> str:
    """店舗種別と商品条件に応じてテーブル装飾・バナー・追加画像・純正品番を反映したベースHTMLを組み立てる。"""
    html = html_template
    cfg = get_store_config(store_type)

    if cfg["remove_bordercolor"]:
        html = html.replace(
            'BORDER="1" WIDTH="100%" CELLPADDING="8" CELLSPACING="0" BORDERCOLOR="#D4AF37"',
            'BORDER="1" WIDTH="100%" CELLPADDING="8" CELLSPACING="0"',
        )
    if cfg["header_bgcolor"] != "#B40000":
        html = html.replace('BGCOLOR="#B40000"', f'BGCOLOR="{cfg["header_bgcolor"]}"')
    if cfg["label_bgcolor"] != "#FFF4D6":
        html = html.replace('BGCOLOR="#FFF4D6"', f'BGCOLOR="{cfg["label_bgcolor"]}"')

    add1_lower = add1.lower()
    is_14day = any(kw in add1_lower for kw in ("14週間", "14日", "１４日", "14day"))
    is_incompatible = is_14day or ("parts010.gif" in add1_lower) or ("supplies" in add1_lower)

    prefix = cfg["banner_prefix"]
    banner1 = f"{prefix}{'14day.jpg' if is_14day else '6month.jpg'}"
    banner2 = f"{prefix}{'tekigou2.jpg' if is_incompatible else 'tekigou.jpg'}"

    html = html.replace(
        '<CENTER><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/6month.jpg">',
        f'<CENTER><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/{banner1}">',
    )

    tekigou_placeholder = '<BR><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/tekigou.jpg">'
    tekigou_replacement = f'<BR><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/{banner2}">'
    if is_clickpost_row:
        tekigou_replacement += '<BR><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/YO-post.jpg">'
    html = html.replace(tekigou_placeholder, tekigou_replacement)

    if cfg["image_dir"] != "solltd":
        html = html.replace(
            'https://shopping.c.yimg.jp/lib/solltd/',
            f'https://shopping.c.yimg.jp/lib/{cfg["image_dir"]}/',
        )

    match_center = re.search(r"<\s*center\s*>(.*?)<\s*/center\s*>", add1, flags=re.IGNORECASE | re.DOTALL)
    if match_center:
        center_inner = match_center.group(1)
        img_matches = list(re.finditer(r"<\s*img\b[^>]*>", center_inner, flags=re.IGNORECASE))
        if len(img_matches) >= 3:
            second_img_end = img_matches[1].end()
            extracted_images = center_inner[second_img_end:]
            extracted_images = re.sub(r"(?i)(?:<\s*br\s*[^>]*>|\s)+$", "", extracted_images)

            match_last_center = list(re.finditer(r"<\s*/center\s*>", html, flags=re.IGNORECASE))
            if match_last_center:
                last_center_idx = match_last_center[-1].start()
                html = html[:last_center_idx] + extracted_images + html[last_center_idx:]

    match_parts = re.search(r"●純正品番.*?<\s*br\s*[^>]*>(.*?)(?=(?:<[^>]+>\s*)*●|$)", add1, flags=re.IGNORECASE | re.DOTALL)
    parts_exists = False
    if match_parts:
        ext_parts = match_parts.group(1)
        ext_parts = re.sub(r"(?i)^(?:<\s*br\s*[^>]*>|\s)+", "", ext_parts)
        ext_parts = re.sub(r"(?i)(?:<\s*br\s*[^>]*>|\s)+$", "", ext_parts)
        if ext_parts and ext_parts not in ["-", "－"]:
            parts_exists = True
            html = html.replace('【純正品番】', ext_parts)
    if not parts_exists:
        html = re.sub(r"<\s*tr[^>]*>(?:(?!<\s*/?tr[^>]*>).)*?【純正品番】.*?<\s*/tr\s*>", "", html, flags=re.IGNORECASE | re.DOTALL)

    return html

def process_csv(df: pd.DataFrame, store_type: str = "競り1（1号店・送料別）", image_settings: dict = None) -> tuple[pd.DataFrame, int]:
    result_df = df.copy()
    store_cfg = get_store_config(store_type)
    is_shipping_included = store_cfg["is_shipping_included"]
    
    price_col = pd.to_numeric(result_df.get('price', pd.Series([0]*len(result_df))), errors='coerce').fillna(0)
    ship_weight_col = pd.to_numeric(result_df.get('ship-weight', pd.Series([0]*len(result_df))), errors='coerce').fillna(0)
    postage_set_col = pd.to_numeric(result_df.get('postage-set', pd.Series([0]*len(result_df))), errors='coerce').fillna(0)
    name_col = result_df.get('name', pd.Series(['']*len(result_df))).astype(str)
    
    if is_shipping_included:
        name_col = name_col.str.replace(r'送料(?:185|240)円[\s ]*', '', regex=True)
    else:
        name_col = name_col.str.replace(r'送料185円[\s ]*', '', regex=True)
    result_df['name'] = name_col
        
    code_col = result_df.get('code', pd.Series(['']*len(result_df))).astype(str)
    
    code_split = code_col.str.split('-', n=1, expand=True)
    result_df['親品番'] = code_split[0].fillna('')
    if code_split.shape[1] > 1:
        result_df['子品番'] = code_split[1].fillna('')
    else:
        result_df['子品番'] = ''
        
    result_df['重量設定'] = ship_weight_col
    result_df['タイトル'] = name_col
    result_df['カテゴリ'] = result_df.get('auc-category', '')
    result_df['ストア内商品検索用キーワード'] = result_df.get('auc-store-keyword', '')

    if is_shipping_included:
        def calculate_shipping(weight):
            if weight == 0: return 770
            elif weight == 100: return 1100
            elif weight == 1: return 1650
            elif weight == 1000: return 3850
            else: return 0
        shipping_cost = ship_weight_col.apply(calculate_shipping)
        result_df['開始価格'] = (price_col + shipping_cost).astype(int)
        
        is_clickpost = (postage_set_col == 6)
        result_df.loc[is_clickpost, '重量設定'] = 50
        result_df.loc[is_clickpost, '開始価格'] = (price_col[is_clickpost] + 185).astype(int)
        
        def get_shipping_suffix(cost):
            if cost == 770: return "VVV"
            elif cost == 1100: return "WWW"
            elif cost == 1650: return "XXX"
            elif cost == 3850: return "YYY"
            elif cost == 185: return "SSS"
            else: return ""
        actual_shipping = shipping_cost.copy()
        actual_shipping[is_clickpost] = 185
        result_df['suffix'] = actual_shipping.apply(get_shipping_suffix)
    else:
        result_df['開始価格'] = price_col.astype(int)
        is_clickpost = (postage_set_col == 6)
        result_df.loc[is_clickpost, '重量設定'] = 0
        result_df['suffix'] = ""

    result_df['_is_clickpost'] = (postage_set_col == 6)
    result_df['即決価格'] = result_df['開始価格']
    result_df['開始価格'] = result_df['即決価格'] - 10
    result_df['個数'] = 10
    result_df['期間'] = 7
    result_df['終了時間'] = 0
    result_df['商品発送元の都道府県'] = '千葉県'
    result_df['商品発送元の市区町村'] = '木更津市'
    result_df['送料負担'] = '出品者' if is_shipping_included else '落札者'
    result_df['代金先払い、後払い'] = '代金先払い'
    result_df['商品の状態'] = '未使用'
    
    html_template = '<CENTER><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/960.jpg"></CENTER><BR><TABLE BORDER="1" WIDTH="100%" CELLPADDING="8" CELLSPACING="0" BORDERCOLOR="#D4AF37"><TR><TD COLSPAN="2" BGCOLOR="#B40000" ALIGN="LEFT"><FONT COLOR="#FFFFFF" ><B>適合情報</B></FONT></TD></TR><TR><TD WIDTH="25%" BGCOLOR="#FFF4D6" ALIGN="LEFT"><B>メーカー</B></TD><TD ALIGN="LEFT">【メーカー】<BR></TD></TR><TR><TD BGCOLOR="#FFF4D6" ALIGN="LEFT"><B>車種</B></TD><TD ALIGN="LEFT">【適合車種】<BR></TD></TR><TR ><TD BGCOLOR="#FFF4D6" ALIGN="LEFT"><B>対応純正品番</B></TD><TD ALIGN="LEFT">【純正品番】<BR></TD></TR></TABLE><FONT SIZE=2 COLOR=#666666>※上記車種にグレードや型式記載されている場合でも、年式・仕様等により適合しない場合がございます。<BR>※必ず実車に取付されている純正品番をご確認ください。<BR>★ブランド情報や商品詳細など、下記【商品説明】をご確認ください★</FONT><CENTER><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/6month.jpg"><BR><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/tekigou.jpg"><BR><BR><IMG SRC="https://shopping.c.yimg.jp/lib/solltd/iso.jpg"></CENTER>'
    
    output_rows = []
    skipped_count = 0
    
    for p_code, group in result_df.groupby('親品番', sort=False, dropna=False):
        group_len = len(group)
        is_title_over_50 = group_len > 50
        
        if not is_title_over_50:
            for seq, (idx, row) in enumerate(group.iterrows(), start=1):
                out_row = row.copy()
                p_str = str(p_code) if pd.notna(p_code) else ''
                
                if is_shipping_included:
                    suf = out_row.get('suffix', '')
                    base_code = f"{p_str}{suf}"
                    L = len(base_code)
                    if p_str == '':
                        out_row['管理番号'] = ""
                    elif L + 4 <= 20:
                        out_row['管理番号'] = f"{base_code}-Y{seq:02d}"
                    elif L + 2 <= 20:
                        alpha = chr(64 + seq) if seq <= 26 and seq > 0 else chr(64 + ((seq - 1) % 26 + 1))
                        out_row['管理番号'] = f"{base_code}-{alpha}"
                    else:
                        skipped_count += 1
                        continue
                else:
                    if p_str != '':
                        out_row['管理番号'] = f"{p_str}-Y{seq:02d}"
                    else:
                        out_row['管理番号'] = ""
                        
                add1 = remove_sol_search_notice(str(out_row.get('additional1', '')))
                target_block_start = ""
                if "【商品詳細】" in add1:
                    after_detail = add1.split("【商品詳細】", 1)[1]
                    find_idx = after_detail.find("●適合車種")
                    if find_idx != -1:
                        target_block_start = after_detail[find_idx:]
                else:
                    find_idx = add1.rfind("●適合車種")
                    if find_idx != -1:
                        target_block_start = add1[find_idx:]
                        
                extracted_lines = []
                maker_name_ext = ""
                if target_block_start:
                    import re
                    end_pattern = re.compile(r'(※|<A\b)', flags=re.IGNORECASE)
                    end_match = end_pattern.search(target_block_start)
                    block_content = target_block_start[:end_match.start()] if end_match else target_block_start
                    lines_arr = re.split(r'<\s*br\s*[^>]*>', block_content, flags=re.IGNORECASE)
                    
                    if len(lines_arr) >= 3:
                        maker_name_ext = re.sub(r'<[^>]+>', '', lines_arr[1]).strip()
                        for line_str in lines_arr[2:]:
                            line_clean = re.sub(r'<[^>]+>', '', line_str).strip()
                            if line_clean:
                                extracted_lines.append(line_clean)
                                
                compressed_str = "\n".join(extracted_lines)
                
                is_clickpost_row = bool(out_row.get('_is_clickpost', False))
                html = build_base_html(html_template, store_type, add1, is_clickpost_row)
                    
                target_text = maker_name_ext if maker_name_ext else add1
                clean_maker = extract_clean_maker(target_text)
                        
                html_cars = compressed_str.replace('\n', '<BR>') if compressed_str else ""
                
                match_desc = re.search(r"(【商品詳細】.*)", add1, flags=re.IGNORECASE | re.DOTALL)
                if match_desc:
                    extracted_detail = match_desc.group(1)
                else:
                    if "●適合車種" in add1:
                        idx = add1.rfind("●適合車種")
                        extracted_detail = add1[idx:]
                    else:
                        extracted_detail = ""
                        
                seller_id = store_cfg["seller_id"]
                    
                search_link_block = f'<A HREF="https://auctions.yahoo.co.jp/seller/{seller_id}?p={clean_maker}&b=1&n=50&select=23" TARGET="new">その他{clean_maker}対応パーツはこちら</A><BR><BR><A HREF="https://auctions.yahoo.co.jp/seller/{seller_id}?b=1&is_postage_mode=1&n=50&select=23" TARGET="new">【当店ストアページ】</A>より、お探しの車種や純正品番からも検索いただけます！<BR><BR> <BR>'
                
                html_display_maker = maker_name_ext if maker_name_ext else clean_maker
                new_block_full = (
                    f"<B>●適合車種</B><BR>"
                    f"{html_display_maker}<BR>"
                    f"{html_cars}<BR>"
                    f"※上記車種にグレードや型式記載されている場合でも、年式・仕様等により適合しない場合が御座います。必ず実車に取付されている純正品番をご確認の上ご注文お願いします。<BR><BR>"
                    f"{search_link_block}"
                )
                
                extracted_detail = re.sub(
                    r"(?:<\s*b\s*>\s*)?●適合車種.*?ご注文お願いします。(?:<\s*br\s*[^>]*>\s*)*",
                    new_block_full,
                    extracted_detail,
                    flags=re.IGNORECASE | re.DOTALL
                )
                    
                html = html + extracted_detail
                
                html = html.replace('【メーカー】', html_display_maker if html_display_maker else '')
                    
                html_cars = compressed_str.replace('\n', '<BR>') if compressed_str else ""
                html = html.replace('【適合車種】', html_cars)
                html = re.sub(r"(?i)(?:<\s*br\s*[^>]*>\s*){4}", "<BR><BR>", html)
                
                guarantee_url = store_cfg["guarantee_url"]
                html = html + f"<B>●保証について</B><BR>保証内容はご購入頂いた商品のみとなります。<BR>当社では初期不良、商品保証期間で対応が異なります。<BR><B><A HREF={guarantee_url} TARGET=new>コチラ</A></B>をご一読ください。 <BR> <BR>"
                
                html = html.replace('\n', '').replace('\r', '')
                out_row['説明'] = html
                
                prod_match = re.search(r"●商品説明.*?<\s*br\s*[^>]*>(.*?)(?:<\s*br\s*[^>]*>|$)", add1, flags=re.IGNORECASE)
                product_name = ""
                if prod_match:
                    product_name = prod_match.group(1).strip()
                    product_name = re.sub(r"<[^>]+>", "", product_name)
                    product_name = re.sub(r"リビルト|新品|[【】\[\]「」『』]", "", product_name).strip()
                    product_name = re.sub(r"\s+", " ", product_name).strip()
                    
                img_car_str = compressed_str.replace('\n', ' ') if compressed_str else ""
                img_car_str = re.sub(r"\s+", " ", img_car_str).strip()
                maker_prod_parts = [p for p in [clean_maker, product_name] if p]
                maker_prod_str = " ".join(maker_prod_parts)
                
                final_comment = ""
                if get_width(maker_prod_str) > 20.0:
                    final_comment = truncate_text(maker_prod_str, 20.0)
                else:
                    if img_car_str:
                        car_blocks = img_car_str.split(" ")
                        while len(car_blocks) > 0:
                            current_car = " ".join(car_blocks)
                            parts = [p for p in [clean_maker, current_car, product_name] if p]
                            test_comment = " ".join(parts)
                            if get_width(test_comment) <= 20.0:
                                final_comment = test_comment
                                break
                            car_blocks.pop()
                        if not final_comment:
                            final_comment = maker_prod_str
                    else:
                        final_comment = maker_prod_str
                        
                for i in range(1, 11):
                    out_row[f'画像{i}コメント'] = final_comment
                    
                out_row['最低評価'] = 0
                out_row['悪評割合制限'] = 'はい'
                out_row['入札者認証制限'] = 'いいえ'
                out_row['自動延長'] = 'いいえ'
                out_row['商品の自動再出品'] = 3
                out_row['注目のオークション'] = 0
                out_row['消費税設定'] = 10
                out_row['税込みフラグ'] = 'はい'
                out_row['商品保存先フォルダパス'] = '新規作成中'
                out_row['配送グループ'] = 1
                if is_clickpost_row:
                    if is_shipping_included:
                        out_row['配送グループ'] = 3
                    else:
                        out_row['配送グループ'] = 6
                out_row['発送までの日数'] = 4
                
                output_rows.append(out_row)

        else:
            extracted_lines_all = []
            
            for _, row in group.iterrows():
                add1 = remove_sol_search_notice(str(row.get('additional1', '')))
                target_block_start = ""
                if "【商品詳細】" in add1:
                    after_detail = add1.split("【商品詳細】", 1)[1]
                    idx = after_detail.find("●適合車種")
                    if idx != -1:
                        target_block_start = after_detail[idx:]
                else:
                    idx = add1.rfind("●適合車種")
                    if idx != -1:
                        target_block_start = add1[idx:]
                        
                if target_block_start:
                    import re
                    end_pattern = re.compile(r'(※|<A\b)', flags=re.IGNORECASE)
                    end_match = end_pattern.search(target_block_start)
                    block_content = target_block_start[:end_match.start()] if end_match else target_block_start
                        
                    lines_arr = re.split(r'<\s*br\s*[^>]*>', block_content, flags=re.IGNORECASE)
                    
                    if len(lines_arr) >= 3:
                        raw_maker = re.sub(r'<[^>]+>', '', lines_arr[1]).strip()
                        html_maker_ext = raw_maker
                        for line_str in lines_arr[2:]:
                            line_clean = re.sub(r'<[^>]+>', '', line_str).strip()
                            if line_clean:
                                if "ベンツ" in html_maker_ext or "メルセデス" in html_maker_ext:
                                    match_code = re.search(r'[A-Za-z]\d{3}', line_clean)
                                    if match_code:
                                        line_clean = match_code.group(0).upper()
                                extracted_lines_all.append((html_maker_ext, line_clean))
            
            grouped_for_merge = {}
            for maker, line_str in extracted_lines_all:
                import re
                parts = re.split(r'[  ]+', line_str, maxsplit=1)
                car_name = parts[0]
                model_name = parts[1] if len(parts) > 1 else ""
                
                key = (maker, car_name)
                if key not in grouped_for_merge:
                    grouped_for_merge[key] = []
                if model_name and model_name not in grouped_for_merge[key]:
                    grouped_for_merge[key].append(model_name)
                    
            unique_lines = []
            for (maker, car_name), models in grouped_for_merge.items():
                if models:
                    merged_line = f"{car_name} " + " ".join(models)
                else:
                    merged_line = car_name
                unique_lines.append((maker, merged_line))
            elements = unique_lines
            
            raw_title = str(group.iloc[0].get('name', ''))
            
            brand_prefix = ""
            first_maker_pos = -1
            for m in MAKER_LIST:
                pos = raw_title.find(m)
                if pos != -1:
                    if first_maker_pos == -1 or pos < first_maker_pos:
                        first_maker_pos = pos
                        
            if first_maker_pos > 0:
                brand_prefix = raw_title[:first_maker_pos].strip()
                raw_title = raw_title[first_maker_pos:]
                
            for m in MAKER_LIST:
                raw_title = raw_title.replace(m, "")
            for _, line_str in elements:
                import re
                parts = re.split(r'[  ]+', line_str)
                for p in parts:
                    raw_title = raw_title.replace(p, "")
            base_title = re.sub(r"\s+", " ", raw_title).strip()

            if len(elements) > 50:
                grouped_by_maker = {}
                for maker, line_str in elements:
                    if maker not in grouped_by_maker:
                        grouped_by_maker[maker] = []
                    grouped_by_maker[maker].append(line_str)
                
                level2_elements = []
                for maker, lines_group in grouped_by_maker.items():
                    for i in range(0, len(lines_group), 3):
                        combined_lines = lines_group[i:i+3]
                        level2_elements.append((maker, combined_lines))
                        
                if len(level2_elements) <= 50:
                    elements = level2_elements
                else:
                    level3_elements = []
                    for maker, lines_group in grouped_by_maker.items():
                        level3_elements.append((maker, lines_group))
                        
                    if len(level3_elements) <= 50:
                        elements = level3_elements
                    else:
                        level4_lines = []
                        for maker, lines_group in grouped_by_maker.items():
                            level4_lines.append(maker)
                            level4_lines.extend(lines_group)
                        elements = [("COMBINED", level4_lines)]
            else:
                elements = [(maker, [line_str]) for maker, line_str in elements]
                
            if not elements:
                elements = [(None, [])]
                
            for seq, (maker, lines_list) in enumerate(elements, start=1):
                row_idx = seq - 1 if (seq - 1) < len(group) else len(group) - 1
                out_row = group.iloc[row_idx].copy()
                
                p_str = str(p_code) if pd.notna(p_code) else ''
                
                if is_shipping_included:
                    suf = out_row.get('suffix', '')
                    base_code = f"{p_str}{suf}"
                    L = len(base_code)
                    if p_str == '':
                        out_row['管理番号'] = ""
                    elif L + 4 <= 20:
                        out_row['管理番号'] = f"{base_code}-Y{seq:02d}"
                    elif L + 2 <= 20:
                        alpha = chr(64 + seq) if seq <= 26 and seq > 0 else chr(64 + ((seq - 1) % 26 + 1))
                        out_row['管理番号'] = f"{base_code}-{alpha}"
                    else:
                        skipped_count += 1
                        continue
                else:
                    if p_str != '':
                        out_row['管理番号'] = f"{p_str}-Y{seq:02d}"
                    else:
                        out_row['管理番号'] = ""
                        
                compressed_str = "\n".join(lines_list)
                
                import re
                
                clean_title_maker = ""
                if maker is not None and maker != "COMBINED":
                    clean_title_maker = re.sub(r'[ /A-Za-zａ-ｚＡ-Ｚ]+', '', maker).strip()
                
                title_parts = []
                if brand_prefix:
                    title_parts.append(brand_prefix)
                if clean_title_maker:
                    title_parts.append(clean_title_maker)
                
                prefix = " ".join(title_parts)
                if prefix:
                    prefix += " "
                    
                car_str_part = compressed_str.replace('\n', ' ')
                car_str_part = re.sub(r"\s+", " ", car_str_part).strip()
                
                def build_title(cars):
                    mid = f"{cars} " if cars else ""
                    return f"{prefix}{mid}{base_title}".strip()
                
                test_title = build_title(car_str_part)
                
                if len(test_title) <= 65:
                    final_title = test_title
                else:
                    car_blocks = car_str_part.split(" ") if car_str_part else []
                    min_len = min(2, len(car_blocks))
                    
                    while len(car_blocks) > min_len:
                        car_blocks.pop()
                        current_cars = " ".join(car_blocks)
                        if len(build_title(current_cars)) <= 65:
                            break
                    
                    final_title = build_title(" ".join(car_blocks))
                    if len(final_title) > 65:
                        current_cars = " ".join(car_blocks)
                        mid = f"{current_cars} " if current_cars else ""
                        
                        import re
                        base_blocks = re.split(r'[  ]+', base_title)
                        while len(base_blocks) > 0:
                            base_blocks.pop()
                            current_base = " ".join(base_blocks)
                            test_t = f"{prefix}{mid}{current_base}".strip()
                            if len(test_t) <= 65 and len(test_t) > 0:
                                final_title = test_t
                                break
                        else:
                            final_title = f"{prefix}{mid}"[:65].strip()
                
                out_row['タイトル'] = final_title
                
                add1 = remove_sol_search_notice(str(out_row.get('additional1', '')))
                is_clickpost_row = bool(out_row.get('_is_clickpost', False))
                html = build_base_html(html_template, store_type, add1, is_clickpost_row)
                    
                target_block_start = ""
                if "【商品詳細】" in add1:
                    after_detail = add1.split("【商品詳細】", 1)[1]
                    find_idx = after_detail.find("●適合車種")
                    if find_idx != -1:
                        target_block_start = after_detail[find_idx:]
                else:
                    find_idx = add1.rfind("●適合車種")
                    if find_idx != -1:
                        target_block_start = add1[find_idx:]
                        
                block_content = ""
                if target_block_start:
                    end_pattern = re.compile(r'(※|<A\b)', flags=re.IGNORECASE)
                    end_match = end_pattern.search(target_block_start)
                    block_content = target_block_start[:end_match.start()] if end_match else target_block_start

                target_text = maker if (maker is not None and maker != "COMBINED") else add1
                clean_maker = extract_clean_maker(target_text)
                        
                html_cars = compressed_str.replace('\n', '<BR>') if compressed_str else ""
                
                match_desc = re.search(r"(【商品詳細】.*)", add1, flags=re.IGNORECASE | re.DOTALL)
                if match_desc:
                    extracted_detail = match_desc.group(1)
                else:
                    if "●適合車種" in add1:
                        idx = add1.rfind("●適合車種")
                        extracted_detail = add1[idx:]
                    else:
                        extracted_detail = ""
                        
                seller_id = store_cfg["seller_id"]
                    
                search_link_block = f'<A HREF="https://auctions.yahoo.co.jp/seller/{seller_id}?p={clean_maker}&b=1&n=50&select=23" TARGET="new">その他{clean_maker}対応パーツはこちら</A><BR><BR><A HREF="https://auctions.yahoo.co.jp/seller/{seller_id}?b=1&is_postage_mode=1&n=50&select=23" TARGET="new">【当店ストアページ】</A>より、お探しの車種や純正品番からも検索いただけます！<BR><BR> <BR>'
                
                html_display_maker = maker if (maker is not None and maker != "COMBINED") else clean_maker
                new_block_full = (
                    f"<B>●適合車種</B><BR>"
                    f"{html_display_maker}<BR>"
                    f"{html_cars}<BR>"
                    f"※上記車種にグレードや型式記載されている場合でも、年式・仕様等により適合しない場合が御座います。必ず実車に取付されている純正品番をご確認の上ご注文お願いします。<BR><BR>"
                    f"{search_link_block}"
                )
                
                extracted_detail = re.sub(
                    r"(?:<\s*b\s*>\s*)?●適合車種.*?ご注文お願いします。(?:<\s*br\s*[^>]*>\s*)*",
                    new_block_full,
                    extracted_detail,
                    flags=re.IGNORECASE | re.DOTALL
                )
                    
                html = html + extracted_detail
                
                html = html.replace('【メーカー】', html_display_maker if html_display_maker else '')
                    
                html_cars = compressed_str.replace('\n', '<BR>') if compressed_str else ""
                html = html.replace('【適合車種】', html_cars)
                
                html = re.sub(r"(?i)(?:<\s*br\s*[^>]*>\s*){4}", "<BR><BR>", html)
                
                guarantee_url = store_cfg["guarantee_url"]
                html = html + f"<B>●保証について</B><BR>保証内容はご購入頂いた商品のみとなります。<BR>当社では初期不良、商品保証期間で対応が異なります。<BR><B><A HREF={guarantee_url} TARGET=new>コチラ</A></B>をご一読ください。 <BR> <BR>"
                
                html = html.replace('\n', '').replace('\r', '')
                out_row['説明'] = html
                
                prod_match = re.search(r"●商品説明.*?<\s*br\s*[^>]*>(.*?)(?:<\s*br\s*[^>]*>|$)", add1, flags=re.IGNORECASE)
                product_name = ""
                if prod_match:
                    product_name = prod_match.group(1).strip()
                    product_name = re.sub(r"<[^>]+>", "", product_name)
                    product_name = re.sub(r"リビルト|新品|[【】\[\]「」『』]", "", product_name).strip()
                    product_name = re.sub(r"\s+", " ", product_name).strip()
                    
                img_car_str = compressed_str.replace('\n', ' ') if compressed_str else ""
                img_car_str = re.sub(r"\s+", " ", img_car_str).strip()
                
                maker_prod_parts = [p for p in [clean_maker, product_name] if p]
                maker_prod_str = " ".join(maker_prod_parts)
                
                final_comment = ""
                if get_width(maker_prod_str) > 20.0:
                    final_comment = truncate_text(maker_prod_str, 20.0)
                else:
                    if img_car_str:
                        car_blocks = img_car_str.split(" ")
                        while len(car_blocks) > 0:
                            current_car = " ".join(car_blocks)
                            parts = [p for p in [clean_maker, current_car, product_name] if p]
                            test_comment = " ".join(parts)
                            if get_width(test_comment) <= 20.0:
                                final_comment = test_comment
                                break
                            car_blocks.pop()
                        if not final_comment:
                            final_comment = maker_prod_str
                    else:
                        final_comment = maker_prod_str
                        
                for i in range(1, 11):
                    out_row[f'画像{i}コメント'] = final_comment
                    
                out_row['最低評価'] = 0
                out_row['悪評割合制限'] = 'はい'
                out_row['入札者認証制限'] = 'いいえ'
                out_row['自動延長'] = 'いいえ'
                out_row['商品の自動再出品'] = 3
                out_row['注目のオークション'] = 0
                out_row['消費税設定'] = 10
                out_row['税込みフラグ'] = 'はい'
                out_row['商品保存先フォルダパス'] = '新規作成中'
                out_row['配送グループ'] = 1
                if is_clickpost_row:
                    if is_shipping_included:
                        out_row['配送グループ'] = 3
                    else:
                        out_row['配送グループ'] = 6
                out_row['発送までの日数'] = 4
                
                output_rows.append(out_row)

    final_result_df = pd.DataFrame(output_rows)
    
    if image_settings:
        for col_name, val in image_settings.items():
            if val.strip():
                final_result_df[col_name] = val

    for i in range(1, 11):
        img_col = f"画像{i}"
        comment_col = f"画像{i}コメント"
        if comment_col in final_result_df.columns:
            if img_col in final_result_df.columns:
                is_empty = final_result_df[img_col].fillna("").astype(str).str.strip() == ""
                final_result_df.loc[is_empty, comment_col] = ""
            else:
                final_result_df[comment_col] = ""
                
    expected_columns = [
        "管理番号", "カテゴリ", "タイトル", "説明", "ストア内商品検索用キーワード", 
        "開始価格", "即決価格", "個数", "期間", "終了時間", 
        "商品発送元の都道府県", "商品発送元の市区町村", "送料負担", "代金先払い、後払い", "商品の状態", 
        "画像1", "画像1コメント", "画像2", "画像2コメント", "画像3", "画像3コメント", 
        "画像4", "画像4コメント", "画像5", "画像5コメント", "画像6", "画像6コメント", 
        "画像7", "画像7コメント", "画像8", "画像8コメント", "画像9", "画像9コメント", 
        "画像10", "画像10コメント", "最低評価", "悪評割合制限", "入札者認証制限", "自動延長", 
        "商品の自動再出品", "自動値下げ", "注目のオークション", "重量設定", "消費税設定", 
        "税込みフラグ", "JANコード・ISBNコード", "ブランドID", "商品スペックサイズ種別", 
        "商品スペックサイズID", "商品分類ID", "商品保存先フォルダパス", "配送グループ", "発送までの日数"
    ]
    
    for col in expected_columns:
        if col not in final_result_df.columns:
            final_result_df[col] = ""
            
    final_df = final_result_df[expected_columns].copy()
    
    return final_df, skipped_count