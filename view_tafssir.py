import html
from urllib.parse import quote
from ui_layout import render_page_shell

def render_tafssir_view(tafssir_list):
    items = []
    for row in tafssir_list:
        s_id = int(row.get("mouaarrif") or 0)
        s_name = str(row.get("Sourah") or row.get("sourah") or "")
        safe_name = html.escape(s_name)
        items.append(f"""
        <li class="local-tafssir-item" data-name="{safe_name.lower()}" style="border-bottom:1px solid #e0f2f1;">
            <div class="tafssir-item-div" onclick="selectSourah(this, '{quote(s_name)}')"
                 style="cursor:pointer; padding:8px 14px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:14px; color:#004d40; font-weight:bold;">{safe_name}</span>
                <span style="font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:3px 8px; border-radius:3px;">{s_id}</span>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; padding:8px; border-radius:8px; display:flex; gap:8px;">
            <input type="text" id="searchTafssir" onkeyup="filterTafssir()" placeholder="ابحث باسم السورة..." style="flex:1; padding:8px; border:2px solid #004d40; border-radius:6px; font-size:0.95rem;">
            <button onclick="nextTafssir()" class="service-btn" style="background:#004d40; min-width:100px;">التالي</button>
        </div>
        <div style="flex:1; overflow-y:auto; border:1px solid #b2dfdb; border-radius:6px; background:#fafafa;">
            <ul id="tafssirMainUL" style="list-style:none; padding:0; margin:0;">
                {''.join(items) or '<li style="padding:20px; text-align:center;">لا توجد سور.</li>'}
            </ul>
        </div>
        <div style="display:flex; justify-content:center;">
            <button id="btnViewTafssir" disabled onclick="openTafssirHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:180px;">عرض التفسير</button>
        </div>
    </div>
    """

    extra_script = """
    <script>
    let activeSourah = "", tafMatches = [], tafFocusIdx = -1;

    function selectSourah(el, encName) {
        document.querySelectorAll('.tafssir-item-div').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        activeSourah = encName;
        const btn = document.getElementById('btnViewTafssir');
        btn.disabled = false; btn.style.background = '#004d40'; btn.style.cursor = 'pointer';
    }

    function filterTafssir() {
        const kw = document.getElementById('searchTafssir').value.trim().toLowerCase();
        tafMatches = []; tafFocusIdx = -1;
        document.querySelectorAll('#tafssirMainUL .local-tafssir-item').forEach(li => {
            const name = li.getAttribute('data-name');
            const div = li.querySelector('.tafssir-item-div');
            if (!kw) { li.style.display = 'block'; div.style.backgroundColor = 'transparent'; }
            else if (name.includes(kw)) { li.style.display = 'block'; div.style.backgroundColor = '#ffe0b2'; tafMatches.push(div); }
            else { li.style.display = 'none'; }
        });
    }

    function nextTafssir() {
        if (!tafMatches.length) return;
        tafMatches.forEach(d => d.style.border = 'none');
        tafFocusIdx = (tafFocusIdx + 1) % tafMatches.length;
        tafMatches[tafFocusIdx].style.border = '2px solid #b71c1c';
        tafMatches[tafFocusIdx].scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function openTafssirHadiths() {
        if (activeSourah) window.location.href = `/?section=ArdTafssir&idx=0&active_sourah=${activeSourah}`;
    }
    </script>
    """
    return render_page_shell("tafssir", inner_html, "", extra_script)