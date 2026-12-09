(function () {
    // 1. إنشاء عنصر الفقاعة المنبثقة (Infobulle)
    const tooltip = document.createElement('div');
    tooltip.id = 'raouiSmartInfobulle';
    tooltip.style.cssText = `
        position: fixed;
        display: none;
        background-color: #ECECEC;
        color: #0000FF;
        padding: 7px 12px;
        border-radius: 6px;
        font-family: "Arial", "Traditional Arabic", sans-serif;
        font-size: 14px;
        font-weight: bold;
        line-height: 1.5;
        max-width: 320px;
        word-wrap: break-word;
        white-space: normal;
        z-index: 999999;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
        border: 1px solid #4db6ac;
        pointer-events: none;
        direction: rtl;
        text-align: right;
    `;
    document.body.appendChild(tooltip);

    // 2. دالة التحقق الذكي: هل يختفي جزء من النص فعلاً؟
    function isTextClipped(el) {
        if (!el) return false;
        // فحص العنصر نفسه أولاً (مثل حقل input أو span أو عنوان الموسوعة)
        if (el.scrollWidth > el.clientWidth + 1) return true;

        // فحص العناصر النصية الداخلية إن كان المؤشر على السطر الحاوي
        const innerNodes = el.querySelectorAll('span, div, input');
        for (let i = 0; i < innerNodes.length; i++) {
            if (innerNodes[i].scrollWidth > innerNodes[i].clientWidth + 1) {
                return true;
            }
        }
        return false;
    }

    // 3. استخراج النص الكامل للعنصر المستهدف مباشرة
    function getFullText(el) {
        if (el.tagName === 'INPUT') return el.value.trim();
        // إذا كان العنصر نفسه هو span أو w-lg نأخذ نصه مباشرة
        if (el.matches('span, .w-lg, .subform-raoui-name, .raoui-name-scroll, .raoui-taadil-scroll')) {
            return el.innerText.trim();
        }
        const span = el.querySelector('span:first-child, .subform-raoui-name, .raoui-name-scroll');
        if (span && span.innerText.trim()) return span.innerText.trim();
        return (el.getAttribute('title') || el.innerText || '').trim();
    }

    // 4. تحديد العناصر المستهدفة بدقة
    const SELECTORS = [
        '.encyclopedia-title-text',
        '.main-title',
        '.subform-raoui-name',
        '.raoui-name-scroll',
        '.raoui-taadil-scroll',
        '.subform-raoui-row input',
        '.wing-row',
        '.local-li-item > div',
        '.inputs-row input',
        '.inputs-row .w-lg'
    ].join(', ');

    function showTooltip(target, clientX, clientY) {
        // 🛑 الشرط الحاسم: إذا كان النص ظاهراً بالكامل ولم يختفِ منه شيء، نخرج فوراً
        if (!isTextClipped(target)) {
            tooltip.style.display = 'none';
            return;
        }

        const text = getFullText(target);
        if (!text || text === '---') return;

        tooltip.innerText = text;
        tooltip.style.display = 'block';

        // ضبط الموقع بحيث لا يخرج عن حدود الشاشة
        const rect = tooltip.getBoundingClientRect();
        let left = clientX - rect.width / 2;
        let top = clientY - rect.height - 14;

        if (left < 8) left = 8;
        if (left + rect.width > window.innerWidth - 8) left = window.innerWidth - rect.width - 8;
        if (top < 8) top = clientY + 18;

        tooltip.style.left = left + 'px';
        tooltip.style.top = top + 'px';
    }

    // 5. أحداث الحاسوب (مرور الماوس)
    document.addEventListener('mouseover', function (e) {
        const target = e.target.closest(SELECTORS);
        if (target) {
            showTooltip(target, e.clientX, e.clientY);
        }
    });

    document.addEventListener('mousemove', function (e) {
        if (tooltip.style.display === 'block') {
            const target = e.target.closest(SELECTORS);
            if (!target) {
                tooltip.style.display = 'none';
                return;
            }
            const rect = tooltip.getBoundingClientRect();
            let left = e.clientX - rect.width / 2;
            let top = e.clientY - rect.height - 14;
            if (left < 8) left = 8;
            if (left + rect.width > window.innerWidth - 8) left = window.innerWidth - rect.width - 8;
            if (top < 8) top = e.clientY + 18;
            tooltip.style.left = left + 'px';
            tooltip.style.top = top + 'px';
        }
    });

    document.addEventListener('mouseout', function (e) {
        const target = e.target.closest(SELECTORS);
        if (target) {
            tooltip.style.display = 'none';
        }
    });

    // 6. أحداث الهاتف (اللمس)
    let touchTimer = null;
    document.addEventListener('touchstart', function (e) {
        const target = e.target.closest(SELECTORS);
        if (target && isTextClipped(target)) {
            const touch = e.touches[0];
            showTooltip(target, touch.clientX, touch.clientY);
            clearTimeout(touchTimer);
            touchTimer = setTimeout(() => {
                tooltip.style.display = 'none';
            }, 3000);
        } else {
            tooltip.style.display = 'none';
        }
    }, { passive: true });
})();