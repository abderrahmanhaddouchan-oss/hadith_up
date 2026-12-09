from ui_layout import render_page_shell

def render_taaliqat_view():
    inner_html = """
    <div style="height:100%; display:flex; flex-direction:column; gap:10px;">
        <h3 id="taaliqModalTitle" style="color:#e65100; text-align:center; border-bottom:2px solid #e65100; padding-bottom:6px; margin:0; font-size:1.05rem;">
            يرجى كتابة رقم الحديث إذا كان التعليق في الأحاديث، أو اسم الباب إذا كان التعليق في غير الأحاديث
        </h3>

        <div id="taaliqLockNotice" style="background:#fff3cd; color:#856404; padding:8px 14px; font-weight:bold; display:none; border-radius:4px; border:1px solid #ffeeba;">
            وضع مراجعة التعليقات (خاص بإدارة الموقع)
        </div>

        <div style="flex:1; background:#fff; border:1px solid #b2dfdb; border-radius:6px; padding:14px; display:flex; flex-direction:column; gap:10px; overflow-y:auto;">
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
                <div style="flex:2; min-width:200px;">
                    <label style="display:block; color:#5d4037; font-weight:bold; margin-bottom:4px;">اسم الكتاب <span style="color:red;">*</span></label>
                    <input type="text" id="taaliqQitab" placeholder="اكتب اسم الكتاب هنا..." style="width:100%; padding:8px; border:2px solid #b2dfdb; border-radius:5px; font-size:1rem; box-sizing:border-box; font-weight:bold;">
                </div>
                <div style="flex:1; min-width:140px;">
                    <label style="display:block; color:#5d4037; font-weight:bold; margin-bottom:4px;">الباب</label>
                    <input type="text" id="taaliqBab" placeholder="اسم الباب..." style="width:100%; padding:8px; border:2px solid #b2dfdb; border-radius:5px; font-size:1rem; box-sizing:border-box;">
                </div>
                <div style="flex:0.5; min-width:90px;">
                    <label style="display:block; color:#5d4037; font-weight:bold; margin-bottom:4px;">رقم الحديث</label>
                    <input type="text" id="taaliqRaqm" placeholder="رقم..." style="width:100%; padding:8px; border:2px solid #b2dfdb; border-radius:5px; font-size:1rem; box-sizing:border-box; text-align:center;">
                </div>
            </div>

            <div style="flex:1; display:flex; flex-direction:column; min-height:150px;">
                <label style="display:block; color:#5d4037; font-weight:bold; margin-bottom:4px;">نص التعليق <span style="color:red;">*</span></label>
                <div style="flex:1; border:2px solid #b2dfdb; border-radius:6px; display:flex; flex-direction:column; overflow:hidden;">
                    <div id="taaliqEditorToolbar" style="background:#e0f2f1; padding:6px; display:flex; gap:6px; border-bottom:1px solid #b2dfdb;">
                        <button type="button" onclick="execEditorCmd('bold')" style="font-weight:bold; padding:2px 8px; cursor:pointer;">B</button>
                        <button type="button" onclick="execEditorCmd('italic')" style="font-style:italic; padding:2px 8px; cursor:pointer;">I</button>
                        <button type="button" onclick="execEditorCmd('underline')" style="text-decoration:underline; padding:2px 8px; cursor:pointer;">U</button>
                        <button type="button" onclick="execEditorCmd('foreColor', '#b71c1c')" style="color:#b71c1c; font-weight:bold; padding:2px 6px; cursor:pointer;">أحمر</button>
                        <button type="button" onclick="execEditorCmd('foreColor', '#1b5e20')" style="color:#1b5e20; font-weight:bold; padding:2px 6px; cursor:pointer;">أخضر</button>
                    </div>
                    <div id="taaliqRichTextArea" contenteditable="true" style="flex:1; padding:12px; font-size:1.15rem; line-height:1.6; outline:none; overflow-y:auto; text-align:justify;"></div>
                </div>
            </div>

            <div id="taaliqDateDisplay" style="color:#757575; font-size:0.85rem; font-weight:bold; text-align:left;"></div>
        </div>

        <div style="background:#e0f2f1; padding:10px; border-radius:6px; border:1px solid #b2dfdb; display:flex; flex-direction:column; gap:8px;">
            <div id="adminTaaliqatControlRow" style="display:none; justify-content:space-between; align-items:center; border-bottom:1px dashed #80cbc4; padding-bottom:8px;">
                <div style="display:flex; align-items:center; gap:4px;">
                    <button type="button" onclick="navigateTaaliqRecord('first')" class="service-btn" style="background:#00796b; padding:4px 10px;">|&lt;</button>
                    <button type="button" onclick="navigateTaaliqRecord('prev')" class="service-btn" style="background:#00796b; padding:4px 10px;">&lt;</button>
                    <span id="taaliqModalCounter" style="font-weight:bold; color:#004d40; padding:0 8px; direction:ltr;">0 / 0</span>
                    <button type="button" onclick="navigateTaaliqRecord('next')" class="service-btn" style="background:#00796b; padding:4px 10px;">&gt;</button>
                    <button type="button" onclick="navigateTaaliqRecord('last')" class="service-btn" style="background:#00796b; padding:4px 10px;">&gt;|</button>
                </div>
                <div style="display:flex; gap:6px;">
                    <button type="button" onclick="exitAdminTaaliqatMode()" class="service-btn" style="background:#546e7a;">إغلاق المراجعة</button>
                    <button type="button" onclick="deleteUserTaaliqData()" class="service-btn" style="background:#d32f2f;">حذف التعليق</button>
                </div>
            </div>

            <div style="display:flex; justify-content:center; gap:12px;">
                <button type="button" id="btnSaveTaaliqAction" onclick="saveUserTaaliqatData()" class="service-btn" style="background:#1b5e20; min-width:180px;">حفظ التعليق</button>
                <button type="button" id="btnOpenAdminTaaliqat" onclick="openAdminTaaliqatWithCode()" class="service-btn" style="background:#004d40; min-width:180px;">الاطلاع على التعليقات</button>
            </div>
        </div>
    </div>
    """

    extra_script = """
    <script>
    let currentTaaliqOffset = 0, totalTaaliqRecords = 0, isNewTaaliqMode = true, activeAdminCode = "";

    function execEditorCmd(cmd, val = null) {
        if (isNewTaaliqMode) document.execCommand(cmd, false, val);
    }

    function openAdminTaaliqatWithCode() {
        loadAdminTaaliqatRecords();
    }

    function loadAdminTaaliqatRecords() {
        fetch(`/api/taaliqat?action=get&offset=0&code=${encodeURIComponent(activeAdminCode)}`)
            .then(r => r.json()).then(data => {
                totalTaaliqRecords = parseInt(data.total) || 0;
                if (totalTaaliqRecords > 0) {
                    document.getElementById('adminTaaliqatControlRow').style.display = 'flex';
                    document.getElementById('btnOpenAdminTaaliqat').style.display = 'none';
                    navigateTaaliqRecord('last');
                } else {
                    alert("لا توجد تعليقات محفوظة حالياً.");
                    exitAdminTaaliqatMode();
                }
            });
    }

    function exitAdminTaaliqatMode() {
        activeAdminCode = ""; isNewTaaliqMode = true; currentTaaliqOffset = 0;
        document.getElementById('taaliqModalTitle').innerText = "يرجى كتابة رقم الحديث إذا كان التعليق في الأحاديث، أو اسم الباب إذا كان التعليق في غير الأحاديث";
        document.getElementById('taaliqLockNotice').style.display = 'none';
        document.getElementById('taaliqDateDisplay').innerText = '';
        document.getElementById('adminTaaliqatControlRow').style.display = 'none';
        toggleFieldsLock(false);
        document.getElementById('taaliqQitab').value = '';
        document.getElementById('taaliqBab').value = '';
        document.getElementById('taaliqRaqm').value = '';
        document.getElementById('taaliqRichTextArea').innerHTML = '';
        document.getElementById('btnSaveTaaliqAction').style.display = 'inline-flex';
        document.getElementById('btnOpenAdminTaaliqat').style.display = 'inline-flex';
    }

    function toggleFieldsLock(locked) {
        document.getElementById('taaliqQitab').readOnly = locked;
        document.getElementById('taaliqBab').readOnly = locked;
        document.getElementById('taaliqRaqm').readOnly = locked;
        const area = document.getElementById('taaliqRichTextArea');
        area.contentEditable = !locked;
        area.style.backgroundColor = locked ? '#f5f5f5' : '#ffffff';
        document.getElementById('taaliqEditorToolbar').style.opacity = locked ? '0.5' : '1';
    }

    function navigateTaaliqRecord(dir) {
        if (activeAdminCode !== "" || totalTaaliqRecords === 0) return;
        isNewTaaliqMode = false;
        if (dir === 'first') currentTaaliqOffset = 0;
        else if (dir === 'last') currentTaaliqOffset = totalTaaliqRecords - 1;
        else if (dir === 'prev') currentTaaliqOffset = Math.max(0, currentTaaliqOffset - 1);
        else if (dir === 'next') currentTaaliqOffset = Math.min(totalTaaliqRecords - 1, currentTaaliqOffset + 1);

        fetch(`/api/taaliqat?action=get&offset=${currentTaaliqOffset}&code=${encodeURIComponent(activeAdminCode)}`)
            .then(r => r.json()).then(data => {
                totalTaaliqRecords = parseInt(data.total) || 0;
                const rec = data.record;
                if (!rec) return;
                document.getElementById('taaliqModalCounter').innerText = `${currentTaaliqOffset + 1} / ${totalTaaliqRecords}`;
                document.getElementById('taaliqModalTitle').innerText = "مراجعة السجلات خاص بإدارة الموقع";
                document.getElementById('taaliqLockNotice').style.display = 'block';
                document.getElementById('taaliqQitab').value = rec.qitab || '';
                document.getElementById('taaliqBab').value = rec.bab || '';
                document.getElementById('taaliqRaqm').value = rec.raqm || '';
                document.getElementById('taaliqRichTextArea').innerHTML = rec.taaliq || '';
                document.getElementById('taaliqDateDisplay').innerText = "تاريخ الإدخال: " + (rec.tarikh || '---');
                toggleFieldsLock(true);
                document.getElementById('btnSaveTaaliqAction').style.display = 'none';
            });
    }

    function saveUserTaaliqatData() {
        if (!isNewTaaliqMode) return;
        const qitab = document.getElementById('taaliqQitab').value.trim();
        const bab = document.getElementById('taaliqBab').value.trim();
        const raqm = document.getElementById('taaliqRaqm').value.trim();
        const taaliq = document.getElementById('taaliqRichTextArea').innerHTML.trim();
        if (!qitab || !taaliq || taaliq === '<br>' || taaliq === '<div><br></div>') {
            alert("يجب تعبئة حقل اسم الكتاب وحقل نص التعليق معاً!"); return;
        }
        fetch('/api/taaliqat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'save', qitab, bab, raqm, taaliq })
        }).then(r => r.json()).then(res => {
            alert(res.message);
            if (res.success) exitAdminTaaliqatMode();
        });
    }

    function deleteUserTaaliqData() {
        if (activeAdminCode !== "" || isNewTaaliqMode || totalTaaliqRecords === 0) return;
        if (!confirm("هل تريد حذف هذا التعليق نهائياً؟")) return;
        fetch('/api/taaliqat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'delete', offset: currentTaaliqOffset, code: activeAdminCode })
        }).then(r => r.json()).then(res => {
            alert(res.message);
            if (res.success) loadAdminTaaliqatRecords();
        });
    }
    </script>
    """
    return render_page_shell("HandleTaaliqat", inner_html, "", extra_script)