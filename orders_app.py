import streamlit as st
import psycopg2
import pandas as pd
import os
import io
import base64
import hashlib
import urllib.parse
from PIL import Image
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Jaguar Orders & Marketplace TZ", page_icon="🛒", layout="wide")

DATABASE_URL = os.environ.get("DATABASE_URL") or st.secrets["DATABASE_URL"]

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=safu)

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def soma_kiasi(txt):
    try:
        safi = str(txt).replace(",", "").strip()
        return float(safi) if safi else 0.0
    except ValueError:
        return 0.0

def pata_wakati_tz():
    return datetime.now(timezone(timedelta(hours=3))).strftime("%d/%m/%Y | Saa %H:%M:%S")

def badili_picha_base64(uploaded_file):
    if uploaded_file is None:
        return ""
    img = Image.open(uploaded_file).convert("RGB")
    img.thumbnail((500, 500))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=75)
    return base64.b64encode(buf.getvalue()).decode()

def link_whatsapp(simu, ujumbe):
    namba = "".join(filter(str.isdigit, str(simu)))
    if namba.startswith("0"):
        namba = "255" + namba[1:]
    elif len(namba) == 9:
        namba = "255" + namba
    if len(namba) >= 11:
        return f"https://whatsapp.com{namba}&text={urllib.parse.quote(ujumbe)}"
    return None

mstari_jgr = ("🐆 JAGUAR SYSTEM TZ  •  ") * 12

st.markdown(f"""
<style>
    @keyframes tembeaJgrBg {{
        0%   {{ transform: translateX(0%); color: rgba(250, 204, 21, 0.14); }}
        25%  {{ color: rgba(56, 189, 248, 0.14); }}
        50%  {{ color: rgba(74, 222, 128, 0.14); }}
        75%  {{ color: rgba(244, 114, 182, 0.14); }}
        100% {{ transform: translateX(-50%); color: rgba(251, 146, 60, 0.14); }}
    }}
    .stApp {{
        background-color: #000000 !important;
        color: #FFFFFF !important;
    }}
    .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp span {{
        color: #FFFFFF !important;
    }}
    input, textarea {{
        background-color: #09090B !important;
        color: #FFFFFF !important;
        border: 1.5px solid #475569 !important;
    }}
    .jgr-bg-wall {{
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        overflow: hidden; pointer-events: none; z-index: 0;
        display: flex; flex-direction: column; justify-content: space-around;
    }}
    .jgr-bg-row {{
        white-space: nowrap; font-size: 36px; font-weight: 900; letter-spacing: 5px;
        animation: tembeaJgrBg 24s linear infinite;
    }}
    .shop-card {{
        background-color: #09090B; border: 1.5px solid #F59E0B;
        border-radius: 14px; padding: 16px; margin-bottom: 14px;
        position: relative; z-index: 2;
    }}
</style>
<div class="jgr-bg-wall">
    <div class="jgr-bg-row">{mstari_jgr}</div>
    <div class="jgr-bg-row" style="animation-duration: 30s;">{mstari_jgr}</div>
    <div class="jgr-bg-row" style="animation-duration: 19s;">{mstari_jgr}</div>
    <div class="jgr-bg-row" style="animation-duration: 27s;">{mstari_jgr}</div>
    <div class="jgr-bg-row" style="animation-duration: 22s;">{mstari_jgr}</div>
</div>
""", unsafe_allow_html=True)


if "kampuni_id" not in st.session_state:
    st.session_state.kampuni_id = None
    st.session_state.jina_kampuni = ""


st.title("🛒 JAGUAR ORDERS & MARKETPLACE TZ")
st.caption("Agiza bidhaa moja kwa moja kutoka kwa makampuni na maduka yaliyosajiliwa Tanzania")

tab_soko, tab_kampuni = st.tabs(["🛍️ Soko la Bidhaa (Wateja / Ku-Order)", "🏢 Akaunti ya Kampuni / Muuzaji"])

# --- SEHEMU YA 1: SOKO LA WATEJA ---
with tab_soko:
    conn = get_conn()
    cur = conn.cursor()

    df_maduka = soma_jedwali(cur, "SELECT id, jina_kampuni, mkoa_wilaya FROM makampuni ORDER BY jina_kampuni")
    maduka_list = ["Maduka Yote (All Companies)"] + (df_maduka["jina_kampuni"] + " (" + df_maduka["mkoa_wilaya"].fillna("") + ")").tolist() if not df_maduka.empty else ["Maduka Yote (All Companies)"]

    c_f1, c_f2 = st.columns([2, 1.5])
    with c_f1:
        tafuta = st.text_input("🔍 Tafuta bidhaa...", placeholder="Andika jina la bidhaa unayotafuta...")
    with c_f2:
        chagua_duka = st.selectbox("🏪 Chuja kwa Kampuni / Duka", maduka_list)

    query_bidhaa = """
        SELECT b.id, b.kampuni_id, b.jina_bidhaa, b.maelezo, b.bei, b.idadi_iliyopo, b.picha_base64,
               m.jina_kampuni, m.mkoa_wilaya, m.simu_whatsapp
        FROM bidhaa_sokoni b
        JOIN makampuni m ON b.kampuni_id = m.id
        WHERE b.idadi_iliyopo > 0
        ORDER BY b.id DESC
    """
    df_bidhaa = soma_jedwali(cur, query_bidhaa)

    if not df_bidhaa.empty:
        if tafuta.strip():
            df_bidhaa = df_bidhaa[df_bidhaa["jina_bidhaa"].str.contains(tafuta.strip(), case=False, na=False)]
        if chagua_duka != "Maduka Yote (All Companies)":
            jina_sel = chagua_duka.split(" (")[0]
            df_bidhaa = df_bidhaa[df_bidhaa["jina_kampuni"] == jina_sel]

    if df_bidhaa.empty:
        st.info("Hakuna bidhaa zilizopatikana sokoni kwa sasa. Makampuni yakiongeza bidhaa zitaonekana hapa!")
    else:
        for _, row in df_bidhaa.iterrows():
            with st.container():
                st.markdown("<div class='shop-card'>", unsafe_allow_html=True)
                col_img, col_info, col_act = st.columns([1.2, 2.3, 1.5])

                with col_img:
                    if row["picha_base64"]:
                        st.image(base64.b64decode(row["picha_base64"]), use_container_width=True)
                    else:
                        st.markdown("<div style='font-size:60px; text-align:center; padding:20px;'>📦</div>", unsafe_allow_html=True)

                with col_info:
                    st.subheader(f"{row['jina_bidhaa']}")
                    st.write(f"🏢 **Kampuni:** {row['jina_kampuni']} ({row['mkoa_wilaya']})")
                    st.write(f"📝 **Maelezo:** {row['maelezo'] or 'Bidhaa bora inapatikana'}")
                    st.markdown(f"💰 **Bei:** <span style='color:#FACC15; font-size:18px; font-weight:800;'>Tsh {float(row['bei']):,.0f}/=</span> | 📦 **Zilizopo:** {row['idadi_iliyopo']}", unsafe_allow_html=True)

                with col_act:
                    wa_chat = link_whatsapp(row["simu_whatsapp"], f"Habari {row['jina_kampuni']}, nimeona bidhaa yenu '{row['jina_bidhaa']}' (Tsh {float(row['bei']):,.0f}/=) kwenye Jaguar Orders TZ. Naomba maelezo zaidi.")
                    if wa_chat:
                        st.link_button("💬 Uliza Muuzaji (WhatsApp)", wa_chat, use_container_width=True)

                    with st.expander("🛒 Weka Order Sasa"):
                        qty = st.number_input("Idadi", min_value=1, max_value=int(row["idadi_iliyopo"]), step=1, key=f"q_{row['id']}")
                        jumla = float(row["bei"]) * int(qty)
                        st.write(f"Jumla: **Tsh {jumla:,.0f}/=**")
                        m_jina = st.text_input("Jina Lako", key=f"n_{row['id']}")
                        m_simu = st.text_input("Namba Yako ya Simu", placeholder="0712345678", key=f"p_{row['id']}")
                        m_eneo = st.text_input("Mahali Ulipo (Mkoa/Mtaa)", key=f"l_{row['id']}")
                        m_ujumbe = st.text_input("Ujumbe wa Ziada (Hiari)", key=f"m_{row['id']}")

                        if st.button("✅ Tuma Order", key=f"btn_{row['id']}", type="primary"):
                            if not m_jina.strip() or not m_simu.strip():
                                st.warning("Jaza jina na namba yako ya simu!")
                            else:
                                cur.execute("SELECT COALESCE(MAX(id), 0) FROM oda_wateja")
                                namba_oda = f"ORD-{1001 + cur.fetchone()[0]}"
                                muda_sasa = pata_wakati_tz()
                                cur.execute("""
                                    INSERT INTO oda_wateja (namba_oda, kampuni_id, bidhaa_id, jina_bidhaa, idadi, jumla_bei, jina_mteja, simu_mteja, eneo_mteja, ujumbe_mteja, hali_oda, muda_oda)
                                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'PENDING',%s)
                                """, (namba_oda, int(row["kampuni_id"]), int(row["id"]), row["jina_bidhaa"], int(qty), jumla, m_jina.strip(), m_simu.strip(), m_eneo.strip(), m_ujumbe.strip(), muda_sasa))
                                conn.commit()
                                st.success(f"🎉 Order Yako Imetumwa! Namba ya Order: **{namba_oda}**")
                                wa_ord = link_whatsapp(row["simu_whatsapp"], f"Habari {row['jina_kampuni']}, nimetuma ORDER ({namba_oda}): {row['jina_bidhaa']} x {qty} = Tsh {jumla:,.0f}/=. Jina: {m_jina}, Simu: {m_simu}, Eneo: {m_eneo}.")
                                if wa_ord:
                                    st.link_button("📲 Tuma Taarifa ya Order WhatsApp", wa_ord)

                st.markdown("</div>", unsafe_allow_html=True)
    conn.close()


# --- SEHEMU YA 2: PORTAL YA MAKAMPUNI / WAUZAJI ---
with tab_kampuni:
    if st.session_state.kampuni_id is None:
        sub_login, sub_reg = st.tabs(["🔐 Ingia Kwenye Akaunti ya Kampuni", "📝 Sajili Kampuni / Duka Jipya"])

        with sub_login:
            u_in = st.text_input("Username ya Kampuni", key="k_user")
            p_in = st.text_input("Password", type="password", key="k_pass")
            if st.button("Ingia Kwenye Dashboard", type="primary"):
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT id, jina_kampuni FROM makampuni WHERE username = %s AND password_hash = %s", (u_in.strip(), hash_password(p_in)))
                row = cur.fetchone()
                conn.close()
                if row:
                    st.session_state.kampuni_id = row[0]
                    st.session_state.jina_kampuni = row[1]
                    st.rerun()
                else:
                    st.error("Username au Password si sahihi!")

        with sub_reg:
            k_jina = st.text_input("Jina la Kampuni / Biashara", placeholder="mfano: Atosha Electronics Ltd")
            k_aina = st.text_input("Aina ya Biashara", placeholder="mfano: Vifaa vya Ujenzi, Nguo, Vyakula...")
            k_mkoa = st.text_input("Mkoa na Wilaya", placeholder="mfano: Dar es Salaam - Ubungo")
            k_simu = st.text_input("Namba ya Simu / WhatsApp", placeholder="mfano: 0712345678")
            k_email = st.text_input("Barua Pepe (Email)", placeholder="mfano: info@kampuni.co.tz")
            k_user = st.text_input("Chagua Username", key="reg_k_user")
            k_pass = st.text_input("Tengeneza Password", type="password", key="reg_k_pass")
            if st.button("Sajili Kampuni Sokoni", type="primary"):
                if not k_jina or not k_simu or not k_email or not k_user or not k_pass:
                    st.warning("Tafadhali jaza taarifa zote muhimu!")
                else:
                    try:
                        conn = get_conn()
                        cur = conn.cursor()
                        cur.execute("INSERT INTO makampuni (jina_kampuni, aina_biashara, mkoa_wilaya, simu_whatsapp, email, username, password_hash) VALUES (%s,%s,%s,%s,%s,%s,%s)", (k_jina.strip(), k_aina.strip(), k_mkoa.strip(), k_simu.strip(), k_email.strip(), k_user.strip(), hash_password(k_pass)))
                        conn.commit()
                        conn.close()
                        st.success("Hongera! Kampuni imesajiliwa. Sasa nenda kwenye 'Ingia Kwenye Akaunti' uweke bidhaa!")
                    except Exception as e:
                        st.error(f"Hitilafu: {e}")

    else:
        kid = st.session_state.kampuni_id
        top1, top2 = st.columns([4, 1])
        with top1:
            st.subheader(f"🏢 Dashboard ya: {st.session_state.jina_kampuni}")
        with top2:
            if st.button("🚪 Toka (Logout)"):
                st.session_state.kampuni_id = None
                st.session_state.jina_kampuni = ""
                st.rerun()

        m_oda, m_weka, m_bidhaa = st.tabs(["📥 Orders Mpya za Wateja", "➕ Weka Bidhaa Mpya Sokoni", "📦 Bidhaa Zetu Zilizopo"])
        conn = get_conn()
        cur = conn.cursor()

        with m_oda:
            df_oda = soma_jedwali(cur, "SELECT id, namba_oda, muda_oda, jina_mteja, simu_mteja, eneo_mteja, jina_bidhaa, idadi, jumla_bei, hali_oda, ujumbe_mteja FROM oda_wateja WHERE kampuni_id = %s ORDER BY id DESC", (kid,))
            if df_oda.empty:
                st.info("Bado hamjapokea order yoyote kutoka kwa wateja.")
            else:
                st.dataframe(df_oda, use_container_width=True, hide_index=True)
                chagua_oda = st.selectbox("Chagua Order ya Kubadilisha Hali:", df_oda["namba_oda"] + " - " + df_oda["jina_mteja"])
                oda_sel = chagua_oda.split(" - ")[0]
                row_o = df_oda[df_oda["namba_oda"] == oda_sel].iloc[0]
                hali_mpya = st.selectbox("Hali Mpya ya Order:", ["CONFIRMED (Imekubaliwa)", "DELIVERED (Imefikishwa)", "CANCELLED (Imeghairiwa)"])
                if st.button("✅ Sasisha Hali ya Order", type="primary"):
                    cur.execute("UPDATE oda_wateja SET hali_oda = %s WHERE namba_oda = %s AND kampuni_id = %s", (hali_mpya, oda_sel, kid))
                    conn.commit()
                    st.success(f"Order {oda_sel} imesasishwa kuwa: {hali_mpya}")
                wa_mteja = link_whatsapp(row_o["simu_mteja"], f"Habari {row_o['jina_mteja']}, kuhusu order yako {oda_sel} ({row_o['jina_bidhaa']}) kutoka {st.session_state.jina_kampuni}: Hali ya sasa ni {hali_mpya}.")
                if wa_mteja:
                    st.link_button(f"📲 Mjulishe Mteja ({row_o['jina_mteja']}) WhatsApp", wa_mteja)

        with m_weka:
            b_jina = st.text_input("Jina la Bidhaa", placeholder="mfano: Saruji Twiga 50kg")
            b_maelezo = st.text_area("Maelezo ya Bidhaa", placeholder="Andika sifa za bidhaa, ubora, au masharti ya usafiri...")
            b_bei_txt = st.text_input("Bei ya Kuuzia (Tsh)", placeholder="mfano: 18,500")
            b_idadi = st.number_input("Idadi Iliyopo Stock", min_value=1, step=1)
            b_picha = st.file_uploader("Pakia Picha ya Bidhaa (Hiari)", type=["jpg", "jpeg", "png"])
            if st.button("🚀 Weka Bidhaa Sokoni Sasa", type="primary"):
                b_bei = soma_kiasi(b_bei_txt)
                if not b_jina.strip() or b_bei <= 0:
                    st.warning("Tafadhali jaza jina la bidhaa na bei sahihi!")
                else:
                    picha_str = badili_picha_base64(b_picha)
                    cur.execute("INSERT INTO bidhaa_sokoni (kampuni_id, jina_bidhaa, maelezo, bei, idadi_iliyopo, picha_base64) VALUES (%s,%s,%s,%s,%s,%s)", (kid, b_jina.strip(), b_maelezo.strip(), b_bei, int(b_idadi), picha_str))
                    conn.commit()
                    st.success(f"🎉 Bidhaa '{b_jina.strip()}' imewekwa sokoni!")

        with m_bidhaa:
            df_b = soma_jedwali(cur, "SELECT id, jina_bidhaa AS Bidhaa, bei AS Bei, idadi_iliyopo AS Stock, maelezo AS Maelezo FROM bidhaa_sokoni WHERE kampuni_id = %s ORDER BY id DESC", (kid,))
            if df_b.empty:
                st.info("Bado hamjaweka bidhaa yoyote sokoni.")
            else:
                st.dataframe(df_b, use_container_width=True, hide_index=True)

        conn.close()
