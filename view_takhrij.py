import html
from urllib.parse import quote
from ui_layout import render_page_shell

def render_takhrij_view(takhrij_list, active_takhrij_id=""):
    items = []
    for row in takhrij_list:
        t_id = int(row.get("raqmqoutubqakhrij") or 0)
        t_name = str(row.get("qoutubtakhrij") or "")
        safe_name = html.escape(t_name)
        items.append(f"""
        <li class="local-li-item" data-name="{safe_name.lower()}" style="border-bottom:1px solid #e0f2f1;">
            <div class="takhrij-item-div" data-id="{t_id}" onclick="selectTakhrij(this, {t_id}, '{quote(t_name)}')"
                 style="cursor:pointer; padding:8px 14px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:14px; color:#004d40; font-weight:bold;">{safe_name}</span>
                <span style="font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:3px 8px; border-radius:3px;">{t_id}</span>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; padding:8px; border-radius:8px; display:flex; gap:8px;">
            <input type="text" id="searchTakhrij" onkeyup="filterTakhrij()" placeholder="ابحث في كتب التخريج..." style="flex:1; padding:8px; border:2px solid #004d40; border-radius:6px; font-size:0.95rem;">
            <button onclick="nextTakhrij()" class="service-btn" style="background:#004d40; min-width:100px;">التالي</button>
        </div>
        <div style="flex:1; overflow-y:auto; border:1px solid #b2dfdb; border-radius:6px; background:#fafafa;">
            <ul id="takhrijMainUL" style="list-style:none; padding:0; margin:0;">
                {''.join(items) or '<li style="padding:20px; text-align:center;">لا توجد بيانات.</li>'}
            </ul>
        </div>
        <div style="display:flex; justify-content:center;">
            <button id="btnLoadTakhrij" disabled onclick="openTakhrijHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:180px;">عرض الأحاديث</button>
        </div>
    </div>
    """

    extra_script = f"""
    <script>
    let activeTakhrijId = null, matches = [], focusIdx = -1;

    function selectTakhrij(el, id) {{
        document.querySelectorAll('.takhrij-item-div').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        activeTakhrijId = id;
        const btn = document.getElementById('btnLoadTakhrij');
        btn.disabled = false; btn.style.background = '#004d40'; btn.style.cursor = 'pointer';
    }}

    function filterTakhrij() {{
        const kw = document.getElementById('searchTakhrij').value.trim().toLowerCase();
        matches = []; focusIdx = -1;
        document.querySelectorAll('#takhrijMainUL .local-li-item').forEach(li => {{
            const name = li.getAttribute('data-name');
            const div = li.querySelector('.takhrij-item-div');
            if (!kw) {{ li.style.display = 'block'; div.style.backgroundColor = 'transparent'; }}
            else if (name.includes(kw)) {{ li.style.display = 'block'; div.style.backgroundColor = '#ffe0b2'; matches.push(div); }}
            else {{ li.style.display = 'none'; }}
        }});
    }}

    function nextTakhrij() {{
        if (!matches.length) return;
        matches.forEach(d => d.style.border = 'none');
        focusIdx = (focusIdx + 1) % matches.length;
        matches[focusIdx].style.border = '2px solid #b71c1c';
        matches[focusIdx].scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
    }}

    function openTakhrijHadiths() {{
        if (activeTakhrijId !== null) window.location.href = `/?section=TakhrijHadithArd&idx=0&takhrij_id=${{activeTakhrijId}}`;
    }}

    window.addEventListener('DOMContentLoaded', () => {{
        const initId = "{html.escape(str(active_takhrij_id))}";
        if (initId) {{
            const el = document.querySelector(`.takhrij-item-div[data-id="${{initId}}"]`);
            if (el) {{ selectTakhrij(el, parseInt(initId)); el.scrollIntoView({{ block: 'center' }}); }}
        }}
    }});
    </script>
    """
    return render_page_shell("ArdQoutubTakhrij", inner_html, "", extra_script)