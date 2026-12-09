import html
from ui_layout import render_page_shell

def render_dirassatarqam_view(dirassat_list, active_dirassah=""):
    items = []
    for row in dirassat_list:
        d_num = int(row.get("dirassah") or 0)
        d_txt = str(row.get("dirassahtext") or "")
        safe_txt = html.escape(d_txt)
        items.append(f"""
        <li class="local-dirassah-item" data-name="{safe_txt.lower()}" style="border-bottom:1px solid #e0f2f1;">
            <div class="dirassah-item-div" data-id="{d_num}" onclick="selectDirassah(this, {d_num})"
                 style="cursor:pointer; padding:8px 14px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:14px; color:#004d40; font-weight:bold;">{safe_txt}</span>
                <span style="font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:3px 8px; border-radius:3px;">{d_num}</span>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; padding:8px; border-radius:8px; display:flex; gap:8px;">
            <input type="text" id="searchDirassah" onkeyup="filterDirassah()" placeholder="ابحث في دراسة الأرقام..." style="flex:1; padding:8px; border:2px solid #004d40; border-radius:6px; font-size:0.95rem;">
            <button onclick="nextDirassah()" class="service-btn" style="background:#004d40; min-width:100px;">التالي</button>
        </div>
        <div style="flex:1; overflow-y:auto; border:1px solid #b2dfdb; border-radius:6px; background:#fafafa;">
            <ul id="dirassatMainUL" style="list-style:none; padding:0; margin:0;">
                {''.join(items) or '<li style="padding:20px; text-align:center;">لا توجد بيانات.</li>'}
            </ul>
        </div>
        <div style="display:flex; justify-content:center;">
            <button id="btnViewDirassat" disabled onclick="openDirassahHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:180px;">عرض الأحاديث</button>
        </div>
    </div>
    """

    extra_script = f"""
    <script>
    let activeDirassahId = null, dirMatches = [], dirFocusIdx = -1;

    function selectDirassah(el, id) {{
        document.querySelectorAll('.dirassah-item-div').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        activeDirassahId = id;
        const btn = document.getElementById('btnViewDirassat');
        btn.disabled = false; btn.style.background = '#004d40'; btn.style.cursor = 'pointer';
    }}

    function filterDirassah() {{
        const kw = document.getElementById('searchDirassah').value.trim().toLowerCase();
        dirMatches = []; dirFocusIdx = -1;
        document.querySelectorAll('#dirassatMainUL .local-dirassah-item').forEach(li => {{
            const name = li.getAttribute('data-name');
            const div = li.querySelector('.dirassah-item-div');
            if (!kw) {{ li.style.display = 'block'; div.style.backgroundColor = 'transparent'; }}
            else if (name.includes(kw)) {{ li.style.display = 'block'; div.style.backgroundColor = '#ffe0b2'; dirMatches.push(div); }}
            else {{ li.style.display = 'none'; }}
        }});
    }}

    function nextDirassah() {{
        if (!dirMatches.length) return;
        dirMatches.forEach(d => d.style.border = 'none');
        dirFocusIdx = (dirFocusIdx + 1) % dirMatches.length;
        dirMatches[dirFocusIdx].style.border = '2px solid #b71c1c';
        dirMatches[dirFocusIdx].scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
    }}

    function openDirassahHadiths() {{
        if (activeDirassahId !== null) window.location.href = `/?section=DirassatHadithArd&idx=0&active_dirassah=${{activeDirassahId}}`;
    }}

    window.addEventListener('DOMContentLoaded', () => {{
        const initId = "{html.escape(str(active_dirassah))}";
        if (initId) {{
            const el = document.querySelector(`.dirassah-item-div[data-id="${{initId}}"]`);
            if (el) {{ selectDirassah(el, parseInt(initId)); el.scrollIntoView({{ block: 'center' }}); }}
        }}
    }});
    </script>
    """
    return render_page_shell("dirassatarqam", inner_html, "", extra_script)