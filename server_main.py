import os
import json
import zlib
import struct
import subprocess
import threading
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, quote
from db_manager import DatabaseManager
from web_template import render_main_page, render_isnad_page, render_topics_page, render_sharh_page
from view_topics import render_topics_tree_view
from view_atraf import render_atraf_view
from view_takhrij import render_takhrij_view
from view_books import render_books_view
from view_rouat import render_rouat_view
from view_dirassatarqam import render_dirassatarqam_view
from view_tafssir import render_tafssir_view
from view_moulakhassattabouib import render_moulakhassattabouib_view
from view_massadir_barnamaj import render_massadir_barnamaj_view
from view_haoul_barnamaj import render_haoul_barnamaj_view
from view_taaliqat import render_taaliqat_view
from mobile_adapter import inject_mobile_support, render_mobile_home_page
from welcome import render_welcome_view
db = DatabaseManager()

class FastHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True

class HadithRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_html(self, html_str):
        html_str = inject_mobile_support(html_str)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html_str.encode("utf-8"))

    def _send_json(self, data):
        self.send_response(200)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        try:
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)
        
            if parsed.path in ("/favicon.png", "/favicon.ico"):
                w, h, rows = 64, 64, []
                for y in range(h):
                    r = bytearray()
                    for x in range(w):
                        dx, dy = min(x, w - 1 - x), min(y, h - 1 - y)
                        if dx < 6 and dy < 6 and (6 - dx)**2 + (6 - dy)**2 > 36:
                            r.extend((0, 0, 0, 0))
                        elif dx < 3 or dy < 3:
                            r.extend((255, 213, 79, 255))
                        elif 14 <= x <= 49 and 14 <= y <= 49:
                            if x in (31, 32): r.extend((0, 105, 92, 255))
                            elif y in (22, 29, 36, 43) and ((18 <= x <= 28) or (35 <= x <= 45)): r.extend((0, 137, 123, 255))
                            else: r.extend((255, 255, 255, 255))
                        else:
                            r.extend((0, 105, 92, 255))
                    rows.append(bytes(r))
                chk = lambda t, d: struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xffffffff)
                png = b"\x89PNG\r\n\x1a\n" + chk(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chk(b"IDAT", zlib.compress(b"".join(rows))) + chk(b"IEND", b"")
                self.send_response(200)
                self.send_header("Content-type", "image/png")
                self.end_headers()
                self.wfile.write(png)
                return
        
            if parsed.path == "/raoui_infobulle.js":
                js_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raoui_infobulle.js")
                if os.path.exists(js_path):
                    with open(js_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    self.send_response(200)
                    self.send_header("Content-type", "application/javascript; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(content.encode("utf-8"))
                    return
        
            if parsed.path == "/":
                section = next(iter(params.get("section", ["home"])))
                idx = int(next(iter(params.get("idx", ["0"]))))
                search_kw = next(iter(params.get("search", [""])))
                chahid_id = int(next(iter(params.get("chahid", ["0"]))))
                origin = next(iter(params.get("origin", [section])))
                back_idx = int(next(iter(params.get("back_idx", ["0"]))))
                if section == "MobileHome":
                    self._send_html(render_mobile_home_page())
                    return
                # 1. الشاشات ذوات القوائم والفهارس
                if section == "home":
                    self._send_html(render_welcome_view())
                    return
            
                if section == "Maouadiae":
                    self._send_html(render_topics_tree_view(
                        db.get_all_topics_tree(),
                        params.get("qitab", [""])[0],
                        params.get("bab", [""])[0],
                        params.get("farae", [""])[0]
                    ))
                    return
                elif section == "atraf":
                    self._send_html(render_atraf_view(db.get_atraf_list(), params.get("active_chahid", [""])[0]))
                    return
                elif section == "ArdQoutubTakhrij":
                    self._send_html(render_takhrij_view(db.get_takhrij_divisions(), params.get("takhrij_id", [""])[0]))
                    return
                elif section == "ArdQoutubHadith":
                    self._send_html(render_books_view(db.get_books_divisions(), params.get("book_id", [""])[0]))
                    return
                elif section == "rouathadith":
                    self._send_html(render_rouat_view(
                        db.get_rouat_list(50, 0),
                        params.get("raoui_link", [""])[0],
                        params.get("ch_raoui", [""])[0],
                        params.get("tl_raoui", [""])[0]
                    ))
                    return        
                elif section == "dirassatarqam":
                    self._send_html(render_dirassatarqam_view(db.get_dirassat_list(), params.get("active_dirassah", [""])[0]))
                    return
                elif section == "tafssir":
                    self._send_html(render_tafssir_view(db.get_tafssir_list()))
                    return
                elif section == "moulakhassattabouib":
                    self._send_html(render_moulakhassattabouib_view(
                        db.get_moulakhassat_tabouib_tree(),
                        params.get("active_book_id", [""])[0],
                        params.get("active_bab_id", [""])[0]
                    ))
                    return
                elif section == "MassadirBarnamaj":
                    self._send_html(render_massadir_barnamaj_view(db.get_massadir_list()))
                    return
                elif section == "HaoulBarnamaj":
                    rec, valid_idx, total = db.get_haoul_barnamaj(idx)
                    self._send_html(render_haoul_barnamaj_view(rec, valid_idx, total))
                    return
                elif section == "HandleTaaliqat":
                    self._send_html(render_taaliqat_view())
                    return

                # 2. شاشات عرض النصوص والأحاديث
                extra_params = {
                    "chahid": chahid_id,
                    "atraf_tartib": params.get("atraf_tartib", [""])[0] or (str(chahid_id) if section == "AtrafArd" else ""),
                    "qitab": params.get("qitab", [""])[0],
                    "bab": params.get("bab", [""])[0],
                    "farae": params.get("farae", [""])[0],
                    "takhrij_id": params.get("takhrij_id", [""])[0],
                    "book_id": params.get("book_id", [""])[0],
                    "active_dirassah": params.get("active_dirassah", [""])[0],
                    "raoui_link": params.get("raoui_link", [""])[0],
                    "ch_raoui": params.get("ch_raoui", [""])[0],
                    "ch_raouitl": params.get("ch_raouitl", [""])[0],
                    "tl_raoui": params.get("tl_raoui", [""])[0],
                    "tl_raouich": params.get("tl_raouich", [""])[0],
                    "active_sourah": params.get("active_sourah", [""])[0],
                    "active_book_id": params.get("active_book_id", [""])[0],
                    "active_bab_id": params.get("active_bab_id", [""])[0],
                    "return_to": params.get("return_to", [""])[0],
                }

                if section in ("Jamiaematn", "AssanidToroq", "Chaouahid"):
                    record, valid_idx, total, has_sharh = db.get_chahid_sub_data(section, chahid_id, idx)
                elif section in ("ArdMaoudouaeAlhadith", "QoutubAlhadithArd"):
                    record, valid_idx, total, has_sharh = db.get_topic_hadiths(extra_params["qitab"], extra_params["bab"], extra_params["farae"], idx)
                else:
                    record, valid_idx, total, has_sharh = db.get_hadith_data(section, idx, search_kw, extra_params)

                self._send_html(render_main_page(
                    section, record, valid_idx, total, search_kw, has_sharh,
                    chahid_id=chahid_id, origin=origin, back_idx=back_idx, extra_params=extra_params
                ))
            elif parsed.path == "/isnad":
                tartib = int(params.get("tartib", ["0"])[0])
                view_mode = params.get("mode", ["asanid"])[0]
                back_url = params.get("back", ["/?section=all&idx=0"])[0]
                record, asanid_list = db.get_hadith_isnad_details(tartib, view_mode)
                self._send_html(render_isnad_page(record, asanid_list, tartib, view_mode, back_url))

            elif parsed.path == "/api/find_hadith_raqm":
                bid = params.get("book_id", ["0"])[0]
                raqm = params.get("raqm", [""])[0]
                found_idx = db.get_hadith_index_by_raqm(bid, raqm)
                self._send_json({"idx": found_idx})
            elif parsed.path == "/topics":
                chahid_id = int(next(iter(params.get("chahid", ["0"]))))
                origin = next(iter(params.get("origin", ["all"])))
                back_idx = int(next(iter(params.get("back_idx", ["0"]))))
                search_kw = next(iter(params.get("search", [""])))
                atraf_tartib = next(iter(params.get("atraf_tartib", [""])))
                default_back = f"/?section={origin}&idx={back_idx}" + (f"&chahid={atraf_tartib}&atraf_tartib={atraf_tartib}" if origin == "AtrafArd" and atraf_tartib else "")
                back_url = next(iter(params.get("back", [default_back])))
                self._send_html(render_topics_page(
                    db.get_hadith_topics(chahid_id), chahid_id, back_url,
                    origin=origin, back_idx=back_idx, search_kw=search_kw, atraf_tartib=atraf_tartib
                ))
            elif parsed.path == "/api/raoui_takhrij":
                self._send_json(db.get_raoui_takhrij(int(params.get("raoui_id", ["0"])[0])))
            elif parsed.path == "/api/riouayat":
                self._send_json(db.get_riouayat_by_tartib(int(params.get("tartib", ["0"])[0])))
            elif parsed.path == "/api/rouat_wings":
                self._send_json(db.get_rouat_wings(int(params.get("raoui_id", ["0"])[0])))
            elif parsed.path == "/api/bayanat_raoui":
                self._send_json(db.get_bayanat_raoui(int(params.get("raoui_id", ["0"])[0])))
            elif parsed.path == "/api/search_rouat":
                self._send_json(db.get_rouat_list(100, 0, params.get("q", [""])[0]))
            elif parsed.path == "/api/lazy_rouat":
                self._send_json(db.get_rouat_list(50, int(params.get("offset", ["0"])[0])))
            elif parsed.path == "/api/source_attachment":
                self._send_json(db.get_source_attachment(int(params.get("book_id", ["0"])[0])))
            elif parsed.path == "/api/taaliqat":
                self._send_json(db.handle_taaliqat("get", {
                    "offset": params.get("offset", ["0"])[0],
                    "code": params.get("code", [""])[0]
                }))
            elif parsed.path == "/sharh":
                tartib = params.get("tartib", ["0"])[0]
                back_url = params.get("back", ["/?section=all&idx=0"])[0]
                row = db.get_sharh_with_hadith(tartib)
                self._send_html(render_sharh_page(row, back_url))

            elif parsed.path == "/export_sharh":
                row = db.get_sharh_with_hadith(params.get("tartib", ["0"])[0])
                file_type = params.get("type", ["word"])[0]
                if not row:
                    self.send_response(404); self.end_headers(); return
                hadith_text = DatabaseManager.format_symbols(row.get("hadith") or "")
                sharh_text = DatabaseManager.format_symbols(row.get("NassCharh") or row.get("nasscharh") or row.get("charhe") or "")
                meta = f"كتاب الورود: {row.get('qitabtakhrij') or '---'} | رقم الحديث: {row.get('raqmtakhrij') or '---'} | الإسناد: {row.get('issnad') or '---'} | المتن: {row.get('matn') or '---'} | كتب التخريج: {row.get('qoutubtakhrij') or '---'}"
                print_js = "onload='window.print();'" if file_type == "pdf" else ""
                doc_html = f"<html xmlns:o='urn:schemas-microsoft-com:office:office' xmlns:w='urn:schemas-microsoft-com:office:word' lang='ar' dir='rtl'><head><meta charset='utf-8'><style>body{{font-family:'Traditional Arabic',serif;direction:rtl;text-align:justify;}}.hadith{{font-size:16pt;font-weight:bold;margin-bottom:12px;}}.sharh{{font-size:14pt;font-weight:bold;background:#fff8e1;padding:10px;border-right:4px solid #e65100;margin-bottom:12px;}}</style></head><body {print_js}><h2 style='text-align:center;color:#004d40;'>بسم الله الرحمن الرحيم</h2><div class='hadith'>{hadith_text}</div><div class='sharh'>{sharh_text}</div><div style='font-size:11pt;color:#5d4037;'>{meta}</div></body></html>"
                self.send_response(200)
                if file_type == "word":
                    self.send_header("Content-type", "application/vnd.ms-word; charset=utf-8")
                    custom_name = params.get("filename", ["الحديث_والشرح"])[0].strip() or "الحديث_والشرح"
                    self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(custom_name + '.doc')}")
                else:
                    self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(doc_html.encode("utf-8"))

            elif parsed.path == "/export":
                section = params.get("section", ["all"])[0]
                start_num = int(params.get("start", ["1"])[0])
                end_num = int(params.get("end", ["1"])[0])
                file_type = params.get("type", ["word"])[0]
                search_kw = params.get("search", [""])[0]
                extra_params = {k: params.get(k, [""])[0] for k in ("chahid", "qitab", "bab", "farae", "takhrij_id", "book_id", "active_dirassah", "raoui_link", "ch_raoui", "ch_raouitl", "tl_raoui", "tl_raouich", "active_sourah", "active_book_id", "active_bab_id")}

                isnad_matn_sections = (
                    "QoullAlahadith", "QoutubHadithArd", "RouatHadithArd",
                    "RaouiChaikhArd", "RaouiTilmidArd", "DirassatHadithArd", "AssanidToroq"
                )
                records = db.get_export_records(section, start_num, end_num, search_kw, extra_params)
                blocks = []
                for r in records:
                    if section in isnad_matn_sections:
                        parts = [r.get("issnadaooual"), r.get("hadith"), r.get("issnadmoutabiae")]
                        raw_txt = " ".join(str(p).strip() for p in parts if p and str(p).strip())
                    else:
                        raw_txt = r.get("hadith") or ""
                    text = DatabaseManager.format_symbols(raw_txt) 
                    if section == "ArdMoulakhassatTabouib":
                     meta = f"الكتاب: {r.get('qitabtakhrij') or '---'} | الباب: {r.get('qoutubtakhrij') or '---'}"
                    elif section == "ArdTafssir" or bool(r.get("qouran")):
                       meta = f"اسم السورة: {r.get('qitabtakhrij') or '---'} | رقم الآية: {r.get('raqmtakhrij') or '---'}"
                    else:
                        meta = f"كتاب الورود: {r.get('qitabtakhrij') or '---'} | رقم الحديث: {r.get('raqmtakhrij') or '---'} | الإسناد: {r.get('issnad') or '---'} | المتن: {r.get('matn') or '---'} | كتب التخريج: {r.get('qoutubtakhrij') or '---'}"
                    blocks.append(f"<div style='margin-bottom:20px; border-bottom:1px dashed #ccc; padding-bottom:10px;'><div style='font-size:16pt; font-weight:bold;'>{text}</div><div style='font-size:11pt; color:#5d4037; margin-top:6px;'>{meta}</div></div>")

                print_js = "onload='window.print();'" if file_type == "pdf" else ""
                doc_html = f"<html lang='ar' dir='rtl'><head><meta charset='utf-8'><style>body{{font-family:'Traditional Arabic', Arial; direction:rtl; text-align:justify;}}</style></head><body {print_js}><h2 style='text-align:center; color:#004d40;'>بسم الله الرحمن الرحيم</h2>{''.join(blocks)}</body></html>"
                self.send_response(200)
                if file_type == "word":
                    self.send_header("Content-type", "application/vnd.ms-word; charset=utf-8")
                    custom_name = params.get("filename", ["البيانات_المصدرة"])[0].strip() or "البيانات_المصدرة"
                    self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(custom_name + '.doc')}")
                else:
                    self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(doc_html.encode("utf-8"))

        except Exception as _err:
            import traceback
            err_details = traceback.format_exc()
            err_html = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
            <body style="font-family:Arial;padding:20px;background:#fff3e0;direction:rtl;text-align:center;">
                <h3 style="color:#d32f2f;">حدث خطأ أثناء تحميل البيانات</h3>
                <p style="color:#333;font-weight:bold;">{str(_err)}</p>
                <a href="/?section=MobileHome" style="display:inline-block;margin:15px 0;padding:12px 25px;background:#00695c;color:#fff;text-decoration:none;border-radius:8px;font-weight:bold;">العودة للقائمة الرئيسية</a>
                <pre style="text-align:left;direction:ltr;background:#eee;padding:10px;border-radius:6px;overflow-x:auto;font-size:11px;">{err_details}</pre>
            </body></html>"""
            try:
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(err_html.encode("utf-8"))
            except Exception:
                pass

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/taaliqat":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}
            self._send_json(db.handle_taaliqat(body.get("action", ""), body))
def open_as_desktop_app(url):
    profile_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_profile")
    browser_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in browser_paths:
        if os.path.exists(path):
            subprocess.Popen([path, f"--app={url}", f"--user-data-dir={profile_dir}"])
            return
    webbrowser.open(url)
if __name__ == "__main__":
    port = 8766
    url = f"http://127.0.0.1:{port}/"
    server = FastHTTPServer(("127.0.0.1", port), HadithRequestHandler)
    threading.Timer(0.5, lambda: open_as_desktop_app(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()