import html
from ui_layout import render_page_shell

def render_massadir_barnamaj_view(sources_list):
    cards = []
    for row in sources_list:
        b_id = int(row.get("qitab") or 0)
        ism = str(row.get("ismqitab") or "---")
        mous = str(row.get("moussannif") or "---")
        wafat = str(row.get("tarikhouafat") or "---")
        nashr = str(row.get("darannachr") or "---")
        idafat = str(row.get("Idafat") or "")
        has_img = bool(row.get("sourah"))

        cover_btn = (
            f'<button onclick="event.stopPropagation(); showBookCover({b_id});" '
            f'style="font-size:11px; font-weight:bold; color:#fff; background:#00796b; border:none; padding:4px 10px; border-radius:4px; cursor:pointer;">غلاف الكتاب</button>'
            if has_img else
            '<span style="font-size:11px; color:#757575; background:#e0e0e0; padding:4px 10px; border-radius:4px;">لا يوجد</span>'
        )
        idafat_html = f'<div style="width:100%;"><strong style="color:#e65100;">إضافات:</strong> <span style="color:#555;">{idafat}</span></div>' if idafat else ""
        safe_search = html.escape(ism.lower())

        cards.append(f"""
        <li class="source-row" data-name="{safe_search}" style="border-bottom:1px solid #e0f2f1;">
            <div class="massadir-card" onclick="highlightSource(this)" style="padding:10px 14px; display:flex; flex-direction:column; gap:6px; cursor:pointer;">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="font-size:12px; color:#b71c1c; font-weight:bold; background:#e0f2f1; padding:2px 7px; border-radius:3px;">{b_id}</span>
                        <span style="font-size:14px; color:#004d40; font-weight:bold;">{ism}</span>
                    </div>
                    <div>{cover_btn}</div>
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:16px; border-top:1px dashed #e0f2f1; padding-top:4px; font-size:12.5px; color:#444;">
                    <div><strong style="color:#5d4037;">المصنف:</strong> <span style="color:#b8860b; font-weight:bold;">{mous}</span></div>
                    <div><strong style="color:#5d4037;">الوفاة:</strong> <strong>{wafat} هـ</strong></div>
                    <div><strong style="color:#5d4037;">دار النشر:</strong> <span>{nashr}</span></div>
                    {idafat_html}
                </div>
            </div>
        </li>""")

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; padding:10px; border-radius:8px; display:flex; gap:8px; align-items:center;">
            <span style="font-weight:bold; color:#004d40;">البحث في المصادر:</span>
            <input type="text" id="liveSourceSearch" oninput="filterSources()" placeholder="اكتب اسم الكتاب هنا..." style="flex:1; padding:8px; border:2px solid #004d40; border-radius:6px; font-size:0.95rem;">
        </div>
        <div style="flex:1; overflow-y:auto; border:1px solid #b2dfdb; border-radius:6px; background:#fafafa;">
            <ul style="list-style:none; padding:0; margin:0;">
                {''.join(cards) or '<li style="padding:25px; text-align:center;">لا توجد سجلات مصادر.</li>'}
            </ul>
        </div>
    </div>

    <div id="coverModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.75); align-items:center; justify-content:center; z-index:999;">
        <div style="background:#fff; border-radius:8px; width:450px; max-width:95%; max-height:85vh; border-top:6px solid #004d40; display:flex; flex-direction:column; overflow:hidden;">
            <div style="padding:12px 15px; background:#f5f5f5; display:flex; justify-content:space-between; align-items:center;">
                <h4 id="coverTitle" style="margin:0; color:#004d40;">صورة غلاف الكتاب</h4>
                <span onclick="document.getElementById('coverModal').style.display='none'" style="cursor:pointer; font-size:1.6rem;">&times;</span>
            </div>
            <div style="padding:15px; text-align:center; background:#eaeff1; flex:1; display:flex; align-items:center; justify-content:center; min-height:260px;">
                <div id="coverLoading" style="color:#00796b; font-weight:bold;">جاري جلب الغلاف...</div>
                <img id="coverImg" src="" style="display:none; max-width:100%; max-height:55vh; border-radius:4px;">
            </div>
            <div style="padding:10px; background:#f5f5f5; text-align:left;">
                <button onclick="document.getElementById('coverModal').style.display='none'" class="service-btn" style="background:#78909c;">إغلاق</button>
            </div>
        </div>
    </div>
    """

    extra_script = """
    <script>
    function highlightSource(el) {
        document.querySelectorAll('.massadir-card').forEach(c => c.style.backgroundColor = 'transparent');
        el.style.backgroundColor = '#ffeb3b';
    }
    function filterSources() {
        const kw = document.getElementById('liveSourceSearch').value.trim().toLowerCase();
        document.querySelectorAll('.source-row').forEach(row => {
            row.style.display = row.getAttribute('data-name').includes(kw) ? '' : 'none';
        });
    }
    function showBookCover(bookId) {
        const modal = document.getElementById('coverModal');
        const img = document.getElementById('coverImg');
        const load = document.getElementById('coverLoading');
        img.style.display = 'none'; load.style.display = 'block';
        document.getElementById('coverTitle').innerText = 'جاري التحميل...';
        modal.style.display = 'flex';
        fetch(`/api/source_attachment?book_id=${bookId}`).then(r => r.json()).then(res => {
            load.style.display = 'none';
            if (res && res.success) {
                document.getElementById('coverTitle').innerText = 'صورة غلاف: ' + res.title;
                img.src = `data:${res.mime};base64,${res.image}`;
                img.style.display = 'inline-block';
            } else {
                alert('لا توجد صورة غلاف.');
                modal.style.display = 'none';
            }
        });
    }
    </script>
    """
    return render_page_shell("MassadirBarnamaj", inner_html, "", extra_script)