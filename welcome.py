from ui_layout import render_page_shell

WELCOME_HTML = """
<link rel="preconnect" href="https://googleapis.com">
<link rel="preconnect" href="https://gstatic.com" crossorigin>
<link href="https://googleapis.com" rel="stylesheet">

<style>
    .splash-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.8);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 9999;
        transition: opacity 0.5s ease;
    }
    .splash-box {
        background-color: #ffffff;
        padding: 35px 25px;
        border-radius: 15px;
        box-shadow: 0 15px 35px rgba(0,0,0,0.5);
        width: 90%;
        max-width: 550px;
        text-align: center;
        direction: rtl;
        font-family: 'Traditional Arabic', 'Amiri', serif;
        border-top: 8px solid #2e7d32;
        box-sizing: border-box;
    }
    .splash-box .basmala {
        font-size: 1.8rem;
        color: #1b5e20;
        margin-bottom: 20px;
        font-weight: bold;
    }
    .splash-box h2 {
        font-size: 1.9rem;
        color: #2e7d32;
        margin-bottom: 15px;
    }
    .splash-box h3 {
        font-size: 1.35rem;
        color: #333;
        line-height: 1.7;
        margin: 8px 0;
    }
    .splash-box .note {
        font-size: 1.3rem;
        color: #b71c1c;
        font-weight: bold;
        background-color: #ffebee;
        padding: 10px;
        border-radius: 5px;
        margin-top: 20px;
        line-height: 1.6;
    }
    .enter-btn {
        background-color: #2e7d32;
        color: white;
        border: none;
        padding: 12px 35px;
        font-size: 1.3rem;
        font-weight: bold;
        border-radius: 25px;
        cursor: pointer;
        margin-top: 25px;
        width: 100%;
        transition: background 0.3s;
        font-family: inherit;
    }
    .enter-btn:hover {
        background-color: #1b5e20;
    }
    @media (max-width: 480px) {
        .splash-box { padding: 25px 15px; }
        .splash-box .basmala { font-size: 1.4rem; }
        .splash-box h2 { font-size: 1.5rem; }
        .splash-box h3 { font-size: 1.15rem; line-height: 1.6; }
        .splash-box .note { font-size: 1.1rem; }
        .enter-btn { font-size: 1.1rem; padding: 10px; }
    }
</style>

<div class="splash-overlay" id="splashScreen">
    <div class="splash-box">
        <div class="basmala">بسم الله الرحمن الرحيم</div>
        <h2>مرحباً بكم في خدمات الحديث والآثار</h2>
        <h3>موسوعة شاملة ونافعة في الأطـراف والعزو والتخريج والمواضيع</h3>
        <h3>تشتمل على حوالي ثمانين 80 ألف حديث وبدون احتساب المكرر اثني عشر 12 ألف حديث</h3>
        <h3>اقتصرنا في هذه النسخة على تسعة عشر 19 ألف حديث من الكتب الستة، وبدون احتساب المكرر 5393 حديث، مسلسلة بدءا من الأسهل، المختصر الأول، ثم الثاني، ثم الثالث ثم الرابع، والجامع للمختصرات الأربع، وسندخل الباقي مع كل المكررات من الشواهد والمتابعات، ونوفر سائر الخدمات، قريبا إن شاء الله</h3>
        <div class="note">ضُمِّنت القرآن الكريم في المواضيع</div>
        <button class="enter-btn" onclick="closeSplash()">الدخول للموسوعة</button>
    </div>
</div>

<script>
    document.addEventListener("DOMContentLoaded", function() {
        var splash = document.getElementById('splashScreen');
        if (sessionStorage.getItem('splash_entered') === 'true') {
            if (splash) splash.style.display = 'none';
            if (window.innerWidth <= 850) {
                window.location.href = '/?section=MobileHome';
            }
        } else {
            if (splash) splash.style.display = 'flex';
        }
    });

    function closeSplash() {
        var splash = document.getElementById('splashScreen');
        if (splash) {
            splash.style.opacity = '0';
            sessionStorage.setItem('splash_entered', 'true');
            setTimeout(function() {
                splash.style.display = 'none';
                if (window.innerWidth <= 850) {
                    window.location.href = '/?section=MobileHome';
                }
            }, 500);
        }
    }
</script>
"""

def render_welcome_view():
    return render_page_shell("home", WELCOME_HTML)