import html
from ui_layout import render_page_shell

def render_moulakhassattabouib_view(tree_list, active_book_id="", active_bab_id=""):
    extra_head = """
    <style>
        .book-folder-header:hover { background-color: #f5f5f5; }
        .bab-tree-item:hover { background-color: #e8f5e9; color: #1b5e20 !important; padding-right: 45px !important; }
        .active-tree-folder { background-color: #e8f5e9 !important; border-right: 4px solid #2e7d32; }
        .active-bab-item { background-color: #c8e6c9 !important; color: #1b5e20 !important; font-weight: bold; border-right: 4px solid #4caf50; }
        .matched-node { border: 2px solid #ff9800 !important; background-color: #fff3e0 !important; }
    </style>
    """

    books_html = []
    for bk in tree_list:
        b_id = int(bk.get("book_id") or 0)
        b_title = html.escape(str(bk.get("book_title") or ""))

        babs_html = []
        for bab in bk.get("abouab", []):
            bab_id = int(bab.get("numero") or 0)
            bab_title = html.escape(str(bab.get("bab") or ""))
            babs_html.append(f"""
            <li data-bab-id="{bab_id}" onclick="selectBabItem(event, this, {bab_id})" class="bab-tree-item"
                style="padding:8px 40px; font-size:1rem; color:#424242; cursor:pointer; border-bottom:1px dashed #eeeeee; display:flex; align-items:center; gap:8px;">
                📄 <span>{bab_title}</span>
            </li>""")

        sub_ul = "".join(babs_html) if babs_html else '<li style="padding:8px 40px; color:#9e9e9e;">لا توجد أبواب.</li>'
        books_html.append(f"""
        <li class="book-tree-node" style="margin-bottom:8px; border:1px solid #e0e0e0; border-radius:4px; overflow:hidden; background:#fff;">
            <div data-book-id="{b_id}" onclick="selectBookFolder(this, {b_id})" class="book-folder-header"
                 style="padding:10px 15px; font-size:1.1rem; font-weight:bold; color:#1b5e20; cursor:pointer; display:flex; align-items:center; gap:10px;">
                <span class="plus-minus" style="font-family:Arial; font-weight:bold; color:#2e7d32; width:15px; text-align:center;">+</span>
                <span>📚 {b_title}</span>
            </div>
            <ul class="abouab-sub-list" style="display:none; list-style:none; padding:0; margin:0; background:#fafafa; border-top:1px solid #e0e0e0;">
                {sub_ul}
            </ul>
        </li>""")

    tree_content = f'<ul style="list-style:none; padding:0; margin:0;">{"".join(books_html)}</ul>' if books_html else '<div style="text-align:center; padding:40px; color:#757575;">لا توجد نتائج.</div>'

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column;">
        <div style="display:flex; align-items:center; gap:8px; padding:8px 10px; background:#f1f8e9; border:1px solid #c5e1a5; border-radius:6px; margin-bottom:10px;">
            <span style="font-weight:bold; color:#33691e;">بحث:</span>
            <input type="text" id="tabouibSearchBox" onkeyup="filterTabouib()" placeholder="ابحث في الكتب أو الأبواب..." style="flex:1; padding:6px 8px; border:1px solid #7cb342; border-radius:4px;">
            <button onclick="nextTabouibMatch()" class="service-btn" style="background:#689f38;">التالي</button>
        </div>

        <div style="flex:1; overflow-y:auto; background:#fff; border:1px solid #dcdcdc; border-radius:6px; padding:12px;">
            {tree_content}
        </div>

        <div style="display:flex; justify-content:center; margin-top:10px;">
            <button id="btnLoadTabouib" disabled onclick="openTabouibHadiths()" class="service-btn" style="background:#9e9e9e; cursor:not-allowed; min-width:180px;">عرض</button>
        </div>
    </div>
    """

    extra_script = f"""
    <script>
    let selBookId = null, selBabId = null, tabMatches = [], tabFocusIdx = -1;

    function selectBookFolder(el, bookId) {{
        document.querySelectorAll('.book-folder-header').forEach(d => d.classList.remove('active-tree-folder'));
        document.querySelectorAll('.bab-tree-item').forEach(d => d.classList.remove('active-bab-item'));
        el.classList.add('active-tree-folder');
        selBookId = bookId; selBabId = null;

        const sub = el.nextElementSibling;
        const ind = el.querySelector('.plus-minus');
        const isHidden = (sub.style.display === 'none' || sub.style.display === '');
        sub.style.display = isHidden ? 'block' : 'none';
        if (ind) ind.innerText = isHidden ? '-' : '+';

        const btn = document.getElementById('btnLoadTabouib');
        btn.innerText = 'عرض الكتاب'; btn.disabled = false; btn.style.background = '#2e7d32'; btn.style.cursor = 'pointer';
    }}

    function selectBabItem(e, el, babId) {{
        e.stopPropagation();
        document.querySelectorAll('.book-folder-header').forEach(d => d.classList.remove('active-tree-folder'));
        document.querySelectorAll('.bab-tree-item').forEach(d => d.classList.remove('active-bab-item'));
        el.classList.add('active-bab-item');
        selBabId = babId; selBookId = null;

        const btn = document.getElementById('btnLoadTabouib');
        btn.innerText = 'عرض الباب'; btn.disabled = false; btn.style.background = '#1565c0'; btn.style.cursor = 'pointer';
    }}

    function filterTabouib() {{
        const kw = document.getElementById('tabouibSearchBox').value.trim().toLowerCase();
        tabMatches = []; tabFocusIdx = -1;
        document.querySelectorAll('.book-tree-node').forEach(node => {{
            node.classList.remove('matched-node');
            if (!kw) {{ node.style.display = 'block'; return; }}
            if (node.innerText.toLowerCase().includes(kw)) {{
                node.style.display = 'block';
                node.classList.add('matched-node');
                tabMatches.push(node);
            }} else {{
                node.style.display = 'none';
            }}
        }});
    }}

    function nextTabouibMatch() {{
        if (!tabMatches.length) return;
        tabFocusIdx = (tabFocusIdx + 1) % tabMatches.length;
        const target = tabMatches[tabFocusIdx];
        const sub = target.querySelector('.abouab-sub-list');
        if (sub) {{ sub.style.display = 'block'; target.querySelector('.plus-minus').innerText = '-'; }}
        target.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
    }}

    function openTabouibHadiths() {{
        if (selBabId) window.location.href = `/?section=ArdMoulakhassatTabouib&idx=0&active_bab_id=${{selBabId}}&active_book_id=0`;
        else if (selBookId) window.location.href = `/?section=ArdMoulakhassatTabouib&idx=0&active_book_id=${{selBookId}}&active_bab_id=0`;
    }}

    window.addEventListener('DOMContentLoaded', () => {{
        const initBab = "{html.escape(str(active_bab_id))}";
        const initBook = "{html.escape(str(active_book_id))}";
        if (initBab && initBab !== "0") {{
            const el = document.querySelector(`.bab-tree-item[data-bab-id="${{initBab}}"]`);
            if (el) {{
                const ul = el.closest('.abouab-sub-list');
                if (ul) {{ ul.style.display = 'block'; ul.previousElementSibling.querySelector('.plus-minus').innerText = '-'; }}
                el.click(); el.scrollIntoView({{ block: 'center' }});
            }}
        }} else if (initBook && initBook !== "0") {{
            const el = document.querySelector(`.book-folder-header[data-book-id="${{initBook}}"]`);
            if (el) {{ selectBookFolder(el, parseInt(initBook)); el.scrollIntoView({{ block: 'center' }}); }}
        }}
    }});
    </script>
    """
    return render_page_shell("moulakhassattabouib", inner_html, extra_head, extra_script)