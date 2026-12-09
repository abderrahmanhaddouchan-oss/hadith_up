import html
from urllib.parse import quote
from ui_layout import render_page_shell

def render_topics_tree_view(topics_list, active_qitab="", active_bab="", active_farae=""):
    extra_head = """
    <style>
        .tree-node:hover { background-color: #fffde7 !important; }
        .tree-node.active-node { background-color: #fff3cd !important; border: 1px solid #fbc02d !important; }
        .search-match-highlight { background-color: #ffeb3b !important; color: black !important; font-weight: bold; }
        .search-match-current { background-color: #ff9800 !important; color: white !important; font-weight: bold; }
    </style>
    """

    tree_items_html = []
    for book in topics_list:
        b_id = quote(str(book.get("book_id") or ""))
        b_disp = html.escape(str(book.get("book_display") or ""))
        
        abouab_html = []
        for bab in book.get("abouab", []):
            bab_id = quote(str(bab.get("bab_id") or ""))
            bab_disp = html.escape(str(bab.get("bab_display") or ""))
            
            branches_html = []
            for br in bab.get("branches", []):
                f_id = quote(str(br.get("farae") or ""))
                f_disp = html.escape(str(br.get("faraetext") or br.get("farae") or ""))
                branches_html.append(f"""
                <li style="margin:3px 0;">
                    <div class="tree-node" data-level="branch" data-qitab="{b_id}" data-bab="{bab_id}" data-farae="{f_id}" onclick="selectTreeNode(this, 'branch', '{b_id}', '{bab_id}', '{f_id}')"
                         style="cursor:pointer; padding:4px 8px; border-radius:4px; background:#fff; border:1px dashed #c8e6c9; border-right:3px solid #2e7d32;">
                        <span class="node-text" style="color:#1b5e20; font-size:0.95rem; font-weight:bold;">{f_disp}</span>
                    </div>
                </li>""")

            abouab_html.append(f"""
            <li style="margin:4px 0;">
                <div class="tree-node" data-level="bab" data-qitab="{b_id}" data-bab="{bab_id}" data-farae="" onclick="selectTreeNode(this, 'bab', '{b_id}', '{bab_id}', '')"
                     style="display:flex; align-items:center; cursor:pointer; padding:5px; border-radius:4px; background:#ebf7f5; border-right:3px solid #00796b;">
                    <span class="toggle-icon" onclick="toggleNodeTree(event, this)" style="font-family:monospace; font-weight:bold; margin-left:8px; color:#00796b; font-size:1.1rem;">+</span>
                    <span class="node-text" style="color:#00796b; font-weight:bold; font-size:1rem;">{bab_disp}</span>
                </div>
                <ul class="nested-tree" style="list-style:none; padding-right:22px; display:none; margin:2px 0;">
                    {''.join(branches_html)}
                </ul>
            </li>""")

        tree_items_html.append(f"""
        <li style="margin:6px 0;">
            <div class="tree-node" data-level="book" data-qitab="{b_id}" data-bab="" data-farae="" onclick="selectTreeNode(this, 'book', '{b_id}', '', '')"
                 style="display:flex; align-items:center; cursor:pointer; padding:6px; border-radius:4px; background:#f5f5f5; border-right:4px solid #004d40;">
                <span class="toggle-icon" onclick="toggleNodeTree(event, this)" style="font-family:monospace; font-weight:bold; margin-left:8px; color:#004d40; font-size:1.15rem;">+</span>
                <span class="node-text" style="font-weight:bold; color:#004d40; font-size:1.05rem;">{b_disp}</span>
            </div>
            <ul class="nested-tree" style="list-style:none; padding-right:22px; display:none; margin:4px 0;">
                {''.join(abouab_html)}
            </ul>
        </li>""")

    content_list = f'<ul style="list-style:none; padding-right:5px; margin:0;">{"".join(tree_items_html)}</ul>' if tree_items_html else '<p style="text-align:center; padding:20px;">لا توجد بيانات.</p>'

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column;">
        <div style="display:flex; gap:8px; background:#e0f2f1; padding:8px; border-radius:6px; margin-bottom:10px; align-items:center;">
            <span style="font-weight:bold; color:#004d40;">بحث في المواضيع:</span>
            <input type="text" id="treeSearchInput" placeholder="اكتب كلمة للبحث..." style="flex:1; padding:6px 8px; border:1px solid #00796b; border-radius:4px; font-size:0.9rem;">
            <button onclick="findNextInTree()" class="service-btn" style="background:#00796b;">التالي</button>
            <span id="searchTreeCounter" style="font-weight:bold; color:#004d40; min-width:55px; text-align:center;">0 / 0</span>
        </div>
        <div style="flex:1; overflow-y:auto; padding:8px; background:#fff; border:1px solid #b2dfdb; border-radius:6px;">
            {content_list}
        </div>
        <div style="display:flex; justify-content:center; margin-top:10px;">
            <button id="btnViewTopicHadiths" disabled onclick="navigateToTopicHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:200px;">عرض أحاديث الموضوع</button>
        </div>
    </div>
    """

    extra_script = """
    <script>
    let selQitab = "", selBab = "", selFarae = "";
    let searchMatches = [], currentMatchIndex = -1;

    function toggleNodeTree(e, el) {
        e.stopPropagation();
        const ul = el.closest('li').querySelector('.nested-tree');
        if (!ul) return;
        const isHidden = (ul.style.display === 'none' || ul.style.display === '');
        ul.style.display = isHidden ? 'block' : 'none';
        el.innerText = isHidden ? '-' : '+';
    }

    function selectTreeNode(el, level, q, b, f) {
        document.querySelectorAll('.tree-node').forEach(n => n.classList.remove('active-node'));
        el.classList.add('active-node');
        selQitab = q; selBab = b; selFarae = f;
        const btn = document.getElementById('btnViewTopicHadiths');
        btn.disabled = false;
        btn.style.background = '#00796b';
        btn.style.cursor = 'pointer';
        btn.innerText = level === 'book' ? 'عرض أحاديث الموضوع' : (level === 'bab' ? 'عرض أحاديث الباب' : 'عرض أحاديث الباب الفرعي');
    }

    function navigateToTopicHadiths() {
        if (!selQitab) return;
        let url = `/?section=QoutubAlhadithArd&idx=0&qitab=${selQitab}`;
        if (selBab) url += `&bab=${selBab}`;
        if (selFarae) url += `&farae=${selFarae}`;
        window.location.href = url;
    }

    document.getElementById('treeSearchInput').addEventListener('input', function() {
        const kw = this.value.trim();
        document.querySelectorAll('.node-text').forEach(el => el.classList.remove('search-match-highlight', 'search-match-current'));
        searchMatches = []; currentMatchIndex = -1;
        if (!kw) { document.getElementById('searchTreeCounter').innerText = '0 / 0'; return; }
        document.querySelectorAll('.tree-node').forEach(node => {
            const span = node.querySelector('.node-text');
            if (span && span.innerText.includes(kw)) {
                span.classList.add('search-match-highlight');
                searchMatches.push(node);
            }
        });
        document.getElementById('searchTreeCounter').innerText = searchMatches.length > 0 ? `0 / ${searchMatches.length}` : '0 / 0';
    });

    function findNextInTree() {
        if (!searchMatches.length) return;
        document.querySelectorAll('.node-text').forEach(el => el.classList.remove('search-match-current'));
        currentMatchIndex = (currentMatchIndex + 1) % searchMatches.length;
        const target = searchMatches[currentMatchIndex];
        target.querySelector('.node-text').classList.add('search-match-current');
        let parentUl = target.closest('.nested-tree');
        while (parentUl) {
            parentUl.style.display = 'block';
            const icon = parentUl.closest('li')?.querySelector('.toggle-icon');
            if (icon) icon.innerText = '-';
            parentUl = parentUl.parentElement.closest('.nested-tree');
        }
        target.scrollIntoView({ behavior: 'smooth', block: 'center' });
        document.getElementById('searchTreeCounter').innerText = `${currentMatchIndex + 1} / ${searchMatches.length}`;
        target.click();
    }
    </script>
    """
    restore_script = f"""
    <script>
    window.addEventListener('DOMContentLoaded', () => {{
        const initQ = "{quote(str(active_qitab))}";
        const initB = "{quote(str(active_bab))}";
        const initF = "{quote(str(active_farae))}";
        if (!initQ) return;
        let selector = `.tree-node[data-qitab="${{initQ}}"][data-bab="${{initB}}"][data-farae="${{initF}}"]`;
        const target = document.querySelector(selector);
        if (target) {{
            let parentUl = target.closest('.nested-tree');
            while (parentUl) {{
                parentUl.style.display = 'block';
                const icon = parentUl.closest('li')?.querySelector('.toggle-icon');
                if (icon) icon.innerText = '-';
                parentUl = parentUl.parentElement.closest('.nested-tree');
            }}
            target.click();
            target.scrollIntoView({{ block: 'center' }});
        }}
    }});
    </script>
    """
    return render_page_shell("Maouadiae", inner_html, extra_head, extra_script + restore_script)