import os
import re
import sys
import zlib
import hashlib
import sqlite3
import base64
import tempfile
import atexit

SECRET_KEY = b"TadhlilAlSiab_Secret_Key_2026_1028"

def _decrypt_db_bytes(enc_data: bytes) -> bytes:
    header = b"TADHLIL_ENC_V1"
    if not enc_data.startswith(header):
        raise ValueError("صيغة ملف قاعدة البيانات المشفرة غير صحيحة.")
    payload = enc_data[len(header):]
    key_stream = bytearray()
    counter = 0
    while len(key_stream) < len(payload):
        block = hashlib.sha256(SECRET_KEY + counter.to_bytes(4, "big")).digest()
        key_stream.extend(block)
        counter += 1
    compressed = bytes(a ^ b for a, b in zip(payload, key_stream[:len(payload)]))
    return zlib.decompress(compressed)

class DatabaseManager:
    def __init__(self):
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))

        # تحديد مجلد بيانات التطبيق الدائم (متوافق مع ويندوز وأندرويد)
        if "ANDROID_ARGUMENT" in os.environ:
            try:
                from android.storage import app_storage_path
                base_storage = app_storage_path()
            except Exception:
                base_storage = base_dir
            app_data = os.path.join(base_storage, "TadhlilAlSiab")
        else:
            app_data = os.path.join(os.getenv("LOCALAPPDATA") or base_dir, "TadhlilAlSiab")
        os.makedirs(app_data, exist_ok=True)

        enc_path = os.path.join(base_dir, "database", "hadith.enc")
        part1_path = os.path.join(base_dir, "database", "hadith.enc.part1")
        raw_path = os.path.join(base_dir, "database", "hadith.db")
        cached_db_path = os.path.join(app_data, "hadith_unpacked.db")

        if os.path.exists(enc_path) or os.path.exists(part1_path):
            # حساب الحجم الإجمالي سواء كان ملفاً واحداً أو أجزاء مقسمة
            if os.path.exists(enc_path):
                total_size = os.path.getsize(enc_path)
            else:
                total_size = 0
                idx = 1
                while os.path.exists(os.path.join(base_dir, "database", f"hadith.enc.part{idx}")):
                    total_size += os.path.getsize(os.path.join(base_dir, "database", f"hadith.enc.part{idx}"))
                    idx += 1

            stamp_file = os.path.join(app_data, "db_version.txt")
            need_unpack = True
            if os.path.exists(cached_db_path) and os.path.exists(stamp_file):
                with open(stamp_file, "r") as sf:
                    if sf.read().strip() == str(total_size):
                        try:
                            _tc = sqlite3.connect(cached_db_path)
                            if _tc.execute("PRAGMA quick_check;").fetchone()[0] == "ok":
                                need_unpack = False
                            _tc.close()
                        except Exception:
                            need_unpack = True

            if need_unpack:
                if os.path.exists(enc_path):
                    with open(enc_path, "rb") as f:
                        enc_bytes = f.read()
                else:
                    enc_bytes = bytearray()
                    idx = 1
                    while True:
                        p_file = os.path.join(base_dir, "database", f"hadith.enc.part{idx}")
                        if not os.path.exists(p_file):
                            break
                        with open(p_file, "rb") as pf:
                            enc_bytes.extend(pf.read())
                        idx += 1
                    enc_bytes = bytes(enc_bytes)

                decrypted = _decrypt_db_bytes(enc_bytes)
                with open(cached_db_path, "wb") as out_f:
                    out_f.write(decrypted)
                with open(stamp_file, "w") as sf:
                    sf.write(str(total_size))
            self.db_path = cached_db_path
        elif os.path.exists(raw_path):
            self.db_path = raw_path
        else:
            raise FileNotFoundError(f"لم يتم العثور على قاعدة البيانات في المسار:\n{enc_path}")

        self.notes_db_path = os.path.join(app_data, "taaliqat.db")
        
        self.section_conditions = {
            "moukhtassar1": "khidmatchaouahid.moukhtassar4 = 1",
            "moukhtassar2": "khidmatchaouahid.moukhtassar5 = 1 AND khidmatchaouahid.moukhtassar4 = 0",
            "moukhtassar3": "khidmatchaouahid.moukhtassar2 = 1 AND khidmatchaouahid.majmouaah1 = '1' AND khidmatchaouahid.moukhtassar4 = 0 AND khidmatchaouahid.moukhtassar5 = 0",
            "moukhtassar4": "khidmatchaouahid.moukhtassar2 = 1 AND (khidmatchaouahid.majmouaah1 IS NULL OR khidmatchaouahid.majmouaah1 = '')",
            "all": "khidmatchaouahid.moukhtassar2 = 1"
        }
        self._init_indexes()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_indexes(self):
        try:
            conn = self._get_conn()
            cur = conn.cursor()
            views = [
                """CREATE VIEW IF NOT EXISTS chouyoukh AS
                SELECT chouyyoukhtalamid.raouitl AS raouitl, chouyyoukhtalamid.raouich AS raoui,
                       rouat.raouitext AS raouich, chouyyoukhtalamid.adadouroud AS adadouroud
                FROM rouat JOIN chouyyoukhtalamid ON rouat.raoui = chouyyoukhtalamid.raouich;""",
                """CREATE VIEW IF NOT EXISTS chouyyoukhtalamid2 AS
                SELECT chouyyoukhtalamid.raouich AS raouich, chouyyoukhtalamid.raouitl AS raouitl,
                       chouyyoukhtalamid.raouitltext AS raouitltext, rouat.raouitext AS raouichtext,
                       chouyyoukhtalamid.mouaarrifriouayah AS mouaarrifriouayah,
                       chouyyoukhtalamid.adadouroud AS adadouroud, chouyyoukhtalamid.qoutubtakhrij AS qoutubtakhrij
                FROM rouat JOIN chouyyoukhtalamid ON rouat.raoui = chouyyoukhtalamid.raouich;""",
                """CREATE VIEW IF NOT EXISTS rouattakhrij AS
                SELECT rouattakhrij2.numero AS numero, rouat.raouitext AS raouitext,
                       rouattakhrij2.qitabtakhrij AS qitabtakhrij, rouattakhrij2.adadouroud AS adadouroud,
                       rouattakhrij2.raoui AS raoui
                FROM rouat JOIN rouattakhrij2 ON rouat.raoui = rouattakhrij2.raoui ORDER BY rouattakhrij2.numero;""",
                """CREATE VIEW IF NOT EXISTS rouattaabir AS
                SELECT rouattaabir2.numero AS numero, rouattaabir2.raouitaabir AS raouitaabir,
                       rouattaabir2.raoui AS raoui, rouattaabir2.tartibrouattaabir AS tartibrouattaabir,
                       rouattaabir2.qitabtakhrij AS qitabtakhrij, rouattaabir2.raqmtakhrij AS raqmtakhrij,
                       rouattaabir2.mouaarrifraoui AS mouaarrifraoui, rouat.raouitext AS raouitext,
                       rouat.tabaqa AS tabaqa, rouat.routba AS routba, rouat.idafat AS idafat,
                       rouat.mouqarrar AS mouqarrar, rouat.taadil AS taadil, rouat.taadil2 AS taadil2,
                       rouat.adadouroud AS adadouroud
                FROM rouat JOIN rouattaabir2 ON rouat.raoui = rouattaabir2.raoui ORDER BY rouattaabir2.numero;""",
                """CREATE VIEW IF NOT EXISTS riouayat AS
                SELECT chouyyoukhtalamid7.id AS numero, chouyyoukhtalamid2.raouitltext AS raouitltext,
                       chouyyoukhtalamid2.raouichtext AS raouichtext, chouyyoukhtalamid7.tartibriouayat AS tartibriouayat,
                       chouyyoukhtalamid2.qoutubtakhrij AS qoutoubtakhrij, chouyyoukhtalamid7.mouaarrifrouat AS mouaarrifrouat,
                       chouyyoukhtalamid2.raouitl AS raouitl, chouyyoukhtalamid2.raouich AS raouich,
                       chouyyoukhtalamid2.adadouroud AS adadouroud
                FROM chouyyoukhtalamid2 JOIN chouyyoukhtalamid7 ON chouyyoukhtalamid2.mouaarrifriouayah = chouyyoukhtalamid7.mouaarrifriouayah
                ORDER BY chouyyoukhtalamid7.id;""",
                """CREATE VIEW IF NOT EXISTS tartibchahid AS
                SELECT khidmatchaouahid.tartibchaouahid AS tartibchaouahid, MIN(khidmatchaouahid.chahid) AS chahid
                FROM khidmatchaouahid GROUP BY khidmatchaouahid.tartibchaouahid HAVING MIN(khidmatchaouahid.chahid) > 0;"""
            ]
            for v in views:
                cur.execute(v)

            indexes = [
                # 1. الفهارس غير المكررة (UNIQUE)
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_abouab_bab ON abouab(bab);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_abouabfr_farae ON abouabfr(farae);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_atrafarqam_tartib ON atrafarqam(tartib);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_bitaqatqoutub_qitab ON bitaqatqoutub(qitab);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_chtalamid_mriouayah ON chouyyoukhtalamid(mouaarrifriouayah);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_dirassatarqam_dirassah ON dirassatarqam(dirassah);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_khchaouahid_mchouahid ON khidmatchaouahid(mouaarrifchouahid);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_khmoutoun_tartib ON khidmatmoutoun(tartib);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_khmoutoun_tartibqoutub ON khidmatmoutoun(tartibqoutub);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_khrouat_mrouat ON khidmatrouat(mouaarrifrouat);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_qitabtakhrij_raqm ON qitabtakhrij(raqmqitabtakhrij);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_qoutub_qitab ON qoutub(qitab);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_qoutubchahid_mqout ON qoutubchahid(mouaarrifqout);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_rouat_raoui ON rouat(raoui);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_rouattaabir2_numero ON rouattaabir2(numero);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_rouattakhrij2_numero ON rouattakhrij2(numero);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_taabirrouat_numero ON taabirrouat(numero);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_taoudih_tartibcharh ON taoudih(tartibcharh);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_tafssir_mouaarrif ON tafssir(mouaarrif);",
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_u_tafssir_sourah ON tafssir(sourah);",

                # 2. الفهارس المكررة (Cادية)
                "CREATE INDEX IF NOT EXISTS idx_abouab_qitab ON abouab(qitab);",
                "CREATE INDEX IF NOT EXISTS idx_abouabfr_bab ON abouabfr(bab);",
                "CREATE INDEX IF NOT EXISTS idx_atrafarqam_chahid ON atrafarqam(chahid);",
                "CREATE INDEX IF NOT EXISTS idx_chtalamid_raouich ON chouyyoukhtalamid(raouich);",
                "CREATE INDEX IF NOT EXISTS idx_chtalamid_raouitl ON chouyyoukhtalamid(raouitl);",
                "CREATE INDEX IF NOT EXISTS idx_chtalamid7_mriouayah ON chouyyoukhtalamid7(mouaarrifriouayah);",
                "CREATE INDEX IF NOT EXISTS idx_chtalamid7_mrouat ON chouyyoukhtalamid7(mouaarrifrouat);",
                "CREATE INDEX IF NOT EXISTS idx_chtalamid7_tartibriouayat ON chouyyoukhtalamid7(tartibriouayat);",
                "CREATE INDEX IF NOT EXISTS idx_dirassah_tartibdirassah ON dirassah(tartibdirassah);",
                "CREATE INDEX IF NOT EXISTS idx_khchaouahid_tartib ON khidmatchaouahid(tartibchaouahid);",
                "CREATE INDEX IF NOT EXISTS idx_khchaouahid_chahid ON khidmatchaouahid(chahid);",
                "CREATE INDEX IF NOT EXISTS idx_khrouat_tartibrouat ON khidmatrouat(tartibrouat);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubchahid_qitab ON qoutubchahid(qitab);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubchahid_bab ON qoutubchahid(bab);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubchahid_farae ON qoutubchahid(farae);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubchahid_tartibqout ON qoutubchahid(tartibqout);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubchahid_chahidqout ON qoutubchahid(chahidqout);",
                "CREATE INDEX IF NOT EXISTS idx_qoutubtakhrij_raqm ON qoutubtakhrij(raqmqoutubqakhrij);",
                "CREATE INDEX IF NOT EXISTS idx_rouatissnad_raoui ON rouatissnad(raoui);",
                "CREATE INDEX IF NOT EXISTS idx_rouatissnad_tartibrouat ON rouatissnad(tartibrouat);",
                "CREATE INDEX IF NOT EXISTS idx_rouatissnad_mrouat ON rouatissnad(mouaarrifrouat);",
                "CREATE INDEX IF NOT EXISTS idx_rouattaabir2_tartib ON rouattaabir2(tartibrouattaabir);",
                "CREATE INDEX IF NOT EXISTS idx_rouattaabir2_raoui ON rouattaabir2(raoui);",
                "CREATE INDEX IF NOT EXISTS idx_rouattakhrij2_raoui ON rouattakhrij2(raoui);",
                "CREATE INDEX IF NOT EXISTS idx_taabirrouat_raoui ON taabirrouat(raoui);",
                "CREATE INDEX IF NOT EXISTS idx_ardtafssir_sourah ON ardtafssir(sourah);",

                # 3. الفهارس المكررة كثيراً ذات القيم القليلة
                "CREATE INDEX IF NOT EXISTS idx_dirassah_dirassah ON dirassah(dirassah);",
                "CREATE INDEX IF NOT EXISTS idx_khrouat_raqmissnad ON khidmatrouat(raqmissnadrouat);",
                "CREATE INDEX IF NOT EXISTS idx_khmoutoun_raqmmatn ON khidmatmoutoun(raqmmatn);",
                "CREATE INDEX IF NOT EXISTS idx_khmoutoun_raqmissnad ON khidmatmoutoun(raqmissnad);",
                "CREATE INDEX IF NOT EXISTS idx_khmoutoun_raqmqutub ON khidmatmoutoun(raqmqutubqakhrij);",
                "CREATE INDEX IF NOT EXISTS idx_khmoutoun_raqmqitab ON khidmatmoutoun(raqmqitabtakhrij);",

                # 4. فهارس مركبة إضافية لتسريع الشروط المزدوجة والترتيب
                "CREATE INDEX IF NOT EXISTS idx_comp_khchaouahid_m2_chahid ON khidmatchaouahid(moukhtassar2, chahid);",
                "CREATE INDEX IF NOT EXISTS idx_comp_rouatissnad_tm ON rouatissnad(tartibrouat, mouaarrifrouat, numero);",
                "CREATE INDEX IF NOT EXISTS idx_comp_qoutubchahid_qbf ON qoutubchahid(qitab, bab, farae);",
                "CREATE INDEX IF NOT EXISTS idx_comp_ardtafssir_sa ON ardtafssir(sourah, raqmayah);"
            ]
            for idx_sql in indexes:
                try:
                    cur.execute(idx_sql)
                except Exception:
                    pass
            cur.execute("ANALYZE;")

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"خطأ أثناء التهيئة: {e}")

    @staticmethod
    def clean_shakl(text):
        if not text:
            return ""
        return re.sub(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]', '', str(text))

    @staticmethod
    def format_symbols(text):
        if not text:
            return ""
        azz = '<span style="font-family:\'Traditional Arabic\', serif; font-weight:bold; font-size:20pt; color:#004d40;">عَزَّ وَجَلَّ</span>'
        return str(text).replace("K", "ﷺ").replace("G", azz)

    def _check_sharh(self, cur, record):
        if not record:
            return False
        tartib = str(record.get("exact_tartib") or record.get("tartib") or "").strip()
        if not tartib or tartib == "0":
            return False
        cur.execute("SELECT 1 FROM taoudih WHERE TRIM(CAST(tartibcharh AS TEXT)) = ? LIMIT 1", (tartib,))
        return cur.fetchone() is not None
    
    def get_chahid_availability(self, chahid_id):
        chahid_val = int(chahid_id or 0)
        if chahid_val <= 0:
            return False, False
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM khidmatchaouahid WHERE moukhtassar2 = 1 AND chahid = ?", (chahid_val,))
        has_jamiae = int(cur.fetchone()[0]) > 1
        cur.execute("SELECT COUNT(*) FROM khidmatchaouahid WHERE moukhtassar3 = 1 AND chahid = ?", (chahid_val,))
        has_chaouahid = int(cur.fetchone()[0]) > 1
        conn.close()
        return has_jamiae, has_chaouahid
    
    def _attach_rouat(self, cur, record):
        if record:
            t_val = int(record.get("exact_tartib") or record.get("tartib") or 0)
            if t_val > 0:
                cur.execute("SELECT * FROM rouattaabir WHERE tartibrouattaabir = ? ORDER BY numero ASC", (t_val,))
                record["qoull_rouat"] = [dict(r) for r in cur.fetchall()]
        return record
    
    def get_hadith_data(self, section="all", index=0, search_kw="", extra=None):
        extra = extra or {}
        conn = self._get_conn()
        cur = conn.cursor()
        total, record = 0, None

        if section == "search" and search_kw.strip():
            clean_kw = self.clean_shakl(search_kw.strip())
            cur.execute("""
                SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.*, khidmatchaouahid.*
                FROM khidmatmoutoun
                INNER JOIN khidmatchaouahid ON khidmatmoutoun.tartib = khidmatchaouahid.tartibchaouahid
                ORDER BY khidmatmoutoun.tartibqoutub ASC
            """)
            matched = [dict(r) for r in cur.fetchall() if clean_kw in self.clean_shakl(dict(r).get("hadith", ""))]
            total = len(matched)
            if total > 0:
                index = max(0, min(index, total - 1))
                record = matched[index]

        elif section in self.section_conditions:
            where = self.section_conditions[section]
            cur.execute(f"SELECT COUNT(*) FROM khidmatchaouahid WHERE {where}")
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute(f"""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.*, khidmatchaouahid.*
                    FROM khidmatchaouahid
                    INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib
                    WHERE {where}
                    ORDER BY khidmatchaouahid.mouaarrifchouahid ASC LIMIT 1 OFFSET ?
                """, (index,))
                row = cur.fetchone()
                record = dict(row) if row else None
        
        elif section == "QoullAlahadith":
            cur.execute("SELECT COUNT(*) FROM tartibchahid INNER JOIN khidmatmoutoun ON tartibchahid.tartibchaouahid = khidmatmoutoun.tartib")
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, tartibchahid.chahid AS chahid, khidmatmoutoun.*
                    FROM tartibchahid
                    INNER JOIN khidmatmoutoun ON tartibchahid.tartibchaouahid = khidmatmoutoun.tartib
                    ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?
                """, (index,))
                row = cur.fetchone()
                if row:
                    record = dict(row)
                    t_val = int(record.get("exact_tartib") or 0)
                    cur.execute("SELECT * FROM rouattaabir WHERE tartibrouattaabir = ? ORDER BY numero ASC", (t_val,))
                    record["qoull_rouat"] = [dict(r) for r in cur.fetchall()]
        
       
        else:
            record, index, total = self._get_special_hadith(cur, section, index, extra)

        has_sharh = self._check_sharh(cur, record)
        conn.close()
        return record, index, total, has_sharh
    def _get_special_hadith(self, cur, section, index, extra):
        total, record = 0, None
        if section == "AtrafArd":
            chahid = int(extra.get("chahid") or 0)
            cur.execute("SELECT COUNT(*) FROM khidmatchaouahid WHERE tartibchaouahid = ?", (chahid,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatchaouahid.*, khidmatmoutoun.*
                    FROM khidmatchaouahid INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib
                    WHERE khidmatchaouahid.tartibchaouahid = ? ORDER BY khidmatchaouahid.mouaarrifchouahid ASC LIMIT 1 OFFSET ?
                """, (chahid, index))
                row = cur.fetchone()
                record = dict(row) if row else None

        elif section == "TakhrijHadithArd":
            tid = int(extra.get("takhrij_id") or 0)
            cur.execute("SELECT COUNT(*) FROM khidmatchaouahid INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib WHERE khidmatmoutoun.raqmqutubqakhrij = ? AND khidmatchaouahid.moukhtassar2 = 1", (tid,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatchaouahid.*, khidmatmoutoun.*
                    FROM khidmatchaouahid INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib
                    WHERE khidmatmoutoun.raqmqutubqakhrij = ? AND khidmatchaouahid.moukhtassar2 = 1
                    ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?
                """, (tid, index))
                row = cur.fetchone()
                record = dict(row) if row else None

        elif section == "QoutubHadithArd":
            bid = int(extra.get("book_id") or 0)
            cur.execute("SELECT COUNT(*) FROM tartibchahid INNER JOIN khidmatmoutoun ON tartibchahid.tartibchaouahid = khidmatmoutoun.tartib WHERE khidmatmoutoun.raqmqitabtakhrij = ?", (bid,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, tartibchahid.chahid AS chahid, khidmatmoutoun.*
                    FROM tartibchahid INNER JOIN khidmatmoutoun ON tartibchahid.tartibchaouahid = khidmatmoutoun.tartib
                    WHERE khidmatmoutoun.raqmqitabtakhrij = ? ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?
                """, (bid, index))
                row = cur.fetchone()
                record = dict(row) if row else None
        elif section == "DirassatHadithArd":
            did = int(extra.get("active_dirassah") or 0)
            cur.execute("SELECT COUNT(*) FROM dirassah INNER JOIN khidmatmoutoun ON dirassah.tartibdirassah = khidmatmoutoun.tartib WHERE dirassah.dirassah = ?", (did,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, tartibchahid.chahid AS chahid, khidmatmoutoun.*
                    FROM dirassah INNER JOIN khidmatmoutoun ON dirassah.tartibdirassah = khidmatmoutoun.tartib
                    LEFT JOIN tartibchahid ON tartibchahid.tartibchaouahid = dirassah.tartibdirassah
                    WHERE dirassah.dirassah = ? ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?
                """, (did, index))
                row = cur.fetchone()
                #record = dict(row) if row else None
                if row:
                    record = dict(row)
                    t_val = int(record.get("exact_tartib") or 0)
                    cur.execute("SELECT * FROM rouattaabir WHERE tartibrouattaabir = ? ORDER BY numero ASC", (t_val,))
                    record["qoull_rouat"] = [dict(r) for r in cur.fetchall()]

        elif section == "RouatHadithArd":
            rid = int(extra.get("raoui_link") or 0)
            cur.execute("SELECT COUNT(khidmatmoutoun.tartib) FROM khidmatmoutoun INNER JOIN rouattaabir2 ON khidmatmoutoun.tartib = rouattaabir2.tartibrouattaabir WHERE rouattaabir2.raoui = ?", (rid,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("""
                    SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.*
                    FROM khidmatmoutoun INNER JOIN rouattaabir2 ON khidmatmoutoun.tartib = rouattaabir2.tartibrouattaabir
                    WHERE rouattaabir2.raoui = ? ORDER BY khidmatmoutoun.tartibqoutub, rouattaabir2.mouaarrifraoui ASC LIMIT 1 OFFSET ?
                """, (rid, index))
                row = cur.fetchone()
                record = dict(row) if row else None

        elif section in ("RaouiChaikhArd", "RaouiTilmidArd"):
            if section == "RaouiChaikhArd":
                p1, p2 = int(extra.get("ch_raoui") or 0), int(extra.get("ch_raouitl") or 0)
                where_r = "riouayat.raouich = ? AND riouayat.raouitl = ?"
            else:
                p1, p2 = int(extra.get("tl_raoui") or 0), int(extra.get("tl_raouich") or 0)
                where_r = "riouayat.raouitl = ? AND riouayat.raouich = ?"
            cur.execute(f"SELECT COUNT(*) FROM khidmatmoutoun INNER JOIN riouayat ON khidmatmoutoun.tartib = riouayat.tartibriouayat WHERE {where_r}", (p1, p2))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute(f"SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.* FROM khidmatmoutoun INNER JOIN riouayat ON khidmatmoutoun.tartib = riouayat.tartibriouayat WHERE {where_r} ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?", (p1, p2, index))
                row = cur.fetchone()
                record = dict(row) if row else None

        elif section == "ArdTafssir":
            sourah = str(extra.get("active_sourah") or "").strip()
            cur.execute("SELECT COUNT(*) FROM ardtafssir WHERE sourah = ?", (sourah,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute("SELECT sourah, tafssir, raqmayah FROM ardtafssir WHERE sourah = ? ORDER BY raqmayah ASC LIMIT 1 OFFSET ?", (sourah, index))
                row = cur.fetchone()
                if row:
                    r = dict(row)
                    record = {"qitabtakhrij": r.get("sourah"), "raqmtakhrij": r.get("raqmayah"), "hadith": r.get("tafssir"), "qoutubtakhrij": "القرآن", "qouran": 1}
        elif section == "ArdMoulakhassatTabouib":
            book_id, bab_id = int(extra.get("active_book_id") or 0), int(extra.get("active_bab_id") or 0)
            where_t, param_t = ("bab = ?", bab_id) if bab_id > 0 else ("qitab = ?", book_id)
            cur.execute(f"SELECT COUNT(*) FROM moulakhassatard WHERE {where_t}", (param_t,))
            total = int(cur.fetchone()[0])
            if total > 0:
                index = max(0, min(index, total - 1))
                cur.execute(f"SELECT * FROM moulakhassatard WHERE {where_t} ORDER BY numero ASC LIMIT 1 OFFSET ?", (param_t, index))
                row = cur.fetchone()
                if row:
                    r = dict(row)
                    num_val = int(r.get("numero") or 0)
                    
                    # محاولة جلب اسم الكتاب والباب مباشرة من ardmoulakhassat
                    cur.execute("SELECT qitab, bab FROM ardmoulakhassat WHERE numero = ? LIMIT 1", (num_val,))
                    row_ard = cur.fetchone()
                    
                    b_name = str(row_ard["qitab"]) if (row_ard and row_ard["qitab"]) else str(r.get("qitab") or "")
                    bab_name = str(row_ard["bab"]) if (row_ard and row_ard["bab"]) else str(r.get("bab") or "")
                    
                    # إذا كانت القيمة المسترجعة رقماً وليست نصاً، نجلب النص من جداول الفهارس
                    if b_name.isdigit():
                        cur.execute("SELECT qitab FROM moulakhassat WHERE numero = ? LIMIT 1", (int(b_name),))
                        rb = cur.fetchone()
                        if rb and rb["qitab"]: b_name = str(rb["qitab"])
                        
                    if bab_name.isdigit():
                        cur.execute("SELECT bab FROM moulakhassattabouib WHERE numero = ? LIMIT 1", (int(bab_name),))
                        rbab = cur.fetchone()
                        if rbab and rbab["bab"]: bab_name = str(rbab["bab"])

                    record = {
                        "qitabtakhrij": b_name or "---",
                        "qoutubtakhrij": bab_name or "---",
                        "hadith": r.get("charh") or "",
                        "qouran": 1
                    }
        if section in ("AtrafArd", "QoutubHadithArd", "RouatHadithArd", "RaouiChaikhArd", "RaouiTilmidArd", "DirassatHadithArd"):
            self._attach_rouat(cur, record)
        return record, index, total
    
    def get_hadith_index_by_raqm(self, book_id, raqm_takhrij):
        conn = self._get_conn()
        cur = conn.cursor()
        bid = int(book_id or 0)
        target = str(raqm_takhrij or "").strip()
        cur.execute("""
            SELECT khidmatmoutoun.raqmtakhrij
            FROM tartibchahid
            INNER JOIN khidmatmoutoun ON tartibchahid.tartibchaouahid = khidmatmoutoun.tartib
            WHERE khidmatmoutoun.raqmqitabtakhrij = ?
            ORDER BY khidmatmoutoun.tartibqoutub ASC
        """, (bid,))
        rows = cur.fetchall()
        conn.close()
        for idx, r in enumerate(rows):
            val = str(r["raqmtakhrij"] or "").strip()
            if val == target:
                return idx
        return -1
    
    def get_sharh_with_hadith(self, tartib):
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("SELECT taoudih.*, khidmatmoutoun.* FROM khidmatmoutoun INNER JOIN taoudih ON khidmatmoutoun.tartib = taoudih.tartibcharh WHERE TRIM(CAST(khidmatmoutoun.tartib AS TEXT)) = ? LIMIT 1", (str(tartib).strip(),))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_chahid_sub_data(self, sub_type, chahid_id, index=0):
        conn = self._get_conn()
        cur = conn.cursor()
        chahid_val = int(chahid_id or 0)
        conditions = {"Jamiaematn": "khidmatchaouahid.moukhtassar2 = 1 AND khidmatchaouahid.chahid = ?", "AssanidToroq": "khidmatchaouahid.chahid = ?", "Chaouahid": "khidmatchaouahid.moukhtassar3 = 1 AND khidmatchaouahid.chahid = ?"}
        where = conditions.get(sub_type)
        if not where or chahid_val <= 0:
            conn.close()
            return None, 0, 0, False
        cur.execute(f"SELECT COUNT(*) FROM khidmatchaouahid INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib WHERE {where}", (chahid_val,))
        total = int(cur.fetchone()[0])
        record, has_sharh = None, False
        if total > 0:
            index = max(0, min(index, total - 1))
            cur.execute(f"SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.*, khidmatchaouahid.* FROM khidmatchaouahid INNER JOIN khidmatmoutoun ON khidmatchaouahid.tartibchaouahid = khidmatmoutoun.tartib WHERE {where} ORDER BY khidmatchaouahid.mouaarrifchouahid ASC LIMIT 1 OFFSET ?", (chahid_val, index))
            row = cur.fetchone()
            record = dict(row) if row else None
            has_sharh = self._check_sharh(cur, record)
            
            # 🌟 الإضافة: جلب قائمة الرواة لمسار أسانيد الطرق مثل كل الأحاديث
            if record and sub_type == "AssanidToroq":
                t_val = int(record.get("exact_tartib") or 0)
                cur.execute("SELECT * FROM rouattaabir WHERE tartibrouattaabir = ? ORDER BY numero ASC", (t_val,))
                record["qoull_rouat"] = [dict(r) for r in cur.fetchall()]
            if record and sub_type in ("AssanidToroq", "Jamiaematn", "Chaouahid"):
                self._attach_rouat(cur, record)
        conn.close()
        return record, index, total, has_sharh        

    def get_hadith_isnad_details(self, tartib, view_mode="asanid"):
        conn = self._get_conn()
        cur = conn.cursor()
        tartib_val = int(tartib or 0)
        cur.execute("""
            SELECT khidmatmoutoun.*, khidmatrouat.* FROM khidmatrouat
            INNER JOIN khidmatmoutoun ON khidmatrouat.tartibrouat = khidmatmoutoun.tartib
            WHERE khidmatrouat.tartibrouat = ? ORDER BY khidmatrouat.mouaarrifrouat ASC
        """, (tartib_val,))
        asanid_rows = [dict(r) for r in cur.fetchall()]
        if not asanid_rows:
            cur.execute("SELECT * FROM khidmatmoutoun WHERE tartib = ? LIMIT 1", (tartib_val,))
            base = cur.fetchone()
            conn.close()
            return dict(base) if base else None, []

        hadith_record = next(iter(asanid_rows))
        if view_mode == "rouat":
            cur.execute("SELECT * FROM rouattaabir WHERE tartibrouattaabir = ? ORDER BY numero ASC", (tartib_val,))
            rouat_list = [dict(r) for r in cur.fetchall()]
            conn.close()
            return hadith_record, [{"issnad_title": "قائمة الرواة", "raqmissnad": 0, "rouat": rouat_list}]

        result = []
        for row in asanid_rows:
            m_rouat = int(row.get("mouaarrifrouat") or 0)
            cur.execute("""
                SELECT rouat.*, rouatissnad.* FROM rouat
                INNER JOIN rouatissnad ON rouat.raoui = rouatissnad.raoui
                WHERE rouatissnad.tartibrouat = ? AND rouatissnad.mouaarrifrouat = ?
                ORDER BY rouatissnad.numero ASC
            """, (tartib_val, m_rouat))
            result.append({
                "issnad_title": row.get("issnadrouat") or row.get("issnad") or "طريق غير مسمى",
                "raqmissnad": int(row.get("raqmissnadrouat") or row.get("raqmissnad") or 0),
                "rouat": [dict(r) for r in cur.fetchall()]
            })
        conn.close()
        return hadith_record, result

    def get_raoui_takhrij(self, raoui_id):
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("SELECT qitabtakhrij, adadouroud FROM rouattakhrij WHERE raoui = ? ORDER BY numero ASC", (int(raoui_id or 0),))
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_riouayat_by_tartib(self, tartib):
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT raouitltext, raouichtext, qoutoubtakhrij, adadouroud FROM riouayat WHERE tartibriouayat = ? ORDER BY numero ASC", (int(tartib or 0),))
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_hadith_topics(self, chahid_id):
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT qitab, qitabtext, bab, babtext, farae, faraetext, chahidqout FROM qoutubchahid WHERE chahidqout = ? ORDER BY qitab, bab", (int(chahid_id or 0),))
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_topic_hadiths(self, qitab, bab="", farae="", index=0):
        conn = self._get_conn()
        cur = conn.cursor()
        params = [str(qitab).strip()]
        where = "qoutubchahid.qitab = ?"
        if str(bab).strip():
            where += " AND qoutubchahid.bab = ?"
            params.append(str(bab).strip())
        if str(farae).strip():
            where += " AND qoutubchahid.farae = ?"
            params.append(str(farae).strip())
        cur.execute(f"SELECT COUNT(*) FROM qoutubchahid WHERE {where}", params)
        total = int(cur.fetchone()[0])
        record, has_sharh = None, False
        if total > 0:
            index = max(0, min(index, total - 1))
            cur.execute(f"SELECT khidmatmoutoun.tartib AS exact_tartib, khidmatmoutoun.*, qoutubchahid.* FROM khidmatmoutoun INNER JOIN qoutubchahid ON khidmatmoutoun.tartib = qoutubchahid.tartibqout WHERE {where} ORDER BY khidmatmoutoun.tartibqoutub ASC LIMIT 1 OFFSET ?", params + [index])
            row = cur.fetchone()
            record = dict(row) if row else None
            has_sharh = self._check_sharh(cur, record)
        conn.close()
        return record, index, total, has_sharh

    def get_all_topics_tree(self):
        conn = self._get_conn()
        cur = conn.cursor()
        books = [dict(r) for r in cur.execute("SELECT * FROM qoutub ORDER BY qitab ASC").fetchall()]
        abouab = [dict(r) for r in cur.execute("SELECT * FROM abouab ORDER BY bab ASC").fetchall()]
        farae = [dict(r) for r in cur.execute("SELECT * FROM abouabfr ORDER BY farae ASC").fetchall()]
        conn.close()
        f_map, a_map = {}, {}
        for f in farae: f_map.setdefault(str(f.get("bab") or ""), []).append(f)
        for a in abouab:
            bid = str(a.get("bab") or "")
            a_map.setdefault(str(a.get("qitab") or ""), []).append({"bab_id": bid, "bab_display": a.get("babtext") or bid, "branches": f_map.get(bid, [])})
        return [{"book_id": str(b.get("qitab") or ""), "book_display": b.get("qitabtext") or str(b.get("qitab") or ""), "abouab": a_map.get(str(b.get("qitab") or ""), [])} for b in books]

    def get_atraf_list(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT * FROM atrafarqam ORDER BY tartib ASC").fetchall()]
        conn.close()
        return rows

    def get_takhrij_divisions(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT * FROM qoutubtakhrij ORDER BY raqmqoutubqakhrij ASC").fetchall()]
        conn.close()
        return rows

    def get_books_divisions(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT qitabtakhrij, raqmqitabtakhrij FROM qitabtakhrij ORDER BY raqmqitabtakhrij ASC").fetchall()]
        conn.close()
        return rows

    def get_rouat_list(self, limit=50, offset=0, search=""):
        conn = self._get_conn()
        if search.strip():
            rows = [dict(r) for r in conn.execute("SELECT raouitext, raoui, COALESCE(adadouroud, 0) AS adadouroud FROM rouat WHERE raouitext LIKE ? ORDER BY adadouroud DESC LIMIT 100", (f"%{search.strip()}%",)).fetchall()]
        else:
            rows = [dict(r) for r in conn.execute("SELECT raouitext, raoui, COALESCE(adadouroud, 0) AS adadouroud FROM rouat ORDER BY adadouroud DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()]
        conn.close()
        return rows

    def get_rouat_wings(self, raoui_id):
        conn = self._get_conn()
        rid = int(raoui_id or 0)
        ch = [dict(r) for r in conn.execute("SELECT DISTINCT raouich, adadouroud, raoui, raouitl FROM chouyoukh WHERE raouitl = ? ORDER BY adadouroud DESC", (rid,)).fetchall()]
        ta = [dict(r) for r in conn.execute("SELECT DISTINCT raouitaabir, adadouroud, raoui FROM taabirrouat WHERE raoui = ? ORDER BY adadouroud DESC", (rid,)).fetchall()]
        tl = [dict(r) for r in conn.execute("SELECT DISTINCT raouitl, adadouroud, raoui, raouich FROM talamid WHERE raouich = ? ORDER BY adadouroud DESC", (rid,)).fetchall()]
        conn.close()
        return {"chouyoukh": ch, "taabir": ta, "talamida": tl}

    def get_bayanat_raoui(self, raoui_id):
        conn = self._get_conn()
        row = conn.execute("SELECT * FROM rouat WHERE raoui = ? LIMIT 1", (int(raoui_id or 0),)).fetchone()
        conn.close()
        return {k.lower(): v for k, v in dict(row).items()} if row else {"error": True}

    def get_dirassat_list(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT dirassahtext, dirassah FROM dirassatarqam ORDER BY dirassah ASC").fetchall()]
        conn.close()
        return rows

    def get_tafssir_list(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT mouaarrif, Sourah FROM tafssir ORDER BY mouaarrif ASC").fetchall()]
        conn.close()
        return rows

    def get_moulakhassat_tabouib_tree(self):
        conn = self._get_conn()
        books = [dict(r) for r in conn.execute("SELECT numero, qitab FROM moulakhassat ORDER BY numero ASC").fetchall()]
        babs = [dict(r) for r in conn.execute("SELECT numero, qitab, bab FROM moulakhassattabouib ORDER BY numero ASC").fetchall()]
        conn.close()
        b_map = {}
        for b in babs:
            b_map.setdefault(int(b.get("qitab") or 0), []).append(b)
        return [{"book_id": int(bk["numero"]), "book_title": bk["qitab"], "abouab": b_map.get(int(bk["numero"]), [])} for bk in books]

    def get_massadir_list(self):
        conn = self._get_conn()
        rows = [dict(r) for r in conn.execute("SELECT qitab, ismqitab, moussannif, tarikhouafat, darannachr, Idafat, sourah FROM bitaqatqoutub ORDER BY qitab ASC").fetchall()]
        conn.close()
        return rows

    def get_source_attachment(self, book_id):
        conn = self._get_conn()
        row = conn.execute("SELECT sourah, ismqitab FROM bitaqatqoutub WHERE qitab = ? LIMIT 1", (int(book_id or 0),)).fetchone()
        conn.close()
        if not row or not row["sourah"]:
            return {"success": False}
        raw = row["sourah"]
        if isinstance(raw, str):
            raw = bytes.fromhex(raw.strip()) if re.fullmatch(r'[0-9a-fA-F]+', raw.strip()) else raw.encode("latin1", errors="ignore")
        png_pos, jpg_pos = raw.find(b"\x89PNG\r\n\x1a\n"), raw.find(b"\xff\xd8\xff")
        clean_img, mime = (raw[png_pos:], "image/png") if png_pos != -1 else ((raw[jpg_pos:], "image/jpeg") if jpg_pos != -1 else (raw, "image/jpeg"))
        return {"success": True, "title": re.sub(r'<[^>]+>', '', str(row["ismqitab"] or "")), "mime": mime, "image": base64.b64encode(clean_img).decode("ascii")}

    def get_haoul_barnamaj(self, index=0):
        conn = self._get_conn()
        try:
            row_cnt = conn.execute("SELECT COUNT(*) FROM aamalifilbarnamaj").fetchone()
            total = int(row_cnt[0]) if row_cnt else 0
            record = None
            if total > 0:
                index = max(0, min(index, total - 1))
                row = conn.execute(
                    "SELECT numero, amali, tarikh, ounouan FROM aamalifilbarnamaj ORDER BY numero ASC LIMIT 1 OFFSET ?",
                    (index,)
                ).fetchone()
                record = dict(row) if row else None
        except Exception as e:
            print(f"Error in get_haoul_barnamaj: {e}")
            record, index, total = None, 0, 0
        finally:
            conn.close()
        return record, index, total

    def handle_taaliqat(self, action, data):
        conn = sqlite3.connect(self.notes_db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS taaliqat (id INTEGER PRIMARY KEY AUTOINCREMENT, qitab TEXT, taaliq TEXT, raqm TEXT, bab TEXT, tarikh DATETIME DEFAULT CURRENT_TIMESTAMP)")
        if action == "save":
            cur.execute("INSERT INTO taaliqat (qitab, taaliq, raqm, bab, tarikh) VALUES (?, ?, ?, ?, datetime('now', 'localtime'))", (data.get("qitab"), data.get("taaliq"), data.get("raqm"), data.get("bab")))
            conn.commit()
            conn.close()
            return {"success": True, "message": "تم حفظ تعليقكم بنجاح، شكراً لمساهمتكم!"}
        elif action == "get":
            row_tot = cur.execute("SELECT COUNT(*) FROM taaliqat").fetchone()
            total = int(row_tot[0]) if row_tot else 0
            offset = max(0, min(int(data.get("offset") or 0), max(0, total - 1)))
            row = cur.execute("SELECT rowid AS rid, qitab, taaliq, raqm, bab, tarikh FROM taaliqat ORDER BY tarikh ASC LIMIT 1 OFFSET ?", (offset,)).fetchone()
            conn.close()
            return {"total": total, "record": dict(row) if row else None}
        elif action == "delete":
            target = cur.execute("SELECT rowid FROM taaliqat ORDER BY tarikh ASC LIMIT 1 OFFSET ?", (int(data.get("offset") or 0),)).fetchone()
            if target:
                cur.execute("DELETE FROM taaliqat WHERE rowid = ?", (target[0],))
                conn.commit()
            conn.close()
            return {"success": True, "message": "تم حذف التعليق بنجاح."}
        conn.close()
        return {"success": False}

    def get_export_records(self, section, start_num, end_num, search_kw="", extra=None):
        extra = extra or {}
        results = []
        chahid_id = int(extra.get("chahid") or 0)
        start_idx = max(0, start_num - 1)
        count = max(1, (end_num - start_num) + 1)

        for idx in range(start_idx, start_idx + count):
            if section in ("Jamiaematn", "AssanidToroq", "Chaouahid"):
                rec, _, _, _ = self.get_chahid_sub_data(section, chahid_id, idx)
            elif section in ("ArdMaoudouaeAlhadith", "QoutubAlhadithArd"):
                rec, _, _, _ = self.get_topic_hadiths(
                    extra.get("qitab", ""), extra.get("bab", ""), extra.get("farae", ""), idx
                )
            else:
                rec, _, _, _ = self.get_hadith_data(section, idx, search_kw, extra)
            if rec:
                results.append(rec)
        return results