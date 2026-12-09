import html
from urllib.parse import quote
from ui_layout import render_page_shell

def render_atraf_view(atraf_list, active_chahid=""):
    extra_head = """
    <style>
        .atraf-row:hover { background-color: #fffde7 !important; }
        .atraf-row.active-js { background-color: #ffeb3b !important; }
        .search-match-highlight { background-color: #ffe0b2 !important; }
        .search-match-current { border: 2px solid #b71c1c !important; }
    </style>
    """

    rows = []
    for r in atraf_list:
        r_low = {k.lower(): v for k, v in r.items()}
        chahid = str(r_low.get("chahid") or "")
        tartib = html.escape(str(r_low.get("tartib") or "---"))
        taraf = html.escape(str(r_low.get("taraf") or "---"))
        rows.append(f"""
        <div class="atraf-row" onclick="selectAtraf(this)" data-numero="{quote(chahid)}"
             style="display:flex; padding:9px 6px; border-bottom:1px solid #e0f2f1; cursor:pointer; align-items:center;">
            <div style="width:9%; text-align:center; border-left:1px solid #b2dfdb; font-size:0.85rem; color:#0033CC; font-weight:bold;">{tartib}</div>
            <div class="node-text" style="width:91%; color:#000099; font-weight:bold; text-align:right; padding-right:14px; font-size:1rem;">{taraf}</div>
        </div>""")

    list_html = "".join(rows) if rows else '<p style="text-align:center; padding:25px;">لا توجد أطراف.</p>'

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column;">
        <h3 style="color:#004d40; border-bottom:2px solid #00796b; padding-bottom:6px; text-align:center; margin:0 0 8px 0;">قائمة أطراف الحديث</h3>
        <div style="display:flex; gap:8px; background:#e0f2f1; padding:8px; border-radius:6px; margin-bottom:10px; align-items:center;">
            <span style="font-weight:bold; color:#004d40;">بحث:</span>
            <input type="text" id="atrafSearchInput" placeholder="بحث في الأطراف..." style="flex:1; padding:6px 8px; border:1px solid #00796b; border-radius:4px; font-size:0.9rem;">
            <button onclick="findNextInAtraf()" class="service-btn" style="background:#00796b;">التالي</button>
            <span id="searchAtrafCounter" style="font-weight:bold; color:#004d40; min-width:55px; text-align:center;">0</span>
        </div>
        <div style="flex:1; overflow-y:auto; background:#fff; border:1px solid #b2dfdb; border-radius:6px;">
            {list_html}
        </div>
        <div style="display:flex; justify-content:center; margin-top:10px;">
            <button id="btnViewAtrafHadiths" disabled onclick="navigateToAtrafHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:180px;">عرض الحديث</button>
        </div>
    </div>
    """

    extra_script = f"""
    <script>
    let selectedAtrafNum = "", atrafMatches = [], currentAtrafIdx = -1;

    function selectAtraf(el) {{
        document.querySelectorAll('.atraf-row').forEach(r => r.classList.remove('active-js'));
        el.classList.add('active-js');
        selectedAtrafNum = el.getAttribute('data-numero');
        const btn = document.getElementById('btnViewAtrafHadiths');
        btn.disabled = false;
        btn.style.background = '#00796b';
        btn.style.cursor = 'pointer';
    }}

    function navigateToAtrafHadiths() {{
        if (!selectedAtrafNum) return;
        window.location.href = `/?section=AtrafArd&idx=0&chahid=${{selectedAtrafNum}}`;
    }}

    document.getElementById('atrafSearchInput').addEventListener('input', function() {{
        const kw = this.value.trim();
        document.querySelectorAll('.atraf-row').forEach(r => r.classList.remove('search-match-highlight', 'search-match-current'));
        atrafMatches = []; currentAtrafIdx = -1;
        if (!kw) {{ document.getElementById('searchAtrafCounter').innerText = '0'; return; }}
        document.querySelectorAll('.atraf-row').forEach(row => {{
            const txt = row.querySelector('.node-text')?.innerText || '';
            if (txt.includes(kw)) {{
                row.classList.add('search-match-highlight');
                atrafMatches.push(row);
            }}
        }});
        document.getElementById('searchAtrafCounter').innerText = atrafMatches.length;
    }});

    function findNextInAtraf() {{
        if (!atrafMatches.length) return;
        atrafMatches.forEach(r => r.classList.remove('search-match-current'));
        currentAtrafIdx = (currentAtrafIdx + 1) % atrafMatches.length;
        const target = atrafMatches[currentAtrafIdx];
        target.classList.add('search-match-current');
        target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        document.getElementById('searchAtrafCounter').innerText = `${{currentAtrafIdx + 1}} / ${{atrafMatches.length}}`;
        target.click();
    }}

    window.addEventListener('DOMContentLoaded', () => {{
        const activeId = "{html.escape(str(active_chahid))}";
        if (activeId) {{
            const row = document.querySelector(`.atraf-row[data-numero="${{activeId}}"]`);
            if (row) {{ row.click(); row.scrollIntoView({{ block: 'center' }}); }}
        }}
    }});
    </script>
    """
    return render_page_shell("atraf", inner_html, extra_head, extra_script)