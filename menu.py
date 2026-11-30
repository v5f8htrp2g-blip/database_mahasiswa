import streamlit as st
import mysql.connector
import pandas as pd


def terapkan_tampilan():
    st.markdown(
        """
        <style>
        .stApp { background: #f5f8fc; }
        [data-testid="stHeader"] { background: transparent; }
        .block-container { max-width: 1200px; padding-top: 2rem; }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #edf4ff 0%, #f7faff 100%);
        }
        h1, h2, h3 { color: #17324d; letter-spacing: -0.02em; }
        div.stButton > button {
            border: 0;
            border-radius: 10px;
            background: #2864dc;
            color: white;
            font-weight: 600;
            transition: background 150ms ease, transform 150ms ease;
        }
        div.stButton > button:hover {
            background: #1d50b7;
            color: white;
            transform: translateY(-1px);
        }
        [data-testid="stTextInput"] input {
            border-radius: 9px;
            background: white;
        }
        [data-testid="stDataFrame"] {
            border: 1px solid #e3eaf3;
            border-radius: 12px;
            overflow: hidden;
        }
        [data-testid="stMetric"] {
            background: white;
            border: 1px solid #e3eaf3;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 5px 16px rgba(27, 55, 90, 0.05);
        }
        [data-testid="stAlert"] { border-radius: 12px; }
        .hero {
            background: linear-gradient(120deg, #1d4ed8, #0f766e);
            border-radius: 18px;
            color: white;
            margin: 0 0 22px;
            padding: 26px 30px;
        }
        .hero .eyebrow {
            color: #dbeafe;
            font-size: 0.8rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .hero h2 { color: white; margin: 8px 0; }
        .hero p { color: #eff6ff; margin: 0; }
        </style>
        """,
        unsafe_allow_html=True
    )


def tampilkan_data_mahasiswa(judul, keterangan, hanya_data_baru=False):
    st.title(judul)
    st.caption(keterangan)

    nim_data_baru = st.session_state.get("nim_mahasiswa_baru", [])
    db = None
    cursor = None
    try:
        db = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="data_mahasiswa"
        )
        cursor = db.cursor(dictionary=True)
        query = (
            "SELECT NIM AS nim, nama, `Progrm Studi` AS prodi, "
            "Semester AS semester, Email AS email FROM `data mahasiswa`"
        )
        parameter = ()
        if hanya_data_baru:
            if not nim_data_baru:
                query += " WHERE 1 = 0"
                st.info("Belum ada data baru yang ditambahkan pada sesi ini.")
            else:
                penanda = ", ".join(["%s"] * len(nim_data_baru))
                query += f" WHERE NIM IN ({penanda})"
                parameter = tuple(nim_data_baru)

        cursor.execute(query, parameter)
        data = pd.DataFrame(
            cursor.fetchall(),
            columns=["nim", "nama", "prodi", "semester", "email"]
        )
        judul_metrik = "Total Data Baru" if hanya_data_baru else "Total Mahasiswa"
        st.metric(judul_metrik, len(data))
        st.dataframe(data, width="stretch", hide_index=True)
    except mysql.connector.Error as error:
        st.error(f"Tidak dapat mengambil data mahasiswa: {error}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None and db.is_connected():
            db.close()


def ubah_data_mahasiswa():
    st.title("Ubah Data Mahasiswa")
    st.caption("Pilih data mahasiswa, lalu perbarui informasi yang ingin diubah.")

    db = None
    cursor = None
    try:
        db = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="data_mahasiswa"
        )
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT NIM AS nim, nama, `Progrm Studi` AS prodi, "
            "Semester AS semester, Email AS email FROM `data mahasiswa`"
        )
        mahasiswa = cursor.fetchall()
    except mysql.connector.Error as error:
        st.error(f"Tidak dapat mengambil data mahasiswa: {error}")
        return
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None and db.is_connected():
            db.close()

    if not mahasiswa:
        st.info("Belum ada data mahasiswa yang dapat diubah.")
        return

    data_per_nim = {data["nim"]: data for data in mahasiswa}
    nim_lama = st.selectbox(
        "Pilih mahasiswa",
        list(data_per_nim),
        format_func=lambda nim: f"{nim} - {data_per_nim[nim]['nama']}"
    )
    data = data_per_nim[nim_lama]

    with st.form(f"form_ubah_mahasiswa_{nim_lama}"):
        kolom_kiri, kolom_kanan = st.columns(2)
        with kolom_kiri:
            nim_baru = st.text_input("NIM", value=str(data["nim"]))
            nama = st.text_input("Nama", value=data["nama"] or "")
            prodi = st.text_input("Program Studi", value=data["prodi"] or "")
        with kolom_kanan:
            semester = st.text_input("Semester", value=str(data["semester"] or ""))
            email = st.text_input("Email", value=data["email"] or "")
        simpan = st.form_submit_button("Simpan Perubahan")

    if not simpan:
        return

    if not all(value.strip() for value in (nim_baru, nama, prodi, semester, email)):
        st.error("Semua kolom wajib diisi.")
        return
    if not nim_baru.strip().isdigit() or not 1 <= int(nim_baru.strip()) <= 2147483647:
        st.error("NIM harus berupa angka positif yang sesuai batas kolom database.")
        return

    nim_baru_int = int(nim_baru.strip())
    db = None
    cursor = None
    try:
        db = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password="",
            database="data_mahasiswa"
        )
        cursor = db.cursor()
        cursor.execute(
            "UPDATE `data mahasiswa` "
            "SET `NIM` = %s, `nama` = %s, `Progrm Studi` = %s, "
            "`Semester` = %s, `Email` = %s WHERE `NIM` = %s",
            (nim_baru_int, nama.strip(), prodi.strip(), semester.strip(),
             email.strip(), nim_lama)
        )
        db.commit()
        nim_data_baru = st.session_state["nim_mahasiswa_baru"]
        if nim_lama in nim_data_baru:
            nim_data_baru[nim_data_baru.index(nim_lama)] = nim_baru_int
        st.success("Data mahasiswa berhasil diperbarui.")
    except mysql.connector.Error as error:
        st.error(f"Gagal memperbarui data mahasiswa: {error}")
    finally:
        if cursor is not None:
            cursor.close()
        if db is not None and db.is_connected():
            db.close()


def tampilkan_menu():
    terapkan_tampilan()
    if "nim_mahasiswa_baru" not in st.session_state:
        st.session_state["nim_mahasiswa_baru"] = []

    st.sidebar.title("🎓 Mahasiswa")
    st.sidebar.caption("Sistem informasi akademik")

    ikon_menu = {
        "Beranda": "🏠 Beranda",
        "Daftar Data Mahasiswa": "📋 Daftar Data Mahasiswa",
        "Lihat Data": "🔍 Lihat Data",
        "Tambah Data Mahasiswa": "➕ Tambah Data Mahasiswa",
        "Ubah Data Mahasiswa": "✏️ Ubah Data Mahasiswa",
        "Logout": "🚪 Logout"
    }
    pilihan = st.sidebar.selectbox(
        "Pilih Menu",
        list(ikon_menu),
        format_func=lambda menu: ikon_menu[menu]
    )

    if pilihan == "Beranda":
        st.markdown(
            """
            <div class="hero">
                <div class="eyebrow">PORTAL AKADEMIK</div>
                <h2>Kelola Data Mahasiswa</h2>
                <p>Lihat dan tambahkan informasi mahasiswa dari satu tempat.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        username = st.session_state.get("username", "")
        st.success("Selamat datang" + (f", {username}" if username else "") + "!")

        jumlah_mahasiswa = None
        db = None
        cursor = None
        try:
            db = mysql.connector.connect(
                host="localhost",
                port=3306,
                user="root",
                password="",
                database="data_mahasiswa"
            )
            cursor = db.cursor()
            cursor.execute("SELECT COUNT(*) FROM `data mahasiswa`")
            jumlah_mahasiswa = cursor.fetchone()[0]
        except mysql.connector.Error as error:
            st.error(f"Tidak dapat mengambil ringkasan mahasiswa: {error}")
        finally:
            if cursor is not None:
                cursor.close()
            if db is not None and db.is_connected():
                db.close()

        kolom_total, kolom_baru = st.columns(2)
        if jumlah_mahasiswa is not None:
            kolom_total.metric("Total Mahasiswa", jumlah_mahasiswa)
        kolom_baru.metric(
            "Ditambahkan Sesi Ini",
            len(st.session_state["nim_mahasiswa_baru"])
        )
        st.info("Pilih menu di sebelah kiri untuk melihat atau menambahkan data.")

    elif pilihan == "Daftar Data Mahasiswa":
        tampilkan_data_mahasiswa(
            "Daftar Data Mahasiswa",
            "Data mahasiswa yang tersimpan di sistem."
        )

    elif pilihan == "Lihat Data":
        tampilkan_data_mahasiswa(
            "Data Mahasiswa Tersimpan",
            "Hanya menampilkan data yang ditambahkan melalui aplikasi pada sesi ini.",
            hanya_data_baru=True
        )

    elif pilihan == "Tambah Data Mahasiswa":
        st.title("Tambah Data Mahasiswa")
        st.caption("Isi formulir berikut untuk menyimpan data mahasiswa.")

        with st.form("form_tambah_mahasiswa", clear_on_submit=True):
            kolom_kiri, kolom_kanan = st.columns(2)
            with kolom_kiri:
                nim = st.text_input("NIM")
                nama = st.text_input("Nama")
                prodi = st.text_input("Program Studi")
            with kolom_kanan:
                semester = st.text_input("Semester")
                email = st.text_input("Email")
            simpan = st.form_submit_button("Simpan Data")

        if simpan:
            if not all(value.strip() for value in (nim, nama, prodi, semester, email)):
                st.error("Semua kolom wajib diisi.")
            elif (
                not nim.strip().isdigit()
                or not 1 <= int(nim.strip()) <= 2147483647
            ):
                st.error("NIM harus berupa angka positif yang sesuai batas kolom database.")
            else:
                db = None
                cursor = None
                try:
                    db = mysql.connector.connect(
                        host="localhost",
                        port=3306,
                        user="root",
                        password="",
                        database="data_mahasiswa"
                    )
                    cursor = db.cursor()
                    cursor.execute(
                        "INSERT INTO `data mahasiswa` "
                        "(`NIM`, `nama`, `Progrm Studi`, `Semester`, `Email`) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (int(nim.strip()), nama.strip(), prodi.strip(),
                         semester.strip(), email.strip())
                    )
                    db.commit()
                    st.session_state["nim_mahasiswa_baru"].append(int(nim.strip()))
                    st.success("Data mahasiswa berhasil ditambahkan.")
                except mysql.connector.Error as error:
                    st.error(f"Gagal menambahkan data mahasiswa: {error}")
                finally:
                    if cursor is not None:
                        cursor.close()
                    if db is not None and db.is_connected():
                        db.close()

    elif pilihan == "Ubah Data Mahasiswa":
        ubah_data_mahasiswa()

    elif pilihan == "Logout":
        st.session_state["login"] = False
        st.session_state["authenticated"] = False
        st.session_state["username"] = ""
        st.session_state["nim_mahasiswa_baru"] = []
        st.switch_page("login.py")


if __name__ == "__main__":
    st.set_page_config(
        page_title="Data Mahasiswa",
        page_icon="🎓",
        layout="wide"
    )
    if not st.session_state.get("authenticated"):
        st.switch_page("login.py")
    tampilkan_menu()