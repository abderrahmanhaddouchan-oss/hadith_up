import html
from urllib.parse import quote
from ui_layout import render_page_shell

def render_rouat_view(rouat_list, active_raoui_id="", active_ch_raoui="", active_tl_raoui=""):
    extra_head = """
    <style>
        .wings-container { display:flex; width:100%; flex:1; gap:6px; min-height:0; margin-bottom:8px; }
        .wing-box { width:25%; display:flex; flex-direction:column; background:#fff; border-radius:6px; border:1px solid #b2dfdb; padding:6px; min-height:0; }
        .wing-title { margin:0 0 6px 0; text-align:center; border-bottom:2px solid; padding-bottom:4px; font-size:1.05rem; font-weight:bold; }
        .wing-list { flex:1; overflow-y:auto; border:1px solid #e0e0e0; border-radius:4px; background:#fafafa; }
        .wing-row { cursor:pointer; padding:6px; display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #eee; font-size:14px; font-weight:bold; }
        .wing-row:hover { background:#f1f8e9; }
        .badge-count { font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:2px 6px; border-radius:3px; min-width:28px; text-align:center; }
        .actions-bar { display:flex; gap:8px; background:#f5f5f5; padding:8px; border-radius:6px; border:1px solid #ddd; }
        .act-btn { flex:1; padding:9px 4px; font-weight:bold; font-size:0.9rem; border:none; border-radius:4px; color:#fff; background:#9e9e9e; cursor:not-allowed; }
        .modal-overlay { display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.6); justify-content:center; align-items:center; z-index:999; }
        .modal-box { background:#fff; width:600px; max-width:95%; max-height:85vh; border-radius:8px; border-top:6px solid #004d40; display:flex; flex-direction:column; overflow:hidden; }
        .bayanat-table { width:100%; border-collapse:collapse; margin-top:8px; }
        .bayanat-table td { border:1px solid #b2dfdb; padding:7px 10px; font-weight:bold; }
/* تفعيل التمرير الأفقي لأسماء الرواة والشيوخ والتلاميذ والتعابير فقط */
.wing-list {
    flex: 1;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    min-height: 0;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    background: #fafafa;
}

.wing-box .wing-row span:first-child {
    text-overflow: clip !important;
    white-space: nowrap !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    -webkit-overflow-scrolling: touch !important;
}

.wing-box .wing-row span:first-child::-webkit-scrollbar {
    display: none;
}
    </style>
    """

    rouat_items = []
    for r in rouat_list:
        r_id = int(r.get("raoui") or 0)
        r_txt = str(r.get("raouitext") or "")
        r_cnt = int(r.get("adadouroud") or 0)
        safe_txt = html.escape(r_txt)
        rouat_items.append(f"""
        <li class="local-li-item" data-name="{safe_txt.lower()}" style="list-style:none;">
            <div class="wing-row rouat-item-div" data-id="{r_id}" onclick="loadFourWings(this, {r_id}, '{quote(r_txt)}')">
                <span style="color:#004d40; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{safe_txt}</span>
                <span class="badge-count">{r_cnt}</span>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column;">
        <div class="wings-container">
            <div class="wing-box">
                <h4 class="wing-title" style="color:#00796b; border-color:#00796b;">شيوخ الراوي</h4>
                <div style="display:flex; gap:4px; margin-bottom:4px;">
                    <input type="text" id="searchChouyoukh" onkeyup="filterWing('searchChouyoukh', 'chouyoukhUL')" placeholder="بحث..." style="flex:1; padding:4px; border:1px solid #00796b; border-radius:4px;">
                    <button onclick="nextWingMatch('searchChouyoukh')" class="service-btn" style="background:#00796b; padding:4px 8px;">التالي</button>
                </div>
                <div class="wing-list">
                    <div id="chouyoukhMsg" style="text-align:center; color:#757575; padding:15px;">اختر راوياً لعرض شيوخه.</div>
                    <ul id="chouyoukhUL" style="list-style:none; padding:0; margin:0; display:none;"></ul>
                </div>
            </div>

            <div class="wing-box" style="border-color:#004d40;">
                <h4 class="wing-title" style="color:#004d40; border-color:#004d40;">رواة الحديث</h4>
                <div style="display:flex; gap:4px; margin-bottom:4px;">
                    <input type="text" id="searchRouat" onkeyup="searchRouatServer()" placeholder="بحث..." style="flex:1; padding:4px; border:1px solid #004d40; border-radius:4px;">
                    <button onclick="nextWingMatch('searchRouat')" class="service-btn" style="background:#004d40; padding:4px 8px;">التالي</button>
                </div>
                <div class="wing-list" id="rouatScrollBox">
                    <ul id="rouatMainUL" style="list-style:none; padding:0; margin:0;">{''.join(rouat_items)}</ul>
                </div>
            </div>

            <div class="wing-box" style="border-color:#4a148c;">
                <h4 class="wing-title" style="color:#4a148c; border-color:#4a148c;">تعابير الراوي</h4>
                <div style="background:#f3e5f5; padding:5px; text-align:center; font-size:0.8rem; color:#4a148c; font-weight:bold; border-radius:4px; margin-bottom:4px;">التعابير كما ترد في الأسانيد</div>
                <div class="wing-list">
                    <div id="taabirMsg" style="text-align:center; color:#757575; padding:15px;">اختر راوياً لعرض تعابيره.</div>
                    <ul id="taabirUL" style="list-style:none; padding:0; margin:0; display:none;"></ul>
                </div>
            </div>

            <div class="wing-box">
                <h4 class="wing-title" style="color:#b8860b; border-color:#b8860b;">تلاميذ الراوي</h4>
                <div style="display:flex; gap:4px; margin-bottom:4px;">
                    <input type="text" id="searchTalamidh" onkeyup="filterWing('searchTalamidh', 'talamidaUL')" placeholder="بحث..." style="flex:1; padding:4px; border:1px solid #b8860b; border-radius:4px;">
                    <button onclick="nextWingMatch('searchTalamidh')" class="service-btn" style="background:#b8860b; padding:4px 8px;">التالي</button>
                </div>
                <div class="wing-list">
                    <div id="talamidaMsg" style="text-align:center; color:#757575; padding:15px;">اختر راوياً لعرض تلاميذه.</div>
                    <ul id="talamidaUL" style="list-style:none; padding:0; margin:0; display:none;"></ul>
                </div>
            </div>
        </div>

        <div class="actions-bar">
            <button id="btnSheikhHadith" class="act-btn" disabled onclick="goAction('sheikh_hadith')">عرض أحاديث الشيوخ</button>
            <button id="btnActionRouat" class="act-btn" disabled onclick="goAction('hadith')">عرض أحاديث الراوي</button>
            <button id="btnBayanatRaoui" class="act-btn" disabled onclick="goAction('bayanat')">عرض بيانات الراوي</button>
            <button id="btnTalamidhHadith" class="act-btn" disabled onclick="goAction('talamidh_hadith')">عرض أحاديث التلاميذ</button>
        </div>
    </div>

    <div class="modal-overlay" id="bayanatModal">
        <div class="modal-box">
            <div style="padding:12px 15px; background:#00007b; color:#fff; display:flex; justify-content:space-between; align-items:center;">
                <h3 id="bayanatTitle" style="margin:0;">بيانات الراوي</h3>
                <span onclick="document.getElementById('bayanatModal').style.display='none'" style="cursor:pointer; font-size:1.6rem;">&times;</span>
            </div>
            <div id="bayanatBody" style="padding:16px; overflow-y:auto; flex:1;"></div>
            <div style="padding:10px; background:#f5f5f5; text-align:left;">
                <button onclick="document.getElementById('bayanatModal').style.display='none'" class="service-btn" style="background:#78909c;">إغلاق</button>
            </div>
        </div>
    </div>
    """
    extra_script = f"""
    <script>
    let activeRaouiId = 0, activeRaouiName = "";
    let chRaoui = 0, chRaouitl = 0, tlRaoui = 0, tlRaouich = 0;
    let wingMatches = {{}}, wingFocus = {{}};
    let currentOffset = {len(rouat_list)}, isLoadingMore = false, hasMore = true, searchTimer = null;

    function setBtn(id, color) {{
        const b = document.getElementById(id);
        b.disabled = false; b.style.background = color; b.style.cursor = 'pointer';
    }}
    function offBtn(id) {{
        const b = document.getElementById(id);
        b.disabled = true; b.style.background = '#9e9e9e'; b.style.cursor = 'not-allowed';
    }}

    function loadFourWings(el, id, encName) {{
        document.querySelectorAll('.rouat-item-div').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        activeRaouiId = id;
        activeRaouiName = decodeURIComponent(encName);
        chRaoui = 0; chRaouitl = 0; tlRaoui = 0; tlRaouich = 0;

        setBtn('btnActionRouat', '#004d40');
        setBtn('btnBayanatRaoui', '#78909c');
        offBtn('btnSheikhHadith');
        offBtn('btnTalamidhHadith');

        const chUL = document.getElementById('chouyoukhUL'), chMsg = document.getElementById('chouyoukhMsg');
        const tlUL = document.getElementById('talamidaUL'), tlMsg = document.getElementById('talamidaMsg');
        const taUL = document.getElementById('taabirUL'), taMsg = document.getElementById('taabirMsg');

        chUL.innerHTML = ''; chUL.style.display = 'none'; chMsg.style.display = 'block'; chMsg.innerText = 'جلب الشيوخ...';
        tlUL.innerHTML = ''; tlUL.style.display = 'none'; tlMsg.style.display = 'block'; tlMsg.innerText = 'جلب التلاميذ...';
        taUL.innerHTML = ''; taUL.style.display = 'none'; taMsg.style.display = 'block'; taMsg.innerText = 'جلب التعابير...';

        fetch(`/api/rouat_wings?raoui_id=${{id}}`).then(r => r.json()).then(data => {{
            if (data.taabir && data.taabir.length) {{
                taMsg.style.display = 'none'; taUL.style.display = 'block';
                data.taabir.forEach(item => {{
                    taUL.innerHTML += `<li style="list-style:none;"><div class="wing-row"><span style="color:#4a148c;">${{item.raouitaabir}}</span><span class="badge-count">${{item.adadouroud}}</span></div></li>`;
                }});
            }} else {{ taMsg.innerText = 'لا توجد تعابير.'; }}

            if (data.chouyoukh && data.chouyoukh.length) {{
                chMsg.style.display = 'none'; chUL.style.display = 'block';
                data.chouyoukh.forEach(item => {{
                    chUL.innerHTML += `<li class="local-li-item" data-name="${{item.raouich.toLowerCase()}}" style="list-style:none;">
                        <div class="wing-row sheikh-row-div" data-ch="${{item.raoui}}" onclick="selectSheikh(this, ${{item.raoui}}, ${{item.raouitl}})">
                            <span style="color:#00796b;">${{item.raouich}}</span><span class="badge-count">${{item.adadouroud}}</span>
                        </div></li>`;
                }});
            }} else {{ chMsg.innerText = 'لا يوجد شيوخ.'; }}

            if (data.talamida && data.talamida.length) {{
                tlMsg.style.display = 'none'; tlUL.style.display = 'block';
                data.talamida.forEach(item => {{
                    tlUL.innerHTML += `<li class="local-li-item" data-name="${{item.raouitl.toLowerCase()}}" style="list-style:none;">
                        <div class="wing-row talamidh-row-div" data-tl="${{item.raoui}}" onclick="selectTalamidh(this, ${{item.raoui}}, ${{item.raouich}})">
                            <span style="color:#5d4037;">${{item.raouitl}}</span><span class="badge-count">${{item.adadouroud}}</span>
                        </div></li>`;
                }});
            }} else {{ tlMsg.innerText = 'لا يوجد تلاميذ.'; }}
        }});
    }}

    function selectSheikh(el, r, rtl) {{
        document.querySelectorAll('#chouyoukhUL .wing-row').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        chRaoui = r; chRaouitl = rtl;
        setBtn('btnSheikhHadith', '#00796b');
    }}

    function selectTalamidh(el, r, rch) {{
        document.querySelectorAll('#talamidaUL .wing-row').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        tlRaoui = r; tlRaouich = rch;
        setBtn('btnTalamidhHadith', '#b8860b');
    }}
    """
    extra_script += f"""
    function filterWing(inputId, ulId) {{
        const kw = document.getElementById(inputId).value.trim().toLowerCase();
        wingMatches[inputId] = []; wingFocus[inputId] = -1;
        document.querySelectorAll(`#${{ulId}} .local-li-item`).forEach(li => {{
            const div = li.querySelector('.wing-row');
            if (!kw) {{ li.style.display = 'block'; div.style.backgroundColor = 'transparent'; }}
            else if (li.getAttribute('data-name').includes(kw)) {{ li.style.display = 'block'; div.style.backgroundColor = '#ffe0b2'; wingMatches[inputId].push(div); }}
            else {{ li.style.display = 'none'; }}
        }});
    }}

    function nextWingMatch(inputId) {{
        const arr = wingMatches[inputId] || [];
        if (!arr.length) return;
        arr.forEach(d => d.style.border = 'none');
        wingFocus[inputId] = ((wingFocus[inputId] ?? -1) + 1) % arr.length;
        arr[wingFocus[inputId]].style.border = '2px solid #b71c1c';
        arr[wingFocus[inputId]].scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
    }}

    function goAction(type) {{
        if (!activeRaouiId) return;
        if (type === 'hadith') window.location.href = `/?section=RouatHadithArd&idx=0&raoui_link=${{activeRaouiId}}`;
        else if (type === 'sheikh_hadith') window.location.href = `/?section=RaouiChaikhArd&idx=0&raoui_link=${{activeRaouiId}}&ch_raoui=${{chRaoui}}&ch_raouitl=${{chRaouitl}}`;
        else if (type === 'talamidh_hadith') window.location.href = `/?section=RaouiTilmidArd&idx=0&raoui_link=${{activeRaouiId}}&tl_raoui=${{tlRaoui}}&tl_raouich=${{tlRaouich}}`;
        else if (type === 'bayanat') {{
            document.getElementById('bayanatTitle').innerText = activeRaouiName;
            document.getElementById('bayanatBody').innerHTML = 'جاري التحميل...';
            document.getElementById('bayanatModal').style.display = 'flex';
            fetch(`/api/bayanat_raoui?raoui_id=${{activeRaouiId}}`).then(r => r.json()).then(row => {{
                if (!row || row.error) {{ document.getElementById('bayanatBody').innerHTML = 'لا توجد بيانات.'; return; }}
                document.getElementById('bayanatBody').innerHTML = `
                    <div style="background:#e0f2f1; padding:10px; border-radius:6px; border-right:5px solid #004d40; margin-bottom:10px;">
                        <strong>الاسم الكامل للراوي:</strong><div style="color:#004d40; font-size:1.15rem; font-weight:bold;">${{row.ismqamil || '---'}}</div>
                    </div>
                    <table class="bayanat-table">
                        <tr><td style="width:30%; color:#5d4037;">رقم الراوي</td><td style="color:#b71c1c;">${{row.raoui || '0'}}</td></tr>
                        <tr><td style="color:#5d4037;">الطبقة</td><td>${{row.tabaqa || '---'}}</td></tr>
                        <tr><td style="color:#5d4037;">الرتبة</td><td style="color:#4a148c;">${{row.routba || '---'}}</td></tr>
                        <tr><td style="color:#5d4037;">الجرح والتعديل</td><td style="color:#1b5e20;">${{row.taadil || '---'}}</td></tr>
                        <tr><td style="color:#5d4037;">عدد الورود في الكتب</td><td style="color:#b71c1c;">${{row.raqmouroud || '0'}}</td></tr>
                        <tr><td style="color:#5d4037;">أول كتاب الورود</td><td style="color:#004d40;">${{row.qitabouroud || '---'}}</td></tr>
                    </table>
                    <div style="background:#fff8e1; padding:10px; border-radius:6px; border-right:5px solid #f57c00; margin-top:10px;">
                        <strong>إضافات:</strong><div style="margin-top:4px;">${{row.idafat || 'لا توجد إضافات.'}}</div>
                    </div>`;
            }});
        }}
    }}

    function searchRouatServer() {{
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {{
            const kw = document.getElementById('searchRouat').value.trim();
            const ul = document.getElementById('rouatMainUL');
            fetch(`/api/search_rouat?q=${{encodeURIComponent(kw)}}`).then(r => r.json()).then(rows => {{
                ul.innerHTML = ''; wingMatches['searchRouat'] = []; wingFocus['searchRouat'] = -1;
                rows.forEach(r => {{
                    ul.innerHTML += `<li class="local-li-item" style="list-style:none;">
                        <div class="wing-row rouat-item-div" data-id="${{r.raoui}}" onclick="loadFourWings(this, ${{r.raoui}}, '${{encodeURIComponent(r.raouitext)}}')">
                            <span style="color:#004d40;">${{r.raouitext}}</span><span class="badge-count">${{r.adadouroud}}</span>
                        </div></li>`;
                }});
            }});
        }}, 400);
    }}

    document.getElementById('rouatScrollBox').addEventListener('scroll', function() {{
        if (document.getElementById('searchRouat').value.trim() !== '') return;
        if (this.scrollTop + this.clientHeight >= this.scrollHeight - 40 && !isLoadingMore && hasMore) {{
            isLoadingMore = true;
            fetch(`/api/lazy_rouat?offset=${{currentOffset}}`).then(r => r.json()).then(rows => {{
                if (rows.length) {{
                    const ul = document.getElementById('rouatMainUL');
                    rows.forEach(r => {{
                        ul.innerHTML += `<li class="local-li-item" style="list-style:none;">
                            <div class="wing-row rouat-item-div" data-id="${{r.raoui}}" onclick="loadFourWings(this, ${{r.raoui}}, '${{encodeURIComponent(r.raouitext)}}')">
                                <span style="color:#004d40;">${{r.raouitext}}</span><span class="badge-count">${{r.adadouroud}}</span>
                            </div></li>`;
                    }});
                    currentOffset += rows.length;
                }} else {{ hasMore = false; }}
                isLoadingMore = false;
            }});
        }}
    }});
    const initChId = "{html.escape(str(active_ch_raoui))}";
    const initTlId = "{html.escape(str(active_tl_raoui))}";

    window.addEventListener('DOMContentLoaded', () => {{
        const initId = "{html.escape(str(active_raoui_id))}";
        if (initId && initId !== "0") {{
            const el = document.querySelector(`.rouat-item-div[data-id="${{initId}}"]`);
            if (el) {{
                el.click();
                el.scrollIntoView({{ block: 'center' }});
                setTimeout(() => {{
                    if (initChId && initChId !== "0") {{
                        const chEl = document.querySelector(`.sheikh-row-div[data-ch="${{initChId}}"]`);
                        if (chEl) {{ chEl.click(); chEl.scrollIntoView({{ block: 'center' }}); }}
                    }}
                    if (initTlId && initTlId !== "0") {{
                        const tlEl = document.querySelector(`.talamidh-row-div[data-tl="${{initTlId}}"]`);
                        if (tlEl) {{ tlEl.click(); tlEl.scrollIntoView({{ block: 'center' }}); }}
                    }}
                }}, 350);
            }}
        }}
    }});
    </script>
    """
    return render_page_shell("rouathadith", inner_html, extra_head, extra_script)