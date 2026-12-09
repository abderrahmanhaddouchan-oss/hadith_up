import html
from urllib.parse import quote

def get_sidebar_html(active_section="", search_kw=""):
    menu_items = [
        ("atraf", "الأطراف"),
        ("Maouadiae", "المواضيع"),
        ("moukhtassar1", "مختصر أول"),
        ("moukhtassar2", "مختصر ثان"),
        ("moukhtassar3", "مختصر ثالث"),
        ("moukhtassar4", "مختصر رابع"),
        ("all", "جامع المختصر"),
        ("QoullAlahadith", "كل الأحاديث"),
        ("ArdQoutubTakhrij", "التخريج"),
        ("ArdQoutubHadith", "الكتب"),
        ("rouathadith", "الرواة"),
        ("dirassatarqam", "خدمات أخرى"),
        ("tafssir", "التفسير"),
        ("moulakhassattabouib", "ملخصات"),
        ("MassadirBarnamaj", "المصادر"),
        ("HaoulBarnamaj", "مساعدة"),
    ]
    links = []
    for key, label in menu_items:
        cls = "active-yellow" if active_section == key else ""
        links.append(f'<a href="/?section={key}&idx=0" class="menu-btn {cls}">{label}</a>')

    taaliq_cls = "active-yellow" if active_section == "HandleTaaliqat" else ""
    links.append(
        f'<a href="/?section=HandleTaaliqat" class="menu-btn {taaliq_cls}" '
        f'style="background-color:#d84315; margin-top:4px;">تعليق المستخدم</a>'
    )

    search_cls = "active-yellow" if active_section == "search" else ""
    return f"""
    <div class="sidebar">
        <form method="GET" action="/" style="display:flex; flex-direction:column; gap:5px; margin:0;">
            <input type="hidden" name="section" value="search">
            <input type="text" name="search" class="search-box" placeholder="ابحث هنا..." value="{html.escape(search_kw)}">
            <button type="submit" class="menu-btn {search_cls}" style="background-color:#00796b;">بحث</button>
        </form>
        {''.join(links)}
    </div>
    """
def render_page_shell(active_section, inner_html, extra_head="", extra_script="", search_kw=""):
    sidebar = "" if active_section in ("QoullAlahadith", "AssanidToroq") else get_sidebar_html(active_section, search_kw)
    # إخفاء القائمة الجانبية في الحاسوب لمساري كل الأحاديث وأسانيد الطرق
    if active_section in ("QoullAlahadith", "AssanidToroq"):
        extra_head += """
        <style>
            @media (min-width: 851px) {
                .sidebar { display: none !important; }
            }
        </style>
        """
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>&#x200F;تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</title>
<style>
    body {{
        font-family: "Arial", "Traditional Arabic", sans-serif;
        background-color: #f4fdfb;
        margin: 0; padding: 6px 12px;
        height: 100vh; display: flex; flex-direction: column;
        box-sizing: border-box; overflow: hidden;
    }}
    .main-title {{
        text-align: center; color: #0000FF; font-size: 1.2rem; font-weight: bold;
        margin-bottom: 6px; padding: 6px; background-color: #e0f2f1;
        border-radius: 6px; border: 1px solid #b2dfdb; flex-shrink: 0;
    }}
    .main-container {{ display: flex; flex: 1; gap: 10px; min-height: 0; }}
    .sidebar {{
        background-color: #e0f2f1; padding: 5px; border-radius: 8px;
        width: 100px; display: flex; flex-direction: column; justify-content: space-between; gap: 3px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08); flex-shrink: 0; overflow-y: auto;
    }}
    
    .search-box {{
        width: 100%; padding: 5px; border: 2px solid #004d40;
        border-radius: 5px; font-size: 0.85rem; box-sizing: border-box;
    }}
    .menu-btn {{
        background-color: #00897b; color: white; border: none; padding: 4px 4px;
        font-size: 0.85rem; font-weight: bold; border-radius: 5px;
        cursor: pointer; text-align: center; text-decoration: none; flex: 1; display: flex; align-items: center; justify-content: center; display: block;
    }}
    .menu-btn:hover {{ background-color: #004d40; }}
    .active-yellow {{ background-color: #ffeb3b !important; color: #000 !important; border: 1px solid #fbc02d; }}
    .display-area {{
        flex: 1; background-color: #fff; padding: 10px 14px;
        border-radius: 8px; box-shadow: 0 3px 8px rgba(0,0,0,0.06);
        display: flex; flex-direction: column; min-width: 0; min-height: 0;
    }}
    .service-btn {{
        background-color: #00897b; color: white; border: none;
        padding: 7px 14px; font-weight: bold; font-size: 0.9rem;
        border-radius: 4px; cursor: pointer; display: inline-flex;
        align-items: center; justify-content: center; text-decoration: none;
    }}
    .service-btn:hover {{ background-color: #00695c; }}
</style>
{extra_head}
</head>
<body>
<div class="main-title">تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</div>
<div class="main-container">
    {sidebar}
    <div class="display-area">
        {inner_html}
    </div>
</div>
{extra_script}
</body>
</html>"""