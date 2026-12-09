import html
from ui_layout import render_page_shell

def render_books_view(books_list, active_book_id=""):
    items = []
    for row in books_list:
        b_id = int(row.get("raqmqitabtakhrij") or 0)
        b_name = str(row.get("qitabtakhrij") or "")
        safe_name = html.escape(b_name)
        items.append(f"""
        <li class="local-book-item" data-name="{safe_name.lower()}" style="border-bottom:1px solid #e0f2f1;">
            <div class="book-item-div" data-id="{b_id}" onclick="selectBook(this, {b_id})"
                 style="cursor:pointer; padding:8px 14px; display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:14px; color:#004d40; font-weight:bold;">{safe_name}</span>
                <span style="font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:3px 8px; border-radius:3px;">{b_id}</span>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; padding:8px; border-radius:8px; display:flex; gap:8px;">
            <input type="text" id="searchBooks" onkeyup="filterBooks()" placeholder="ابحث في الكتب..." style="flex:1; padding:8px; border:2px solid #004d40; border-radius:6px; font-size:0.95rem;">
            <button onclick="nextBook()" class="service-btn" style="background:#004d40; min-width:100px;">التالي</button>
        </div>
        <div style="flex:1; overflow-y:auto; border:1px solid #b2dfdb; border-radius:6px; background:#fafafa;">
            <ul id="booksMainUL" style="list-style:none; padding:0; margin:0;">
                {''.join(items) or '<li style="padding:20px; text-align:center;">لا توجد بيانات.</li>'}
            </ul>
        </div>
        <div style="display:flex; justify-content:center;">
            <button id="btnLoadBooks" disabled onclick="openBookHadiths()" class="service-btn" style="background:#cccccc; cursor:not-allowed; min-width:180px;">عرض الأحاديث</button>
        </div>
    </div>
    """

    extra_script = f"""
    <script>
    let activeBookId = null, bookMatches = [], bookFocusIdx = -1;

    function selectBook(el, id) {{
        document.querySelectorAll('.book-item-div').forEach(d => d.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
        activeBookId = id;
        const btn = document.getElementById('btnLoadBooks');
        btn.disabled = false; btn.style.background = '#004d40'; btn.style.cursor = 'pointer';
    }}

    function filterBooks() {{
        const kw = document.getElementById('searchBooks').value.trim().toLowerCase();
        bookMatches = []; bookFocusIdx = -1;
        document.querySelectorAll('#booksMainUL .local-book-item').forEach(li => {{
            const name = li.getAttribute('data-name');
            const div = li.querySelector('.book-item-div');
            if (!kw) {{ li.style.display = 'block'; div.style.backgroundColor = 'transparent'; }}
            else if (name.includes(kw)) {{ li.style.display = 'block'; div.style.backgroundColor = '#ffe0b2'; bookMatches.push(div); }}
            else {{ li.style.display = 'none'; }}
        }});
    }}

    function nextBook() {{
        if (!bookMatches.length) return;
        bookMatches.forEach(d => d.style.border = 'none');
        bookFocusIdx = (bookFocusIdx + 1) % bookMatches.length;
        bookMatches[bookFocusIdx].style.border = '2px solid #b71c1c';
        bookMatches[bookFocusIdx].scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
    }}

    function openBookHadiths() {{
        if (activeBookId !== null) window.location.href = `/?section=QoutubHadithArd&idx=0&book_id=${{activeBookId}}`;
    }}

    window.addEventListener('DOMContentLoaded', () => {{
        const initId = "{html.escape(str(active_book_id))}";
        if (initId) {{
            const el = document.querySelector(`.book-item-div[data-id="${{initId}}"]`);
            if (el) {{ selectBook(el, parseInt(initId)); el.scrollIntoView({{ block: 'center' }}); }}
        }}
    }});
    </script>
    """
    return render_page_shell("ArdQoutubHadith", inner_html, "", extra_script)