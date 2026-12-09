import html
from urllib.parse import quote
from db_manager import DatabaseManager
from ui_layout import get_sidebar_html

COLOR_MAPPING = {
    1: '#00FF99', 2: '#00FFFF', 3: '#99CC00', 4: '#99CC00',
    5: '#CCFF66', 6: '#CCFF99', 7: '#FFFF99', 8: '#FFCC00',
    9: '#FF9900', 10: '#FF66FF', 11: '#FF11B5', 12: '#FF0000',
    13: '#FFFFFF', 14: '#FFFFFF', 15: '#FFFFFF', 16: '#FFFFFF',
}

ROUTBA_COLORS = {
    1: ('#00FF99', '#856404'), 2: ('#00FF99', '#856404'),
    3: ('#00FFFF', '#856404'), 4: ('#99CC00', '#155724'),
    5: ('#CCFF66', '#155724'), 6: ('#CCFF99', '#155724'),
    7: ('#FFFF99', '#0c5460'), 8: ('#FFCC00', '#0c5460'),
    9: ('#FF9900', '#0c5460'), 10: ('#FF66FF', '#721c24'),
    11: ('#FF11B5', '#721c24'), 12: ('#FF0000', '#ffffff'),
}

def render_main_page(section, record, current_idx, total_records, search_kw="", has_sharh=False, chahid_id=0, origin="search", back_idx=0, extra_params=None):
    rouat_split_sections = (
        "QoullAlahadith", "AssanidToroq", "DirassatHadithArd",
        "AtrafArd", "Jamiaematn", "Chaouahid",
        "QoutubHadithArd", "RouatHadithArd", "RaouiChaikhArd", "RaouiTilmidArd"
    )
    extra_params = extra_params or {}
    q_search = quote(search_kw)
    
    qitab = html.escape(str(record.get("qitabtakhrij") or "---")) if record else "---"
    raqm = html.escape(str(record.get("raqmtakhrij") or "---")) if record else "---"
    issnad = html.escape(str(record.get("issnad") or "---")) if record else "---"
    matn = html.escape(str(record.get("matn") or "---")) if record else "---"
    qoutub = html.escape(str(record.get("qoutubtakhrij") or "---")) if record else "---"
    tartib = str(record.get("exact_tartib") or record.get("tartib") or 0) if record else "0"
    rec_chahid = int(record.get("chahid") or record.get("chahidqout") or chahid_id or 0) if record else 0
    is_qouran = bool(record.get("qouran")) if record else False

    issnad_num = int(record.get("raqmissnad") or 0) if record else 0
    matn_num = int(record.get("raqmmatn") or 0) if record else 0
    issnad_bg = COLOR_MAPPING.get(issnad_num, "#d4edda")
    matn_bg = COLOR_MAPPING.get(matn_num, "#d4edda")
    issnad_fg = "#ffffff" if issnad_num == 12 else "#333333"
    matn_fg = "#ffffff" if matn_num == 12 else "#333333"

    raw_hadith = DatabaseManager.format_symbols(record.get("hadith") or "") if record else "لا توجد بيانات للعرض."
    parts = [record.get("issnadaooual"), record.get("hadith"), record.get("issnadmoutabiae")] if record else []
    raw_isnad_matn = DatabaseManager.format_symbols(" ".join(str(p).strip() for p in parts if p and str(p).strip()))
    isnad_matn_sections = (
        "QoullAlahadith", "QoutubHadithArd", "RouatHadithArd",
        "RaouiChaikhArd", "RaouiTilmidArd", "DirassatHadithArd", "AssanidToroq"
    )
    default_show_isnad = (section in isnad_matn_sections) and bool(record)
    initial_hadith_html = raw_isnad_matn if default_show_isnad else (raw_hadith if record else "لا توجد بيانات للعرض.")
    # تحديد الترويسة العلوية حسب نوع الشاشة (تفسير، ملخصات، أو حديث)
    # تحديد الترويسة العلوية حسب نوع الشاشة (ملخصات، تفسير/قرآن، أو حديث)
    if section == "ArdMoulakhassatTabouib":
        header_html = '<div class="w-lg">الكتاب</div><div class="w-lg">الباب</div>'
        inputs_html = f'<div class="w-lg">{qitab}</div><div class="w-lg" style="color:#004d40;">{qoutub}</div>'
    elif section == "ArdTafssir" or is_qouran:
        header_html = '<div class="w-lg">اسم السورة</div><div class="w-lg">رقم الآية</div>'
        inputs_html = f'<div class="w-lg">{qitab}</div><div class="w-lg" style="color:#004d40;">{raqm}</div>'
    else:
        header_html = '<div class="w-lg">كتاب الورود</div><div class="w-sm">رقم الحديث</div><div class="w-sm">حال الإسناد</div><div class="w-sm">حال المتن</div><div class="w-lg">كتب التخريج</div>'
        inputs_html = f'<div class="w-lg">{qitab}</div><div class="w-sm" style="color:#004d40;">{raqm}</div><div class="w-sm" style="background-color:{issnad_bg}; color:{issnad_fg};">{issnad}</div><div class="w-sm" style="background-color:{matn_bg}; color:{matn_fg};">{matn}</div><div class="w-lg">{qoutub}</div>'
    # بناء معاملات التنقل الإضافية
    atraf_tartib = str(extra_params.get("atraf_tartib") or (chahid_id if section == "AtrafArd" and chahid_id > 0 else ""))
    nav_extra = ""
    for k in ("qitab", "bab", "farae", "takhrij_id", "book_id", "active_dirassah", "raoui_link", "ch_raoui", "ch_raouitl", "tl_raoui", "tl_raouich", "active_sourah", "active_book_id", "active_bab_id"):
        if extra_params.get(k):
            nav_extra += f"&{k}={quote(str(extra_params[k]))}"
    if atraf_tartib:
        nav_extra += f"&atraf_tartib={quote(atraf_tartib)}"

    effective_chahid = chahid_id if chahid_id > 0 else int(extra_params.get("chahid") or 0)
    if effective_chahid > 0:
        nav_extra += f"&chahid={effective_chahid}&origin={quote(origin)}&back_idx={back_idx}"

    current_url = f"/?section={quote(section)}&idx={current_idx}&search={q_search}{nav_extra}"
    encoded_back = quote(current_url)

    # تحديد أزرار الرجوع والخدمات الإضافية
    back_map = {
        "AtrafArd": f"/?section=atraf&active_chahid={quote(atraf_tartib or str(chahid_id))}",
        "TakhrijHadithArd": f"/?section=ArdQoutubTakhrij&takhrij_id={quote(str(extra_params.get('takhrij_id', '')))}",
        "QoutubHadithArd": f"/?section=ArdQoutubHadith&book_id={quote(str(extra_params.get('book_id', '')))}",
        "DirassatHadithArd": f"/?section=dirassatarqam&active_dirassah={quote(str(extra_params.get('active_dirassah', '')))}",
        "RouatHadithArd": f"/?section=rouathadith&raoui_link={quote(str(extra_params.get('raoui_link', '')))}",
        "RaouiChaikhArd": f"/?section=rouathadith&raoui_link={quote(str(extra_params.get('raoui_link', '')))}&ch_raoui={quote(str(extra_params.get('ch_raoui', '')))}",
        "RaouiTilmidArd": f"/?section=rouathadith&raoui_link={quote(str(extra_params.get('raoui_link', '')))}&tl_raoui={quote(str(extra_params.get('tl_raoui', '')))}",
        "ArdTafssir": "/?section=tafssir",
        "ArdMoulakhassatTabouib": f"/?section=moulakhassattabouib&active_book_id={quote(str(extra_params.get('active_book_id', '0')))}&active_bab_id={quote(str(extra_params.get('active_bab_id', '0')))}",
        "QoutubAlhadithArd": f"/?section=Maouadiae&qitab={quote(str(extra_params.get('qitab', '')))}&bab={quote(str(extra_params.get('bab', '')))}&farae={quote(str(extra_params.get('farae', '')))}",
    }
    is_sub_chahid = section in ("Jamiaematn", "AssanidToroq", "Chaouahid")
    extra_btns = ""
    atraf_query = f"&atraf_tartib={quote(atraf_tartib)}" if atraf_tartib else ""

    if section in ("search", "AtrafArd"):
        chahid_btns = ""
        if rec_chahid > 0:
            has_jamiae, has_chaouahid = DatabaseManager().get_chahid_availability(rec_chahid)
            jamiae_btn = (
                f'<a href="/?section=Jamiaematn&idx=0&chahid={rec_chahid}&origin={quote(section)}&back_idx={current_idx}&search={q_search}{atraf_query}" class="service-btn">جامع المتن</a>'
                if has_jamiae else
                '<button class="service-btn" disabled style="opacity:0.45; cursor:not-allowed;">جامع المتن</button>'
            )
            chaouahid_btn = (
                f'<a href="/?section=Chaouahid&idx=0&chahid={rec_chahid}&origin={quote(section)}&back_idx={current_idx}&search={q_search}{atraf_query}" class="service-btn">الشواهد</a>'
                if has_chaouahid else
                '<button class="service-btn" disabled style="opacity:0.45; cursor:not-allowed;">الشواهد</button>'
            )
            chahid_btns = f"""
            {jamiae_btn}
            <a href="/?section=AssanidToroq&idx=0&chahid={rec_chahid}&origin={quote(section)}&back_idx={current_idx}&search={q_search}{atraf_query}" class="service-btn">كل الطرق</a>
            {chaouahid_btn}"""
        back_atraf = f'<a href="{back_map["AtrafArd"]}" class="service-btn" style="background-color:#00007b;">رجوع</a>' if section == "AtrafArd" else ""
        extra_btns = chahid_btns + back_atraf
       
    elif is_sub_chahid:
        back_sub_url = f"/?section={quote(origin)}&idx={back_idx}&search={q_search}"
        if origin == "AtrafArd" and atraf_tartib:
            back_sub_url += f"&chahid={quote(atraf_tartib)}&atraf_tartib={quote(atraf_tartib)}"
        extra_btns = f'<a href="{back_sub_url}" class="service-btn" style="background-color:#00007b;">رجوع</a>'
    
    elif section == "ArdMaoudouaeAlhadith":
        orig_chahid = effective_chahid if effective_chahid > 0 else rec_chahid
        raw_return = extra_params.get("return_to") or (f"/?section={origin}&idx={back_idx}&search={q_search}" + (f"&chahid={quote(atraf_tartib)}&atraf_tartib={quote(atraf_tartib)}" if origin == "AtrafArd" and atraf_tartib else ""))
        enc_return = quote(raw_return)
        extra_btns = f'<a href="/topics?chahid={orig_chahid}&origin={quote(origin)}&back_idx={back_idx}&search={q_search}{atraf_query}&back={enc_return}" class="service-btn" style="background-color:#00007b;">رجوع</a>'
    elif section == "QoullAlahadith":
        extra_btns = '<a href="/?section=home" class="service-btn hide-on-phone" style="background-color:#00007b;">رجوع</a>'
    
    
    elif section in back_map:
        extra_btns = f'<a href="{back_map[section]}" class="service-btn" style="background-color:#00007b;">رجوع</a>'
    # أزرار الخدمات الأساسية
    is_text_only = section in ("ArdTafssir", "ArdMoulakhassatTabouib")
    no_topic_sections = (
        "ArdMaoudouaeAlhadith", "QoutubAlhadithArd",
        "TakhrijHadithArd", "QoutubHadithArd", "DirassatHadithArd",
        "RouatHadithArd", "RaouiChaikhArd", "RaouiTilmidArd"
    )
    if is_text_only:
        middle_btns = ""
    else:
        sharh_btn = f'<a href="/sharh?tartib={tartib}&back={encoded_back}" class="service-btn">شرح</a>' if has_sharh else '<button class="service-btn" disabled style="opacity:0.45; cursor:not-allowed;">شرح</button>'
        show_isnad_btn = '<button class="service-btn" id="btnIsnad" onclick="toggleIsnad()">إظهار الإسناد</button>' if not is_qouran else '<button class="service-btn" id="btnIsnad" disabled style="opacity:0.45; cursor:not-allowed;">إظهار الإسناد</button>'
        isnad_btn = f'<a href="/isnad?tartib={tartib}&back={encoded_back}" class="service-btn" style="background-color:#00796b;">إسناد الحديث</a>' if not is_qouran else '<button class="service-btn" disabled style="opacity:0.45; cursor:not-allowed;">إسناد الحديث</button>'
        topic_btn = f'<a href="/topics?chahid={rec_chahid}&origin={quote(section)}&back_idx={current_idx}&search={q_search}{atraf_query}&back={encoded_back}" class="service-btn">موضوع الحديث</a>' if (rec_chahid > 0 and not is_sub_chahid and section not in no_topic_sections) else ""
         
        middle_btns = f'{show_isnad_btn}<button class="service-btn" onclick="copyHadith()">نسخ</button>{sharh_btn}{isnad_btn}{topic_btn}'

    sidebar_html = "" if section in rouat_split_sections else get_sidebar_html(section, search_kw)
    prev_idx = max(0, current_idx - 1)
    next_idx = min(max(0, total_records - 1), current_idx + 1)
    last_idx = max(0, total_records - 1)
    panel_bg = "#e0f2f1" if is_sub_chahid else "#ffffff"
    copy_only_btn = '<button class="service-btn" onclick="copyHadith()">نسخ</button>' if is_text_only else ""
    if section in rouat_split_sections and record:
        r_rows = ""
        for r in record.get("qoull_rouat", []):
            r_clean = {k.lower(): v for k, v in r.items()}
            r_name = html.escape(str(r_clean.get("raouitext") or "---"))
            r_id = int(r_clean.get("raoui") or 0)
            routba = int(r_clean.get("routba") or 0)
            taadil = html.escape(str(r_clean.get("taadil") or ""))
            bg, fg = ROUTBA_COLORS.get(routba, ("#f5f5f5", "#333333"))
            r_rows += f'<div onclick="openRaouiTakhrij({r_id}, \'{quote(r_name)}\')" style="display:flex; background:#fff; border:1px solid #b2dfdb; border-right:4px solid #00796b; padding:5px; margin:4px 0; border-radius:4px; align-items:center; font-weight:bold; cursor:pointer;"><div class="raoui-name-scroll" style="width:60%; color:#1b5e20; padding-right:6px;">{r_name}</div><div style="width:40%; text-align:center; min-width:0;"><span class="raoui-taadil-scroll" style="display:inline-block; width:90%; padding:3px 6px; background:{bg}; color:{fg}; border-radius:4px; font-size:0.8rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; vertical-align:middle;">{taadil}</span></div></div>'

        main_content_html = f"""
        <div style="display:flex; flex:1; gap:10px; min-height:0; margin-bottom:8px;">
            <div class="hadith-panel" id="hadithBox" style="flex:1; margin-bottom:0;">{initial_hadith_html}</div>
            <div style="flex:1; background:#fafafa; border:2px solid #004d40; border-radius:6px; padding:8px; overflow-y:auto;">
                <div style="background:#00695c; color:#fff; padding:6px; font-weight:bold; text-align:center; border-radius:4px 4px 0 0;">قائمة الرواة</div>
                <div style="display:flex; background:#e0f2f1; padding:5px; font-weight:bold; color:#004d40; font-size:0.85rem;">
                    <div style="width:60%; padding-right:6px;">اسم الراوي</div>
                    <div style="width:40%; text-align:center;">الجرح والتعديل</div>
                </div>
                <div style="padding:4px;">{r_rows or '<p style="text-align:center;color:#777;">لا توجد بيانات للرواة.</p>'}</div>
            </div>
        </div>"""
    else:
        main_content_html = f'<div class="hadith-panel" id="hadithBox">{initial_hadith_html}</div>'

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</title>
<style>
    body {{ font-family: "Arial", "Traditional Arabic", sans-serif; background-color: #f4fdfb; margin: 0; padding: 6px 12px; height: 100vh; display: flex; flex-direction: column; box-sizing: border-box; overflow: hidden; }}
    .main-title {{ text-align: center; color: #0000FF; font-size: 1.2rem; font-weight: bold; margin-bottom: 6px; padding: 6px; background-color: #e0f2f1; border-radius: 6px; border: 1px solid #b2dfdb; flex-shrink: 0; }}
    .main-container {{ display: flex; flex: 1; gap: 10px; min-height: 0; }}
    .sidebar {{ background-color: #e0f2f1; padding: 4px; border-radius: 8px; width: 105px; display: flex; flex-direction: column; gap: 3px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); flex-shrink: 0; overflow-y: auto; }}
    .search-box {{ width: 100%; padding: 5px; border: 2px solid #004d40; border-radius: 5px; font-size: 0.85rem; box-sizing: border-box; }}
    .menu-btn {{ background-color: #00897b; color: white; border: none; padding: 4px 3px; font-size: 0.8rem; font-weight: bold; border-radius: 5px; cursor: pointer; text-align: center; text-decoration: none; display: block; }}
    .menu-btn:hover {{ background-color: #004d40; }}
    .active-yellow {{ background-color: #ffeb3b !important; color: #000 !important; border: 1px solid #fbc02d; }}
    .display-area {{ flex: 1; background-color: #fff; padding: 10px 14px; border-radius: 8px; box-shadow: 0 3px 8px rgba(0,0,0,0.06); display: flex; flex-direction: column; min-width: 0; }}
    .header-bar {{ display: flex; background-color: #e0f2f1; border: 1px solid #e0d468; border-radius: 4px 4px 0 0; font-weight: bold; color: #0000FF; padding: 4px 0; font-size: 0.9rem; }}
    .inputs-row {{ display: flex; background-color: #fff; border: 1px solid #ccc; border-top: none; border-radius: 0 0 4px 4px; font-weight: bold; padding: 4px 0; margin-bottom: 8px; align-items: center; }}
    .w-lg {{ flex: 2; min-width: 0; text-align: center; padding: 2px 6px; white-space: nowrap; overflow-x: auto; overflow-y: hidden; }}
    .w-sm {{ width: 90px; text-align: center; flex-shrink: 0; padding: 2px; border-radius: 3px; }}
    .hadith-panel {{ background-color: {panel_bg}; border: 2px solid #00796b; border-radius: 6px; padding: 12px 16px; margin-bottom: 8px; flex: 1; overflow-y: auto; font-family: "Traditional Arabic", "Amiri", serif; font-size: 24px !important; font-weight: bold; line-height: 1.65; color: #000; text-align: justify; }}
    .nav-bar {{ display: flex; justify-content: center; align-items: center; gap: 6px; margin-bottom: 6px; }}
    .nav-btn {{ background-color: #00796b; color: white; text-decoration: none; padding: 4px 12px; border-radius: 4px; font-weight: bold; font-size: 0.9rem; }}
    .services-block {{ background-color: #f5f5f5; padding: 6px; border-radius: 6px; border: 1px solid #e0e0e0; }}
    .services-row {{ display: flex; gap: 4px; margin-bottom: 6px; }}
    .service-btn {{ flex: 1; background-color: #00897b; color: white; border: none; padding: 6px 4px; font-weight: bold; font-size: 0.80rem; border-radius: 4px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; text-decoration: none; }}
    .service-btn:hover {{ background-color: #00695c; }}
    .export-panel {{ display: flex; align-items: center; justify-content: center; gap: 6px; background-color: #e0f2f1; border: 1px solid #b2dfdb; border-radius: 4px; padding: 4px; }}
    .modal-overlay {{ display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); justify-content: center; align-items: center; z-index: 999; }}
    .modal-box {{ background: white; width: 80%; max-width: 850px; height: 75vh; border-radius: 8px; border-top: 6px solid #e65100; display: flex; flex-direction: column; padding: 15px; }}
    .modal-body {{ flex: 1; overflow-y: auto; font-family: "Traditional Arabic", serif; font-size: 1.6rem; font-weight: bold; line-height: 1.8; text-align: justify; padding: 10px; border: 1px solid #eee; margin: 10px 0; }}
    .raoui-name-scroll, .taadil-scroll {{
        display: inline-block;
        max-width: 100%;
        box-sizing: border-box;
        white-space: nowrap;
        overflow-x: auto;
        overflow-y: hidden;
        text-overflow: clip;
        vertical-align: middle;
    }}
    .raoui-name-scroll::-webkit-scrollbar, .taadil-scroll::-webkit-scrollbar {{
        display: none;
    }}
</style>
</head>
<body>
<div class="main-title">تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</div>
<div class="main-container">
    {sidebar_html}
    <div class="display-area">
        <div class="header-bar">{header_html}</div>
        <div class="inputs-row">{inputs_html}</div>
        {main_content_html}
        <div class="nav-bar">
            <a href="/?section={section}&idx=0&search={q_search}{nav_extra}" class="nav-btn">|&lt;</a>
            <a href="/?section={section}&idx={prev_idx}&search={q_search}{nav_extra}" class="nav-btn">&lt;</a>
            <div style="background:#e0f2f1; padding:3px 10px; border-radius:4px; border:1px solid #b2dfdb; font-weight:bold; color:#004d40;">
                <span>{current_idx + 1 if total_records > 0 else 0} / {total_records}</span>
                &nbsp;|&nbsp; {'الذهاب لحديث:' if section == 'QoutubHadithArd' else 'الذهاب لصفحة:'}
                <input type="number" id="jumpInput" min="1" max="{total_records}" style="width:55px; text-align:center;">
                <button onclick="jumpPage()" style="background:#00796b; color:white; border:none; padding:2px 8px; border-radius:3px; cursor:pointer; font-weight:bold;">اذهب</button>
            </div>
            <a href="/?section={section}&idx={next_idx}&search={q_search}{nav_extra}" class="nav-btn">&gt;</a>
            <a href="/?section={section}&idx={last_idx}&search={q_search}{nav_extra}" class="nav-btn">&gt;|</a>
        </div>
        <div class="services-block">
            <div class="services-row">
                <button class="service-btn" id="btnShakl" onclick="toggleShakl()">إزالة الشكل</button>
                {copy_only_btn}{middle_btns}{extra_btns}
            </div>
            <div class="export-panel">
                <span style="font-weight:bold; color:#004d40; font-size:0.85rem;">نقل إلى ملف:</span>
                <input type="number" id="expStart" placeholder="من رقم" style="width:65px; text-align:center;">
                <input type="number" id="expEnd" placeholder="إلى رقم" style="width:65px; text-align:center;">
                <select id="expType" style="font-weight:bold;"><option value="word">ملف Word</option><option value="pdf">ملف PDF</option></select>
                <button onclick="exportData()" class="service-btn" style="max-width:100px; background-color:#004d40;">تصدير</button>
            </div>
        </div>
    </div>
</div>
<iframe id="printFrame" style="display:none;"></iframe>
<div class="modal-overlay" id="takhrijModal">
    <div class="modal-box" style="border-top: 6px solid #1b5e20; height: auto; max-height: 80vh;">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; border-bottom:1px solid #ddd; padding-bottom:8px;">
            <strong id="takhrijTitle" style="color:#1b5e20; font-size:1.1rem; flex:1; text-align:right;">كتب التخريج</strong>
            <button type="button" onclick="document.getElementById('takhrijModal').style.display='none'" style="background:#d32f2f; color:#fff; border:none; padding:6px 16px; border-radius:4px; cursor:pointer; font-weight:bold; flex-shrink:0;">إغلاق</button>
        </div>
        <div class="modal-body" id="takhrijBody" style="font-family:'Arial', sans-serif; font-size:1rem;"></div>
    </div>
</div>
<script>
    const origMatnHTML = {repr(raw_hadith)};
    const origIsnadHTML = {repr(raw_isnad_matn)};
    let isIsnadShown = {'true' if default_show_isnad else 'false'}, isShaklRemoved = false;

    function renderBox() {{
        let content = isIsnadShown ? origIsnadHTML : origMatnHTML;
        if (isShaklRemoved) content = content.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g, '');
        document.getElementById('hadithBox').innerHTML = content;
    }}
    function toggleIsnad() {{ isIsnadShown = !isIsnadShown; document.getElementById('btnIsnad').innerText = isIsnadShown ? 'إظهار المتن' : 'إظهار الإسناد'; renderBox(); }}
    function toggleShakl() {{ isShaklRemoved = !isShaklRemoved; document.getElementById('btnShakl').innerText = isShaklRemoved ? 'تشكيل النص' : 'إزالة الشكل'; renderBox(); }}
    function copyHadith() {{
        const box = document.getElementById('hadithBox');
        const styledHTML = `<div dir="rtl" style="font-family:'Traditional Arabic', 'Amiri', serif; font-size:18pt; font-weight:bold; text-align:justify; direction:rtl;">${{box.innerHTML}}</div>`;
        if (navigator.clipboard && window.ClipboardItem) {{
            const htmlBlob = new Blob([styledHTML], {{ type: 'text/html' }});
            const textBlob = new Blob([box.innerText], {{ type: 'text/plain' }});
            navigator.clipboard.write([
                new ClipboardItem({{ 'text/html': htmlBlob, 'text/plain': textBlob }})
            ]).then(() => {{
                alert('تم نسخ النص بنجاح.');
            }}).catch(() => {{
                fallbackCopy(box);
            }});
        }} else {{
            fallbackCopy(box);
        }}
    }}
    function jumpPage() {{
    const val = document.getElementById('jumpInput').value.trim();
    if (!val) return;
    if ("{section}" === "QoutubHadithArd") {{
        fetch(`/api/find_hadith_raqm?book_id={quote(str(extra_params.get('book_id', '')))}&raqm=${{encodeURIComponent(val)}}`)
            .then(r => r.json())
            .then(res => {{
                if (res.idx >= 0) {{
                    window.location.href = `/?section={section}&idx=${{res.idx}}&search={q_search}{nav_extra}`;
                }} else {{
                    alert('رقم الحديث غير موجود في هذا الكتاب.');
                }}
            }});
        return;
    }}
    const num = parseInt(val);
    if (num >= 1 && num <= {total_records}) window.location.href = `/?section={section}&idx=${{num - 1}}&search={q_search}{nav_extra}`;
    else alert('أدخل رقماً صحيحاً بين 1 و {total_records}');
    }}
    function exportData() {{
        let s = document.getElementById('expStart').value;
        let e = document.getElementById('expEnd').value;
        let type = document.getElementById('expType').value;
        if (!s || !e) {{
            if ({total_records} <= 10) {{ s = 1; e = {total_records}; }}
            else {{ alert('أدخل رقم البداية والنهاية.'); return; }}
        }}
        let fileName = prompt('أدخل اسم الملف المراد تصديره:', 'البيانات_المصدرة');
        if (fileName === null) return;
        fileName = fileName.trim() || 'البيانات_المصدرة';
        const url = `/export?section={section}&start=${{s}}&end=${{e}}&type=${{type}}&filename=${{encodeURIComponent(fileName)}}&search={q_search}{nav_extra}`;
        if (type === 'word') {{
            window.location.href = url;
        }} else {{
            document.getElementById('printFrame').src = url;
        }}
    }}

    function openRaouiTakhrij(id, name) {{
        document.getElementById('takhrijTitle').innerText = 'كتب التخريج للراوي: ' + decodeURIComponent(name);
        document.getElementById('takhrijModal').style.display = 'flex';
        fetch('/api/raoui_takhrij?raoui_id=' + id).then(r => r.json()).then(rows => {{
            if (!rows.length) {{ document.getElementById('takhrijBody').innerHTML = '<p>لا توجد سجلات.</p>'; return; }}
            let h = '<table style="width:100%;border-collapse:collapse;margin-top:10px;"><tr><th style="background:#1b5e20;color:#fff;padding:8px;text-align:right;">كتاب التخريج</th><th style="background:#1b5e20;color:#fff;padding:8px;text-align:right;">عدد الورود</th></tr>';
            rows.forEach(x => {{ h += `<tr><td style="padding:8px;border-bottom:1px solid #ddd;font-weight:bold;">${{x.qitabtakhrij||'---'}}</td><td style="padding:8px;border-bottom:1px solid #ddd;font-weight:bold;color:#b71c1c;">${{x.adadouroud||0}}</td></tr>`; }});
            document.getElementById('takhrijBody').innerHTML = h + '</table>';
        }});
    }}

</script>
</body>
</html>"""
def render_isnad_page(record, asanid_list, tartib, view_mode, back_url):
    is_rouat = (view_mode == "rouat")
    qitab = html.escape(str(record.get("qitabtakhrij") or "---")) if record else "---"
    raqm = html.escape(str(record.get("raqmtakhrij") or "---")) if record else "---"
    issnad = html.escape(str(record.get("issnadrouat") or record.get("issnad") or "---")) if record else "---"
    matn = html.escape(str(record.get("matn") or "---")) if record else "---"
    qoutub = html.escape(str(record.get("qoutubtakhrij") or "---")) if record else "---"

    issnad_num = int(record.get("raqmissnadrouat") or record.get("raqmissnad") or 0) if record else 0
    matn_num = int(record.get("raqmmatn") or 0) if record else 0
    issnad_bg = COLOR_MAPPING.get(issnad_num, "#d4edda")
    matn_bg = COLOR_MAPPING.get(matn_num, "#d4edda")
    issnad_fg = "#ffffff" if issnad_num == 12 else "#333333"
    matn_fg = "#ffffff" if matn_num == 12 else "#333333"

    parts = [record.get("issnadaooual"), record.get("hadith"), record.get("issnadmoutabiae")] if record else []
    full_hadith = DatabaseManager.format_symbols(" ".join(str(p).strip() for p in parts if p and str(p).strip())) or "لا توجد بيانات."

    cards_html = ""
    for idx, item in enumerate(asanid_list):
        title = html.escape(str(item.get("issnad_title") or ""))
        r_num = int(item.get("raqmissnad") or 0)
        badge_bg = COLOR_MAPPING.get(r_num, "#e0f2f1")
        badge_fg = "#ffffff" if r_num == 12 else "#1b262c"

        if is_rouat:
            header_inner = f'<span style="font-size:1rem;">{title}</span>'
            cols_header = '<div style="width:45%; text-align:center;">تعبير الراوي</div><div style="width:55%; padding-right:10px;">اسم الراوي</div>'
        else:
            header_inner = f'<span>الإسناد: {idx + 1}</span><span style="background:{badge_bg}; color:{badge_fg}; padding:2px 10px; border-radius:4px;">{title}</span>'
            cols_header = '<div style="width:60%; padding-right:6px;">اسم الراوي</div><div style="width:40%; text-align:center;">الجرح والتعديل</div>'

        rows_html = ""
        for r in item.get("rouat", []):
            r_clean = {k.lower(): v for k, v in r.items()}
            r_name = html.escape(str(r_clean.get("raouitext") or "---"))
            r_id = int(r_clean.get("raoui") or 0)
            if is_rouat:
                taabir = html.escape(str(r_clean.get("raouitaabir") or "---"))
                rows_html += f'<div onclick="openRaouiTakhrij({r_id}, \'{quote(r_name)}\')" class="raoui-row"><div style="width:45%; text-align:center; min-width:0;"><span class="raoui-taadil-scroll" style="display:inline-block; width:90%; padding:3px 6px; background:#e8eaf6; color:#1a237e; border-radius:4px; font-size:0.85rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; vertical-align:middle;">{taabir}</span></div><div class="raoui-name-scroll" style="width:55%; color:#1b5e20; padding-right:10px;">{r_name}</div></div>'
            else:
                routba = int(r_clean.get("routba") or 0)
                taadil = html.escape(str(r_clean.get("taadil") or ""))
                bg, fg = ROUTBA_COLORS.get(routba, ("#f5f5f5", "#333333"))
                rows_html += f'<div onclick="openRaouiTakhrij({r_id}, \'{quote(r_name)}\')" class="raoui-row"><div class="raoui-name-scroll" style="width:60%; color:#1b5e20; padding-right:6px;">{r_name}</div><div style="width:40%; text-align:center; min-width:0;"><span class="raoui-taadil-scroll" style="display:inline-block; width:90%; padding:3px 6px; background:{bg}; color:{fg}; border-radius:4px; font-size:0.8rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; vertical-align:middle;">{taadil}</span></div></div>'

        cards_html += f'<div class="isnad-card"><div class="isnad-card-head" style="justify-content:{"center" if is_rouat else "space-between"};">{header_inner}</div><div class="isnad-cols">{cols_header}</div><div style="padding:5px;">{rows_html or "<p style=text-align:center;color:#777;>لا توجد بيانات.</p>"}</div></div>'

    enc_back = quote(back_url)
    if is_rouat:
        bottom_btns = f'<a href="/isnad?tartib={tartib}&mode=asanid&back={enc_back}" class="service-btn" style="text-decoration:none; background:#00007b; max-width:180px;">رجوع</a>'
    else:
        bottom_btns = f'<button onclick="openRiouayat({tartib})" class="service-btn" style="background:#9900CC; max-width:160px;">الروايات</button><a href="/isnad?tartib={tartib}&mode=rouat&back={enc_back}" class="service-btn" style="text-decoration:none; background:#9900CC; max-width:220px;">الرواة وتعابيرهم</a><a href="{html.escape(back_url)}" class="service-btn" style="text-decoration:none; background:#00007b; max-width:160px;">رجوع</a>'

    border_col = "#283593" if is_rouat else "#004d40"
    head_bg = "#283593" if is_rouat else "#00695c"

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="UTF-8"><title>إسناد الحديث</title>
<style>
    body {{ font-family:"Arial",sans-serif; background:#f4fdfb; margin:0; padding:6px 12px; height:100vh; display:flex; flex-direction:column; box-sizing:border-box; overflow:hidden; }}
    .main-title {{ text-align:center; color:#0000FF; font-size:1.15rem; font-weight:bold; margin-bottom:6px; padding:6px; background:#e0f2f1; border-radius:6px; }}
    .header-bar {{ display:flex; background:#e0f2f1; border:1px solid #e0d468; font-weight:bold; color:#0000FF; padding:4px 0; }}
    .inputs-row {{ display:flex; background:#fff; border:1px solid #ccc; font-weight:bold; padding:4px 0; margin-bottom:8px; align-items:center; }}
    .w-lg {{ flex:2; min-width:0; text-align:center; padding:2px 6px; white-space:nowrap; overflow-x:auto; overflow-y:hidden; }}
    .w-sm {{ width:90px; text-align:center; flex-shrink:0; padding:2px; border-radius:3px; }}
    .split-wrap {{ display:flex; flex:1; gap:10px; min-height:0; margin-bottom:8px; }}
    .right-pane {{ flex:1; background:#ECECEC; border:2px solid {border_col}; border-radius:6px; padding:12px 16px; overflow-y:auto; font-family:"Traditional Arabic", "Amiri", serif; font-size:24px !important; font-weight:bold; line-height:1.65; text-align:justify; }}    
    .left-pane {{ flex:1; background:#fafafa; border:2px solid {border_col}; border-radius:6px; padding:10px; overflow-y:auto; }}
    .isnad-card {{ background:#fff; border:1px solid {border_col}; border-radius:6px; margin-bottom:16px; overflow:hidden; }}
    .isnad-card-head {{ background:{head_bg}; color:#fff; padding:6px 12px; font-weight:bold; display:flex; align-items:center; }}
    .isnad-cols {{ display:flex; background:#e0f2f1; padding:5px; font-weight:bold; color:#004d40; font-size:0.85rem; }}
    .raoui-row {{ display:flex; background:#fff; border:1px solid #b2dfdb; border-right:4px solid #00796b; padding:5px; margin:4px 0; border-radius:4px; align-items:center; font-weight:bold; cursor:pointer; }}
    .bottom-bar {{ display:flex; justify-content:center; gap:12px; background:#f5f5f5; padding:8px; border-radius:6px; }}
    .service-btn {{ flex:1; color:#fff; border:none; padding:7px 12px; font-weight:bold; border-radius:4px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; }}
    .modal-overlay {{ display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.6); justify-content:center; align-items:center; z-index:999; }}
    .modal-box {{ background:#fff; width:85%; max-width:750px; max-height:80vh; border-radius:8px; border-top:6px solid #1b5e20; display:flex; flex-direction:column; padding:15px; }}
    table {{ width:100%; border-collapse:collapse; margin-top:10px; }}
    th {{ background:#1b5e20; color:#fff; padding:8px; text-align:right; }}
    td {{ padding:8px; border-bottom:1px solid #ddd; font-weight:bold; }}
    .raoui-name-scroll, .taadil-scroll {{
        display: inline-block;
        max-width: 100%;
        box-sizing: border-box;
        white-space: nowrap;
        overflow-x: auto;
        overflow-y: hidden;
        text-overflow: clip;
        vertical-align: middle;
    }}
    .raoui-name-scroll::-webkit-scrollbar, .taadil-scroll::-webkit-scrollbar {{
        display: none;
    }}
</style></head>
<body>
<div class="main-title">تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</div>
<div class="header-bar"><div class="w-lg">كتاب الورود</div><div class="w-sm">رقم الحديث</div><div class="w-sm">حال الإسناد</div><div class="w-sm">حال المتن</div><div class="w-lg">كتب التخريج</div></div>
<div class="inputs-row"><div class="w-lg">{qitab}</div><div class="w-sm">{raqm}</div><div class="w-sm" style="background:{issnad_bg};color:{issnad_fg};">{issnad}</div><div class="w-sm" style="background:{matn_bg};color:{matn_fg};">{matn}</div><div class="w-lg">{qoutub}</div></div>
<div class="split-wrap"><div class="right-pane">{full_hadith}</div><div class="left-pane">{cards_html or '<p style="text-align:center;color:#777;">لا توجد أسانيد.</p>'}</div></div>
<div class="bottom-bar">{bottom_btns}</div>
<div class="modal-overlay" id="takhrijModal">
    <div class="modal-box" id="takhrijBox">
        <div id="takhrijHeader" style="display:flex; justify-content:space-between; align-items:center; cursor:move; user-select:none; padding-bottom:8px; border-bottom:1px solid #ddd;">
            <strong id="takhrijTitle" style="color:#1b5e20;">كتب التخريج</strong>
            <button type="button" onclick="document.getElementById('takhrijModal').style.display='none'" style="background:#d32f2f; color:#fff; border:none; padding:4px 12px; border-radius:4px; cursor:pointer; font-weight:bold;">إغلاق</button>
        </div>
        <div style="overflow-y:auto; flex:1;" id="takhrijBody"></div>
    </div>
</div>

<div class="modal-overlay" id="riouayatModal">
    <div class="modal-box" id="riouayatBox" style="border-top-color:#283593;">
        <div id="riouayatHeader" style="display:flex; justify-content:space-between; align-items:center; cursor:move; user-select:none; padding-bottom:8px; border-bottom:1px solid #ddd;">
            <strong style="color:#283593;">كتب تخريج الروايات</strong>
            <button type="button" onclick="document.getElementById('riouayatModal').style.display='none'" style="background:#d32f2f; color:#fff; border:none; padding:4px 12px; border-radius:4px; cursor:pointer; font-weight:bold;">إغلاق</button>
        </div>
        <div style="overflow-y:auto; flex:1;" id="riouayatBody"></div>
    </div>
</div>
<script>
function makeDraggable(boxId, handleId) {{
    const box = document.getElementById(boxId);
    const handle = document.getElementById(handleId);
    if (!box || !handle) return;

    let isDragging = false, startX = 0, startY = 0, origLeft = 0, origTop = 0;

    handle.addEventListener('mousedown', function(e) {{
        if (e.target.tagName === 'BUTTON') return;
        isDragging = true;
        const rect = box.getBoundingClientRect();
        box.style.position = 'fixed';
        box.style.margin = '0';
        box.style.left = rect.left + 'px';
        box.style.top = rect.top + 'px';
        box.style.width = rect.width + 'px';
        startX = e.clientX;
        startY = e.clientY;
        origLeft = rect.left;
        origTop = rect.top;
        e.preventDefault();
    }});

    document.addEventListener('mousemove', function(e) {{
        if (!isDragging) return;
        box.style.left = (origLeft + (e.clientX - startX)) + 'px';
        box.style.top = (origTop + (e.clientY - startY)) + 'px';
    }});

    document.addEventListener('mouseup', function() {{
        isDragging = false;
    }});
}}

function resetModalPosition(boxId) {{
    const box = document.getElementById(boxId);
    if (!box) return;
    box.style.position = '';
    box.style.left = '';
    box.style.top = '';
    box.style.width = '';
    box.style.margin = '';
}}

makeDraggable('takhrijBox', 'takhrijHeader');
makeDraggable('riouayatBox', 'riouayatHeader');

function openRaouiTakhrij(id, name) {{
    resetModalPosition('takhrijBox');
    document.getElementById('takhrijTitle').innerText = 'كتب التخريج للراوي: ' + decodeURIComponent(name);
    document.getElementById('takhrijModal').style.display = 'flex';
    fetch('/api/raoui_takhrij?raoui_id=' + id).then(r => r.json()).then(rows => {{
        if (!rows.length) {{ document.getElementById('takhrijBody').innerHTML = '<p>لا توجد سجلات.</p>'; return; }}
        let h = '<table><tr><th>كتاب التخريج</th><th>عدد الورود</th></tr>';
        rows.forEach(x => {{ h += `<tr><td>${{x.qitabtakhrij||'---'}}</td><td style="color:#b71c1c;">${{x.adadouroud||0}}</td></tr>`; }});
        document.getElementById('takhrijBody').innerHTML = h + '</table>';
    }});
}}

function openRiouayat(t) {{
    resetModalPosition('riouayatBox');
    document.getElementById('riouayatModal').style.display = 'flex';
    fetch('/api/riouayat?tartib=' + t).then(r => r.json()).then(rows => {{
        if (!rows.length) {{ document.getElementById('riouayatBody').innerHTML = '<p>لا توجد بيانات.</p>'; return; }}
        let h = '<table><tr style="background:#283593;"><th>التلميذ</th><th>الشيخ</th><th>كتب تخريج الرواية</th><th>عدد الورود</th></tr>';
        rows.forEach(x => {{ h += `<tr><td>${{x.raouitltext}}</td><td>${{x.raouichtext}}</td><td>${{x.qoutoubtakhrij}}</td><td style="color:#b71c1c;">${{x.adadouroud}}</td></tr>`; }});
        document.getElementById('riouayatBody').innerHTML = h + '</table>';
    }});
}}
</script>

</body></html>"""

def render_topics_page(topics, chahid_id, back_url, origin="all", back_idx=0, search_kw="", atraf_tartib=""):
    rows = ""
    for t in topics:
        q_id = quote(str(t.get("qitab") or ""))
        b_id = quote(str(t.get("bab") or ""))
        f_id = quote(str(t.get("farae") or ""))
        q_txt = html.escape(str(t.get("qitabtext") or "---"))
        b_txt = html.escape(str(t.get("babtext") or "---"))
        f_txt = html.escape(str(t.get("faraetext") or "---"))
        rows += f'<div class="topic-row" onclick="selectTopicRow(this)" data-qitab="{q_id}" data-bab="{b_id}" data-farae="{f_id}"><div style="width:33.33%;border-left:1px solid #b2dfdb;padding:4px;">{q_txt}</div><div style="width:33.33%;color:#00796b;border-left:1px solid #b2dfdb;padding:4px;">{b_txt}</div><div style="width:33.33%;color:#1b5e20;padding:4px;">{f_txt}</div></div>'

    q_origin = quote(str(origin))
    q_search = quote(str(search_kw))
    q_atraf = quote(str(atraf_tartib))
    q_back = quote(str(back_url))

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="UTF-8"><title>مواضيع الحديث</title>
<style>
    body {{ font-family:"Arial",sans-serif; background:#f4fdfb; margin:0; padding:10px 16px; height:100vh; display:flex; flex-direction:column; box-sizing:border-box; }}
    .main-title {{ text-align:center; color:#0000FF; font-size:1.2rem; font-weight:bold; margin-bottom:8px; padding:8px; background:#e0f2f1; border-radius:6px; }}
    .box-wrap {{ flex:1; background:#fff; border:2px solid #00796b; border-radius:8px; display:flex; flex-direction:column; padding:10px; min-height:0; }}
    .cols-head {{ display:flex; background:#e0f2f1; padding:8px; font-weight:bold; color:#004d40; text-align:center; }}
    .scroll-area {{ flex:1; overflow-y:auto; }}
    .topic-row {{ display:flex; text-align:center; font-weight:bold; padding:9px 4px; border-bottom:1px solid #e0f2f1; cursor:pointer; }}
    .topic-row.active {{ background:#fff3cd !important; }}
    .footer {{ display:flex; justify-content:center; gap:12px; margin-top:10px; }}
    .btn {{ padding:7px 24px; border-radius:4px; font-weight:bold; border:none; color:#fff; text-decoration:none; }}
</style></head>
<body>
<div class="main-title">مواضيع الحديث</div>
<div class="box-wrap">
    <div class="cols-head"><div style="width:33.33%;">الكتاب</div><div style="width:33.33%;">الباب</div><div style="width:33.33%;">باب فرعي</div></div>
    <div class="scroll-area">{rows or '<p style="text-align:center;padding:25px;">لا توجد مواضيع.</p>'}</div>
</div>
<div class="footer">
    <button id="btnViewTopic" disabled onclick="openSelectedTopic()" class="btn" style="background:#ccc;cursor:not-allowed;">عرض أحاديث الموضوع</button>
    <a href="{html.escape(back_url)}" class="btn" style="background:#00007b;">رجوع</a>
</div>
<script>
let selQ = "", selB = "", selF = "";
function selectTopicRow(el) {{
    document.querySelectorAll('.topic-row').forEach(r => r.classList.remove('active'));
    el.classList.add('active');
    selQ = el.getAttribute('data-qitab');
    selB = el.getAttribute('data-bab');
    selF = el.getAttribute('data-farae');
    const b = document.getElementById('btnViewTopic');
    b.disabled = false; b.style.background = '#00796b'; b.style.cursor = 'pointer';
}}
function openSelectedTopic() {{
    if (selQ) {{
        window.location.href = "/?section=ArdMaoudouaeAlhadith&idx=0&chahid={chahid_id}&origin={q_origin}&back_idx={back_idx}&search={q_search}&atraf_tartib={q_atraf}&return_to={q_back}&qitab=" + selQ + "&bab=" + selB + "&farae=" + selF;
    }}
}}
function makeModalDraggable(modalId) {{
    const overlay = document.getElementById(modalId);
    if (!overlay) return;
    const box = overlay.querySelector('.modal-box');
    const header = overlay.querySelector('.modal-drag-header');
    let isDragging = false, startX = 0, startY = 0, origLeft = 0, origTop = 0;

    header.addEventListener('mousedown', function(e) {{
        if (e.target.tagName === 'BUTTON') return;
        isDragging = true;
        const rect = box.getBoundingClientRect();
        box.style.position = 'fixed';
        box.style.margin = '0';
        box.style.left = rect.left + 'px';
        box.style.top = rect.top + 'px';
        startX = e.clientX;
        startY = e.clientY;
        origLeft = rect.left;
        origTop = rect.top;
    }});

    document.addEventListener('mousemove', function(e) {{
        if (!isDragging) return;
        box.style.left = (origLeft + e.clientX - startX) + 'px';
        box.style.top = (origTop + e.clientY - startY) + 'px';
    }});

    document.addEventListener('mouseup', function() {{
        isDragging = false;
    }});
}}

makeModalDraggable('takhrijModal');
makeModalDraggable('riouayatModal');

</script>
</body></html>"""

def render_sharh_page(record, back_url):
    qitab = html.escape(str(record.get("qitabtakhrij") or "---")) if record else "---"
    raqm = html.escape(str(record.get("raqmtakhrij") or "---")) if record else "---"
    issnad = html.escape(str(record.get("issnad") or "---")) if record else "---"
    matn = html.escape(str(record.get("matn") or "---")) if record else "---"
    qoutub = html.escape(str(record.get("qoutubtakhrij") or "---")) if record else "---"
    tartib = str(record.get("tartib") or record.get("tartibcharh") or 0) if record else "0"

    issnad_num = int(record.get("raqmissnad") or 0) if record else 0
    matn_num = int(record.get("raqmmatn") or 0) if record else 0
    issnad_bg = COLOR_MAPPING.get(issnad_num, "#d4edda")
    matn_bg = COLOR_MAPPING.get(matn_num, "#d4edda")
    issnad_fg = "#ffffff" if issnad_num == 12 else "#333333"
    matn_fg = "#ffffff" if matn_num == 12 else "#333333"

    raw_sharh = DatabaseManager.format_symbols(
        record.get("NassCharh") or record.get("nasscharh") or record.get("charhe") or "لا يوجد شرح مسجل."
    ) if record else "لا يوجد شرح مسجل."

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>&#x200F;تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</title>
<style>
    body {{ font-family: "Arial", "Traditional Arabic", sans-serif; background-color: #f4fdfb; margin: 0; padding: 6px 12px; height: 100vh; display: flex; flex-direction: column; box-sizing: border-box; overflow: hidden; }}
    .main-title {{ text-align: center; color: #0000FF; font-size: 1.2rem; font-weight: bold; margin-bottom: 6px; padding: 6px; background-color: #e0f2f1; border-radius: 6px; border: 1px solid #b2dfdb; flex-shrink: 0; }}
    .display-area {{ flex: 1; background-color: #fff; padding: 10px 14px; border-radius: 8px; box-shadow: 0 3px 8px rgba(0,0,0,0.06); display: flex; flex-direction: column; min-height: 0; }}
    .header-bar {{ display: flex; background-color: #e0f2f1; border: 1px solid #e0d468; border-radius: 4px 4px 0 0; font-weight: bold; color: #0000FF; padding: 4px 0; font-size: 0.9rem; }}
    .inputs-row {{ display: flex; background-color: #fff; border: 1px solid #ccc; border-top: none; border-radius: 0 0 4px 4px; font-weight: bold; padding: 4px 0; margin-bottom: 8px; align-items: center; }}
    .w-lg {{ flex: 2; min-width: 0; text-align: center; padding: 2px 6px; white-space: nowrap; overflow-x: auto; overflow-y: hidden; }}
    .w-sm {{ width: 90px; text-align: center; flex-shrink: 0; padding: 2px; border-radius: 3px; }}
    .sharh-box {{ flex: 1; background-color: #fff8e1; border: 2px solid #e65100; border-right: 6px solid #e65100; border-radius: 6px; padding: 12px 16px; margin-bottom: 8px; overflow-y: auto; font-family: "Traditional Arabic", "Amiri", serif; font-size: 24px !important; font-weight: bold; line-height: 1.65; color: #1b1b1b; text-align: justify; }}
    .services-block {{ background-color: #f5f5f5; padding: 6px; border-radius: 6px; border: 1px solid #e0e0e0; flex-shrink: 0; }}
    .services-row {{ display: flex; gap: 6px; margin-bottom: 6px; }}
    .service-btn {{ flex: 1; background-color: #00897b; color: white; border: none; padding: 6px 8px; font-weight: bold; font-size: 0.85rem; border-radius: 4px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; text-decoration: none; }}
    .service-btn:hover {{ background-color: #00695c; }}
    .export-panel {{ display: flex; align-items: center; justify-content: center; gap: 8px; background-color: #e0f2f1; border: 1px solid #b2dfdb; border-radius: 4px; padding: 4px; }}
</style>
</head>
<body>
<div class="main-title">تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</div>
<div class="display-area">
    <div class="header-bar">
        <div class="w-lg">كتاب الورود</div><div class="w-sm">رقم الحديث</div><div class="w-sm">حال الإسناد</div><div class="w-sm">حال المتن</div><div class="w-lg">كتب التخريج</div>
    </div>
    <div class="inputs-row">
        <div class="w-lg">{qitab}</div><div class="w-sm" style="color:#004d40;">{raqm}</div><div class="w-sm" style="background-color:{issnad_bg}; color:{issnad_fg};">{issnad}</div><div class="w-sm" style="background-color:{matn_bg}; color:{matn_fg};">{matn}</div><div class="w-lg">{qoutub}</div>
    </div>
    <div class="sharh-box" id="sharhBox">{raw_sharh}</div>
    <div class="services-block">
        <div class="services-row">
            <button class="service-btn" id="btnShakl" onclick="toggleShakl()">إزالة الشكل</button>
            <button class="service-btn" onclick="copySharh()">نسخ</button>
            <a href="{html.escape(back_url)}" class="service-btn" style="background-color:#00007b;">رجوع</a>
        </div>
        <div class="export-panel">
            <span style="font-weight:bold; color:#004d40; font-size:0.85rem;">نقل إلى ملف:</span>
            <select id="expType" style="font-weight:bold; padding:2px 8px;">
                <option value="word" selected>ملف Word</option>
                <option value="pdf">ملف PDF</option>
            </select>
            <button onclick="exportSharh()" class="service-btn" style="max-width:110px; background-color:#004d40;">تصدير</button>
        </div>
    </div>
</div>
<iframe id="printFrame" style="display:none;"></iframe>
<script>
    const origSharhHTML = {repr(raw_sharh)};
    let isShaklRemoved = false;

    function toggleShakl() {{
        isShaklRemoved = !isShaklRemoved;
        document.getElementById('btnShakl').innerText = isShaklRemoved ? 'تشكيل النص' : 'إزالة الشكل';
        document.getElementById('sharhBox').innerHTML = isShaklRemoved
            ? origSharhHTML.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g, '')
            : origSharhHTML;
    }}
    function copySharh() {{
        const box = document.getElementById('sharhBox');
        const styledHTML = `<div dir="rtl" style="font-family:'Traditional Arabic', 'Amiri', serif; font-size:18pt; font-weight:bold; text-align:justify; direction:rtl;">${{box.innerHTML}}</div>`;
        if (navigator.clipboard && window.ClipboardItem) {{
            const htmlBlob = new Blob([styledHTML], {{ type: 'text/html' }});
            const textBlob = new Blob([box.innerText], {{ type: 'text/plain' }});
            navigator.clipboard.write([
                new ClipboardItem({{ 'text/html': htmlBlob, 'text/plain': textBlob }})
            ]).then(() => {{
                alert('تم نسخ نص الشرح بنجاح.');
            }}).catch(() => {{
                fallbackCopySharh(box);
            }});
        }} else {{
            fallbackCopySharh(box);
        }}
    }}

    function fallbackCopySharh(el) {{
        const r = document.createRange();
        r.selectNodeContents(el);
        const s = window.getSelection();
        s.removeAllRanges();
        s.addRange(r);
        document.execCommand('copy');
        s.removeAllRanges();
        alert('تم نسخ نص الشرح.');
    }}
    function exportSharh() {{
        const type = document.getElementById('expType').value;
        let fileName = prompt('أدخل اسم ملف الشرح المراد تصديره:', 'الحديث_والشرح');
        if (fileName === null) return;
        fileName = fileName.trim() || 'الحديث_والشرح';
        const url = `/export_sharh?tartib={tartib}&type=${{type}}&filename=${{encodeURIComponent(fileName)}}`;
        if (type === 'word') {{
            window.location.href = url;
        }} else {{
            document.getElementById('printFrame').src = url;
        }}
    }}
</script>
</body>
</html>"""
