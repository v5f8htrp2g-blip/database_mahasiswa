import streamlit as st
import mysql.connector
import menu

st.set_page_config(
    page_title="Data Mahasiswa",
    page_icon="🎓",
    layout="wide"
)
st.markdown(
    """
    <style>
    .stApp { background: #f5f8fc; }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1050px; padding-top: 2.5rem; }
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
    </style>
    """,
    unsafe_allow_html=True
)

# Mengecek status login
if "login" not in st.session_state:
    st.session_state["login"] = False

# =====================
# HALAMAN LOGIN
# =====================

if not st.session_state["login"]:

    st.title("🎓 Sistem Data Mahasiswa")
    st.caption("Kelola informasi mahasiswa dengan mudah.")

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    # LOGIN
    if pilihan == "Login":

        st.subheader("Login Pengguna")
        st.caption("Masuk menggunakan akun yang sudah terdaftar.")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Masuk"):
            if not username.strip() or not password:
                st.error("Username dan password wajib diisi.")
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
                        "SELECT 1 FROM users WHERE username = %s AND password = %s LIMIT 1",
                        (username.strip(), password)
                    )

                    if cursor.fetchone():
                        st.session_state["login"] = True
                        st.session_state["username"] = username.strip()
                        st.rerun()
                    else:
                        st.error("Username atau password salah. Coba lagi atau daftar akun baru.")
                except mysql.connector.Error as error:
                    st.error(f"Tidak dapat memproses login: {error}")
                finally:
                    if cursor is not None:
                        cursor.close()
                    if db is not None and db.is_connected():
                        db.close()

    # REGISTER
    elif pilihan == "Register":

        st.subheader("Pendaftaran Pengguna Baru")
        st.caption("Lengkapi data di bawah untuk membuat akun.")
        st.markdown(":red[Semua kolom wajib diisi.]")

        nama = st.text_input("Nama *")
        no_hp = st.text_input("No. HP *")
        username = st.text_input("Username Baru *")
        password = st.text_input("Password Baru *", type="password")

        if st.button("Daftar"):
            if not all(value.strip() for value in (nama, no_hp, username, password)):
                st.error("Nama, No. HP, username, dan password wajib diisi.")
            elif len(username.strip()) > 10 or len(password) > 10:
                st.error("Username dan password maksimal 10 karakter sesuai tabel users.")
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
                    username_bersih = username.strip()
                    cursor.execute(
                        "SELECT 1 FROM users WHERE username = %s LIMIT 1",
                        (username_bersih,)
                    )

                    if cursor.fetchone():
                        st.error("Username sudah digunakan. Silakan pilih username lain.")
                    else:
                        sql = """
                        INSERT INTO users (nama, no_hp, username, password)
                        VALUES (%s, %s, %s, %s)
                        """
                        cursor.execute(
                            sql,
                            (nama.strip(), no_hp.strip(), username_bersih, password)
                        )
                        db.commit()
                        st.success("Register Berhasil!")
                except mysql.connector.Error as error:
                    st.error(f"Register gagal: {error}")
                finally:
                    if cursor is not None:
                        cursor.close()
                    if db is not None and db.is_connected():
                        db.close()

# =====================
# HALAMAN MENU
# =====================

else:
    menu.tampilkan_menu()