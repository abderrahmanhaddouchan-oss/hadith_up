import html
MOBILE_CSS_AND_UI = """
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<link rel="icon" type="image/png" href="/favicon.png">
<style>
    /* تنسيقات الحاسوب */
    .sidebar {
        width: 86px !important;
        padding: 4px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-between !important;
        gap: 3px !important;
    }
    .sidebar form {
        display: flex !important;
        flex-direction: column !important;
        gap: 3px !important;
        margin: 0 !important;
        flex: 2 !important;
    }
    .sidebar .search-box {
        flex: 1 !important;
        min-height: 0 !important;
        padding: 2px 4px !important;
        font-size: 0.75rem !important;
    }
    .sidebar .menu-btn {
        flex: 1 !important;
        min-height: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 2px 2px !important;
        margin-top: 0 !important;
        font-size: 0.72rem !important;
        white-space: nowrap !important;
    }

    .mobile-home-btn, .mobile-swipe-hint {
        display: none;
    }

    /* تنسيقات الهاتف والأجهزة اللوحية الصغيرة */
    @media (max-width: 850px) {
        body {
            height: auto !important;
            min-height: 100vh !important;
            overflow-y: auto !important;
            overflow-x: hidden !important;
            padding: 42px 8px 55px 8px !important;
        }

        .sidebar {
            display: none !important;
        }

        .hide-on-phone {
            display: none !important;
        }
        .mobile-home-btn {
            display: inline-flex !important;
            align-items: center;
            justify-content: center;
            position: fixed;
            z-index: 9999;
            background-color: #0d47a1;
            color: #ffffff !important;
            text-decoration: none;
            font-family: "Arial", sans-serif;
            font-weight: bold;
            font-size: 0.85rem;
            padding: 5px 12px;
            border-radius: 6px;
            box-shadow: 0 3px 8px rgba(0, 0, 0, 0.25);
            border: 1px solid #bbdefb;
        }
        .mobile-home-top-right { top: 8px; right: 8px; }
        .mobile-home-bottom-left { bottom: 8px; left: 8px; }

        .main-title {
            font-size: 0.95rem !important;
            padding: 6px 8px !important;
            margin-bottom: 6px !important;
            white-space: nowrap !important;
            overflow-x: auto !important;
            overflow-y: hidden !important;
            text-overflow: clip !important;
            text-align: right !important;
            -webkit-overflow-scrolling: touch !important;
        }
        .main-title::-webkit-scrollbar {
            display: none;
        }        

        .main-container {
            flex-direction: column !important;
            height: auto !important;
        }
        .display-area {
            padding: 8px !important;
            height: auto !important;
        }

        /* بطاقة البيانات العلوية المدمجة للهاتف */
        .mobile-meta-card {
            display: flex;
            flex-wrap: wrap;
            gap: 4px;
            background: #f1f8f7;
            border: 1px solid #b2dfdb;
            border-radius: 6px;
            padding: 5px;
            margin-bottom: 6px;
            font-size: 0.8rem;
            font-weight: bold;
        }
        .mobile-meta-item {
            flex: 1 1 30%;
            box-sizing: border-box;
            background: #fff;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 3px 4px;
            text-align: center;
        }
        .mobile-meta-item.full-row {
            flex: 1 1 100%;
        }
        .mobile-meta-label {
            color: #0000FF;
            margin-left: 3px;
        }

        /* صندوق نص الحديث بارتفاع ثابت وتمرير داخلي لحماية الأزرار */
        .hadith-panel {
            min-height: 300px !important;
            max-height: 64vh !important;
            overflow-y: scroll !important;
            -webkit-overflow-scrolling: touch !important;
            padding: 12px 14px !important;
            font-size: 21px !important;
            line-height: 1.65 !important;
        }

        /* شريط التلميح للتمرير الأفقي */
        .mobile-swipe-hint {
            display: flex !important;
            justify-content: space-between;
            align-items: center;
            background: #e8eaf6;
            color: #1a237e;
            font-size: 0.78rem;
            font-weight: bold;
            padding: 4px 10px;
            border-radius: 5px;
            margin-bottom: 5px;
            border: 1px solid #c5cae9;
        }

        /* حاوية التمرير الأفقي للمسارات الثلاثة بارتفاع واسع وشريط تمرير واضح */
        
        .mobile-swipe-wrapper {
            display: flex !important;
            flex-direction: row !important;
            overflow-x: auto !important;
            overflow-y: hidden !important;
            scroll-snap-type: x mandatory !important;
            -webkit-overflow-scrolling: touch !important;
            gap: 8px !important;
            height: 62vh !important;
            min-height: 300px !important;
            max-height: 62vh !important;
            margin-bottom: 8px !important;
        }
        .mobile-swipe-slide {
            display: block !important;
            flex: 0 0 100% !important;
            width: 100% !important;
            height: 62vh !important;
            max-height: 62vh !important;
            min-height: 300px !important;
            scroll-snap-align: start !important;
            box-sizing: border-box !important;
            overflow-y: scroll !important;
            overflow-x: hidden !important;
            -webkit-overflow-scrolling: touch !important;
            margin: 0 !important;
        }

        /* إظهار شريط التمرير (Scroll Bar) بوضوح على متصفحات الهواتف */
        .hadith-panel::-webkit-scrollbar,
        .mobile-swipe-slide::-webkit-scrollbar {
            width: 6px !important;
            display: block !important;
        }
        .hadith-panel::-webkit-scrollbar-track,
        .mobile-swipe-slide::-webkit-scrollbar-track {
            background: #e0f2f1 !important;
            border-radius: 4px !important;
        }
        .hadith-panel::-webkit-scrollbar-thumb,
        .mobile-swipe-slide::-webkit-scrollbar-thumb {
            background: #00796b !important;
            border-radius: 4px !important;
        }

        /* ضبط ارتفاع القوائم في المسارات ذوات القوائم */
        .display-area > div[style*="height:100%"] {
            height: auto !important;
        }
        .display-area div[style*="overflow-y:auto"]:not(.mobile-swipe-slide):not(.hadith-panel) {
            max-height: 52vh !important;
            overflow-y: auto !important;
        }

        /* أجنحة الرواة الأربعة */
        .wings-container {
            flex-direction: column !important;
            max-height: 56vh !important;
            overflow-y: auto !important;
            margin-bottom: 8px !important;
        }
        .wing-box {
            width: 100% !important;
            box-sizing: border-box !important;
            min-height: 150px !important;
            max-height: 180px !important;
            margin-bottom: 6px !important;
            flex-shrink: 0 !important;
        }

        /* شريط التنقل والأزرار السفلية والتصدير */
        .nav-bar {
            flex-wrap: wrap !important;
            gap: 4px !important;
            margin-bottom: 5px !important;
        }
        .services-row, .bottom-bar, .actions-bar, .footer {
            flex-wrap: wrap !important;
            gap: 4px !important;
        }
        .service-btn, .act-btn, .btn {
            flex: 1 1 45% !important;
            min-width: 105px !important;
            padding: 7px 5px !important;
            font-size: 0.82rem !important;
        }
        .export-panel {
            flex-wrap: wrap !important;
            gap: 4px !important;
        }

        .modal-box {
            width: 95% !important;
            height: 85vh !important;
            padding: 10px !important;
        }
    }
</style>       
  
<a href="/?section=MobileHome" class="mobile-home-btn mobile-home-top-right">الرئيسية</a>
<a href="/?section=MobileHome" class="mobile-home-btn mobile-home-bottom-left">الرئيسية</a>
<script>
window.addEventListener('DOMContentLoaded', function() {
    if (window.innerWidth <= 850) {
        // 1. تنسيق بطاقة البيانات العلوية
        const hBar = document.querySelector('.header-bar');
        const iRow = document.querySelector('.inputs-row');
        if (hBar && iRow) {
            const headers = Array.from(hBar.children);
            const inputs = Array.from(iRow.children);
            if (headers.length === inputs.length && headers.length > 0) {
                const card = document.createElement('div');
                card.className = 'mobile-meta-card';
                headers.forEach((h, idx) => {
                    const inp = inputs[idx];
                    const item = document.createElement('div');
                    const isWide = h.classList.contains('w-lg') || headers.length <= 2;
                    item.className = 'mobile-meta-item' + (isWide ? ' full-row' : '');
                    if (inp.style.backgroundColor) {
                        item.style.backgroundColor = inp.style.backgroundColor;
                        item.style.color = inp.style.color || '#000';
                    }
                    item.innerHTML = `<span class="mobile-meta-label">${h.innerText.trim()}:</span><span>${inp.innerText.trim()}</span>`;
                    card.appendChild(item);
                });
                hBar.style.display = 'none';
                iRow.style.display = 'none';
                hBar.parentNode.insertBefore(card, hBar);
            }
        }

        // 2. تفعيل التمرير الأفقي للمسارات الثلاثة
        // أ) مسار كل الأحاديث (نص الحديث أولاً يميناً، ثم الرواة عند السحب لليسار)
        const qoullBox = document.getElementById('hadithBox');
        if (qoullBox && qoullBox.parentElement && qoullBox.parentElement.children.length === 2 && !qoullBox.parentElement.classList.contains('display-area')) {
            const wrap = qoullBox.parentElement;
            const hint = document.createElement('div');
            hint.className = 'mobile-swipe-hint';
            hint.innerHTML = '<span>▶ نص الحديث</span><span>اسحب لليسار لعرض الرواة ◀</span>';
            wrap.parentNode.insertBefore(hint, wrap);
            wrap.classList.add('mobile-swipe-wrapper');
            Array.from(wrap.children).forEach(el => el.classList.add('mobile-swipe-slide'));
        }

        // ب) مساري عرض الإسناد وعرض الرواة وتعابيرهم (الرواة أولاً يميناً، ثم نص الحديث عند السحب لليسار)
        const isnadSplit = document.querySelector('.split-wrap');
        if (isnadSplit) {
            const rightPane = isnadSplit.querySelector('.right-pane'); // نص الحديث
            const leftPane = isnadSplit.querySelector('.left-pane');   // قائمة الرواة والأسانيد
            if (rightPane && leftPane) {
                const hint = document.createElement('div');
                hint.className = 'mobile-swipe-hint';
                hint.innerHTML = '<span>▶ الرواة والأسانيد</span><span>اسحب لليسار لعرض نص الحديث ◀</span>';
                isnadSplit.parentNode.insertBefore(hint, isnadSplit);

                // وضع الرواة أولاً (يميناً في RTL) ونص الحديث ثانياً (يساراً عند السحب)
                isnadSplit.insertBefore(leftPane, rightPane);
                isnadSplit.classList.add('mobile-swipe-wrapper');
                leftPane.classList.add('mobile-swipe-slide');
                rightPane.classList.add('mobile-swipe-slide');
            }
        }
    }
});
</script>
"""
def inject_mobile_support(html_content: str) -> str:
    if not html_content or "<body" not in html_content:
        return html_content
    infobulle_tag = '<script src="/raoui_infobulle.js"></script>\n'
    if "</body>" in html_content:
        html_content = html_content.replace("</body>", infobulle_tag + "</body>", 1)
    if "</head>" in html_content:
        return html_content.replace("</head>", MOBILE_CSS_AND_UI + "\n</head>", 1)
    return MOBILE_CSS_AND_UI + html_content

def render_mobile_home_page() -> str:
    menu_items = [
        ("atraf", "الأطراف", "#00796b"),
        ("Maouadiae", "المواضيع", "#00796b"),
        ("moukhtassar1", "مختصر أول", "#00897b"),
        ("moukhtassar2", "مختصر ثان", "#00897b"),
        ("moukhtassar3", "مختصر ثالث", "#00897b"),
        ("moukhtassar4", "مختصر رابع", "#00897b"),
        ("all", "جامع المختصر", "#00695c"),
        ("QoullAlahadith", "كل الأحاديث", "#004d40"),
        ("ArdQoutubTakhrij", "التخريج", "#00796b"),
        ("ArdQoutubHadith", "الكتب", "#00796b"),
        ("rouathadith", "الرواة", "#00796b"),
        ("dirassatarqam", "خدمات أخرى", "#00897b"),
        ("tafssir", "التفسير", "#00897b"),
        ("moulakhassattabouib", "ملخصات", "#00897b"),
        ("MassadirBarnamaj", "المصادر", "#5d4037"),
        ("HaoulBarnamaj", "مساعدة", "#5d4037"),
        ("HandleTaaliqat", "تعليق المستخدم", "#d84315"),
    ]
    cards = [
        f'<a href="/?section={key}&idx=0" class="home-card" style="background-color:{bg};">{html.escape(label)}</a>'
        for key, label, bg in menu_items
    ]

    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>&#x200F;تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</title>
<style>
    body {{
        font-family: "Arial", "Traditional Arabic", sans-serif;
        background-color: #f4fdfb;
        margin: 0; padding: 12px;
        direction: rtl;
    }}
    .title-box {{
        text-align: center;
        color: #0000FF;
        font-size: 1.15rem;
        font-weight: bold;
        padding: 10px;
        background-color: #e0f2f1;
        border-radius: 8px;
        border: 1px solid #b2dfdb;
        margin-bottom: 12px;
    }}
    .search-card {{
        background: #ffffff;
        padding: 10px;
        border-radius: 8px;
        border: 1px solid #b2dfdb;
        margin-bottom: 12px;
        display: flex;
        gap: 6px;
    }}
    .search-input {{
        flex: 1;
        padding: 9px;
        border: 2px solid #004d40;
        border-radius: 6px;
        font-size: 1rem;
    }}
    .search-btn {{
        background-color: #0d47a1;
        color: #fff;
        border: none;
        padding: 0 18px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 1rem;
        cursor: pointer;
    }}
    .grid-menu {{
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 8px;
    }}
    .home-card {{
        color: #ffffff;
        text-decoration: none;
        padding: 14px 8px;
        border-radius: 8px;
        text-align: center;
        font-weight: bold;
        font-size: 1.05rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.12);
    }}
</style>
</head>
<body>
    <div class="title-box">تذليل الصعاب وتقريب البعاد في خدمات الحديث والآثار</div>
    <form method="GET" action="/" class="search-card">
        <input type="hidden" name="section" value="search">
        <input type="text" name="search" class="search-input" placeholder="ابحث في الأحاديث هنا...">
        <button type="submit" class="search-btn">بحث</button>
    </form>
    <div class="grid-menu">
        {''.join(cards)}
    </div>
</body>
</html>"""