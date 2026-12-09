import html
from db_manager import DatabaseManager
from ui_layout import render_page_shell

def render_haoul_barnamaj_view(record, current_idx, total_records):
    if record:
        r_low = {k.lower(): v for k, v in record.items()}
        title_val = html.escape(str(r_low.get("ounouan") or "---"))
        body_html = DatabaseManager.format_symbols(str(r_low.get("amali") or ""))
    else:
        title_val = "---"
        body_html = "<p style='text-align:center; color:#757575;'>لا توجد بيانات متاحة حالياً.</p>"

    prev_idx = max(0, current_idx - 1)
    next_idx = min(max(0, total_records - 1), current_idx + 1)
    last_idx = max(0, total_records - 1)
    counter_txt = f"{current_idx + 1} / {total_records}" if total_records > 0 else "0 / 0"

    inner_html = f"""
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <div style="background:#e0f2f1; border:2px solid #004d40; padding:10px 15px; border-radius:6px; text-align:center;">
            <span style="font-family:'Traditional Arabic', serif; font-size:1.6rem; font-weight:bold; color:#004d40;">{title_val}</span>
        </div>

        <div style="flex:1; border:2px solid #00796b; background:#fff; padding:20px; border-radius:6px; overflow-y:auto;">
            <div style="font-family:'Traditional Arabic', serif; font-size:1.55rem; font-weight:bold; line-height:1.85; color:#212121; text-align:justify;">
                {body_html}
            </div>
        </div>

        <div style="display:flex; justify-content:center; align-items:center; gap:8px; background:#f5f5f5; padding:8px; border-radius:6px; border:1px solid #ddd;">
            <a href="/?section=HaoulBarnamaj&idx=0" class="service-btn" style="background:#00796b;">|&lt;</a>
            <a href="/?section=HaoulBarnamaj&idx={prev_idx}" class="service-btn" style="background:#00796b;">&lt;</a>
            <div style="background:#e0f2f1; padding:6px 16px; border-radius:4px; border:1px solid #b2dfdb; font-weight:bold; color:#004d40;">
                {counter_txt}
            </div>
            <a href="/?section=HaoulBarnamaj&idx={next_idx}" class="service-btn" style="background:#00796b;">&gt;</a>
            <a href="/?section=HaoulBarnamaj&idx={last_idx}" class="service-btn" style="background:#00796b;">&gt;|</a>
        </div>
    </div>
    """
    return render_page_shell("HaoulBarnamaj", inner_html)