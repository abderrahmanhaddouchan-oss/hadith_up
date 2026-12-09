import os
import webbrowser
from tkinter import filedialog, messagebox, simpledialog

class ExportManager:
    @staticmethod
    def export_records(records, file_type="word", section="all"):
        if not records:
            messagebox.showwarning("تنبيه", "لا توجد سجلات لتصديرها في النطاق المحدد.")
            return

        custom_name = simpledialog.askstring(
            "اسم الملف",
            "أدخل اسم الملف المراد تصديره:",
            initialvalue="الأحاديث"
        )
        if not custom_name or not custom_name.strip():
            return

        ext = ".doc" if file_type == "word" else ".html"
        file_types = [("ملف Word", "*.doc")] if file_type == "word" else [("ملف طباعة PDF/HTML", "*.html")]

        save_path = filedialog.asksaveasfilename(
            title="حفظ الملف المصدّر",
            defaultextension=ext,
            filetypes=file_types,
            initialfile=custom_name.strip()
        )
        if not save_path:
            return

        azz_wa_jall = '<span style="font-family:\'Traditional Arabic\'; font-weight:bold; font-size:18pt;">عَزَّ وَجَلَّ</span>'
        html_blocks = []

        for row in records:
            qitab = row.get("qitabtakhrij") or "---"
            raqm = row.get("raqmtakhrij") or "---"
            issnad = row.get("issnad") or "---"
            matn = row.get("matn") or "---"
            qoutub = row.get("qoutubtakhrij") or "---"

            hadith_text = row.get("hadith") or ""
            hadith_text = str(hadith_text).replace("K", "ﷺ").replace("G", azz_wa_jall)

            meta_line = f"كتاب الورود: {qitab} | رقم الحديث: {raqm} | الإسناد: {issnad} | المتن: {matn} | كتب التخريج: {qoutub}"
            html_blocks.append(f"""
                <div class='hadith-block'>
                    <div class='hadith-text'>{hadith_text}</div>
                    <div class='hadith-meta-footer'>{meta_line}</div>
                </div>
            """)

        print_script = "onload='window.print();'" if file_type == "pdf" else ""
        full_html = f"""<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' lang='ar' dir='rtl'>
        <head><meta charset='utf-8'><title>تصدير الأحاديث</title>
        <style>
            @page {{ size: A4; margin: 2cm; }}
            body {{ font-family: 'Traditional Arabic', 'Amiri', serif; text-align: justify; direction: rtl; }}
            .title-header {{ font-size: 20pt; color: #004d40; text-align: center; font-weight: bold; margin-bottom: 20px; }}
            .hadith-block {{ margin-bottom: 22px; padding-bottom: 10px; border-bottom: 1px dashed #ccc; }}
            .hadith-text {{ font-size: 16pt; color: #000000; font-weight: bold; line-height: 1.6; margin-bottom: 6px; }}
            .hadith-meta-footer {{ font-size: 11pt; color: #5d4037; line-height: 1.4; }}
        </style></head>
        <body {print_script}>
            <div class='title-header'>بسم الله الرحمن الرحيم</div>
            {''.join(html_blocks)}
        </body></html>"""

        with open(save_path, "w", encoding="utf-8") as f:
            f.write(full_html)

        if file_type == "pdf":
            webbrowser.open(f"file://{os.path.abspath(save_path)}")
        else:
            messagebox.showinfo("تم التصدير", f"تم حفظ ملف Word بنجاح في:\n{save_path}")