import streamlit as st
import psycopg2
import pandas as pd
import io
import os
import random
import hashlib
import smtplib
import urllib.parse
from email.mime.text import MIMEText
from datetime import datetime, timezone, timedelta
from fpdf import FPDF

st.set_page_config(page_title="Jaguar System TZ", page_icon="🐆", layout="wide")

# --- 1. MIPANGILIO YA DATABASE & EMAIL OTP ---
DATABASE_URL = os.environ.get("DATABASE_URL") or st.secrets["DATABASE_URL"]
SENDER_EMAIL = os.environ.get("SENDER_EMAIL") or st.secrets["SENDER_EMAIL"]
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD") or st.secrets["SENDER_PASSWORD"]

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def soma_kiasi(maandishi):
    try:
        safi = str(maandishi).replace(",", "").strip()
        return float(safi) if safi else 0.0
    except ValueError:
        return 0.0

def tuma_otp_email(recipient_email, otp_code):
    try:
        msg = MIMEText(f"Jaguar System TZ Security Code (OTP): {otp_code}\n\nUse this code to reset your password.")
        msg["Subject"] = "Jaguar System TZ - Password Reset OTP"
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        with smtplib.SMTP_SSL("https://gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD.replace(" ", ""))
            server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        return True
    except Exception as e:
        return str(e)

def tengeneza_risiti_pdf(duka, risiti, muda_kamili, mteja, simu, bidhaa, idadi, jumla, lipwa, deni, hali):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"{duka.upper()}", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Receipt No: {risiti} | {muda_kamili}", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Customer: {mteja} ({simu})", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(90, 8, "Product", 1)
    pdf.cell(30, 8, "Qty", 1)
    pdf.cell(70, 8, "Total Amount", 1, ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(90, 8, str(bidhaa), 1)
    pdf.cell(30, 8, str(idadi), 1)
    pdf.cell(70, 8, f"{jumla:,.0f}", 1, ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Amount Paid: {lipwa:,.0f} | Remaining Balance: {deni:,.0f}", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, f"Payment Status: {hali}", ln=True)
    return bytes(pdf.output(dest="S").encode("latin1"))

def badili_kuwa_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Business_Report")
    return output.getvalue()

def tengeneza_link_whatsapp(simu, ujumbe):
    namba = "".join(filter(str.isdigit, str(simu)))
    if namba.startswith("0"):
        namba = "255" + namba[1:]
    elif len(namba) == 9:
        namba = "255" + namba
    if len(namba) >= 11:
        return f"https://wa.me{namba}?text={urllib.parse.quote(ujumbe)}"
    return None

def hesabuJumlaBei(beiKuuzia, idadi): return float(beiKuuzia * idadi)
def hesabuFaida(beiKuuzia, beiKununua, idadi): return float((beiKuuzia - beiKununua) * idadi)
def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = round(float(jumlaBei) - float(kiasiKilicholipwa), 2)
    return 0.0 if d <= 0 else float(d)
def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi): return float(faidaGhafi - jumlaMatumizi)


LANG = {
    "English": {
        "welcome": "Welcome to Jaguar System TZ",
        "choose_auth": "Choose an option to continue:",
        "btn_signin": "🔐 Sign In (Already have an account)",
        "btn_register": "📝 Register (New User)",
        "reset_tab": "🔑 Forgot Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address",
        "conf_pass": "Confirm Password", "signup_btn": "Create Account",
        "reg_success": "✅ Account created successfully! Please sign in now.",
        "login_err": "Invalid Username or Password!",
        "fill_all": "Please fill in all fields!",
        "pass_mismatch": "Passwords do not match!",
        "logout": "🚪 Logout", "menu_suf": "MENU:",
        "nav_tip": "💡 You can select Menu 1–9 directly at the top of the page even on mobile!",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "time_lbl": "Time",
        "menus": [
            "1. Make a Sale & PDF Receipt", "2. Add / Restock Product", "3. Stock & Capital Valuation (Old vs New)",
            "4. Customers, Debts & Payment Logs", "5. Pay Customer Debt & Send SMS", "6. Debt Reminder SMS",
            "7. Record Daily Expenses", "8. Capital, Daily Profit & Product Cost Report", "9. AI Market Prediction & Signals"
        ],
        "no_stock": "No products in stock. Add products first in Menu 2!",
        "sel_prod": "Select Product", "price": "Price", "avail": "Available", "qty": "Quantity", "total": "Total",
        "cust_name": "Customer Name", "phone": "Phone Number", "pay_type": "Payment Type",
        "full_pay": "Full Payment (Paid)", "part_pay": "Credit / Partial Payment",
        "amt_paid": "Amount Paid Now", "due_date": "Due Date (DD/MM/YYYY)",
        "btn_sale": "✅ Complete Sale & Generate PDF", "err_overpay": "Amount paid cannot exceed total amount!",
        "sale_done": "Sale Completed!", "dl_pdf": "📄 Download Receipt (PDF)",
        "stock_type": "Select Stock Action:", "new_prod": "🆕 New Product", "restock": "🔄 Restock Existing Product",
        "prod_name": "Product Name", "buy_price": "Buying Price (Unit Cost)", "sell_price": "Selling Price",
        "init_qty": "Initial Stock Quantity", "btn_save_prod": "💾 Save New Product & Capital",
        "add_qty": "Quantity to Add", "new_buy": "New Buying Price (leave blank if unchanged)",
        "btn_restock": "🔄 Save Restock", "dl_excel": "📥 Download Report (Excel)",
        "no_debts": "🎉 All customers have cleared their debts!", "sel_rec": "Select Customer Receipt",
        "rem_debt": "Remaining Debt", "btn_pay_debt": "✅ Confirm Debt Payment & Generate SMS",
        "exp_desc": "Expense Description", "exp_amt": "Amount Spent", "btn_save_exp": "💾 Save Daily Expense",
        "rec_exp": "📋 Recent Daily Expenses",
        "cap_ov": "💼 Capital & Today's Financial Overview", "tot_cap": "Total Invested Capital",
        "cur_stock_val": "Current Stock Value", "cogs": "Sold Goods Cost (COGS)",
        "td_sales": "Today's Sales", "td_cogs": "Today's Goods Cost", "td_exp": "Today's Expenses", "td_prof": "Today's Net Profit",
        "daily_prod": "📦 Daily Cost & Profit Per Product",
        "top_prod": "🔥 Top Selling Products", "forecast": "🔮 Next 30 Days Market Forecast",
        "n7_sales": "Next 7 Days Sales", "n30_sales": "Next 30 Days Sales", "n30_prof": "Next 30 Days Profit",
        "signals": "📈 Profit Trend Signals"
    },
    "Kiswahili": {
        "welcome": "Karibu Jaguar System TZ",
        "choose_auth": "Chagua hatua ya kuendelea:",
        "btn_signin": "🔐 Ingia (Tayari una akaunti)",
        "btn_register": "📝 Jisajili (Mtumiaji Mpya)",
        "reset_tab": "🔑 Sahau Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)",
        "conf_pass": "Thibitisha Password", "signup_btn": "Fungua Akaunti",
        "reg_success": "✅ Akaunti imefunguliwa kikamilifu! Tafadhali ingia sasa.",
        "login_err": "Username au Password si sahihi!",
        "fill_all": "Tafadhali jaza nafasi zote!",
        "pass_mismatch": "Password hazifanani!",
        "logout": "🚪 Toka (Logout)", "menu_suf": "MENU:",
        "nav_tip": "💡 Unaweza kuchagua Menu 1–9 moja kwa moja juu ya ukurasa hata ukiwa kwenye simu!",
        "days": ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"],
        "time_lbl": "Saa",
        "menus": [
            "1. Fanya Mauzo & Risiti ya PDF", "2. Ongeza Bidhaa / Stock Mpya", "3. Mtaji & Stock (Ya Zamani vs Mpya)",
            "4. Wateja, Madeni & Muda wa Malipo", "5. Lipa Deni la Mteja & Tuma SMS", "6. SMS za Ukumbusho",
            "7. Rekodi Matumizi ya Kila Siku", "8. Ripoti ya Mtaji, Faida & Gharama za Bidhaa", "9. Utabiri wa Soko & Dalili za Faida"
        ],
        "no_stock": "Hakuna bidhaa kwenye stock. Ongeza bidhaa kwanza kwenye Menu 2!",
        "sel_prod": "Chagua Bidhaa", "price": "Bei", "avail": "Zilizopo", "qty": "Idadi", "total": "Jumla",
        "cust_name": "Jina la Mteja", "phone": "Namba ya Simu", "pay_type": "Aina ya Malipo",
        "full_pay": "Malipo Kamili (Paid)", "part_pay": "Mkopo / Malipo Nusu",
        "amt_paid": "Kiasi Kilicholipwa Sasa", "due_date": "Tarehe ya Kulipa Deni (DD/MM/YYYY)",
        "btn_sale": "✅ Kamilisha Mauzo & Tengeneza PDF", "err_overpay": "Kiasi kilicholipwa hakiwezi kuzidi jumla ya bei!",
        "sale_done": "Mauzo Yamekamilika!", "dl_pdf": "📄 Pakua Risiti (PDF)",
        "stock_type": "Chagua Aina ya Stock:", "new_prod": "🆕 Bidhaa Mpya Kabisa", "restock": "🔄 Ongeza Mzigo Kwenye Bidhaa Iliyopo",
        "prod_name": "Jina la Bidhaa", "buy_price": "Bei ya Kununua", "sell_price": "Bei ya Kuuzia",
        "init_qty": "Idadi ya Stock ya Awali", "btn_save_prod": "💾 Hifadhi Bidhaa Mpya & Mtaji",
        "add_qty": "Idadi ya Stock Mpya Unayoongeza", "new_buy": "Bei Mpya ya Kununua (acha tupu kama haijabadilika)",
        "btn_restock": "🔄 Hifadhi Stock Mpya", "dl_excel": "📥 Pakua Ripoti (Excel)",
        "no_debts": "🎉 Wateja wote wamelipa madeni yao!", "sel_rec": "Chagua Risiti ya Mteja",
        "rem_debt": "Deni Lililobaki", "btn_pay_debt": "✅ Thibitisha Malipo ya Deni & Tuma SMS",
        "exp_desc": "Maelezo ya Matumizi", "exp_amt": "Kiasi Kilichotumika", "btn_save_exp": "💾 Hifadhi Matumizi ya Leo",
        "rec_exp": "📋 Matumizi ya Hivi Karibuni",
        "cap_ov": "💼 Muhtasari wa Mtaji na Fedha za Leo", "tot_cap": "Mtaji Wote Uliowekwa",
        "cur_stock_val": "Thamani ya Stock Iliyopo", "cogs": "Gharama ya Bidhaa Zilizouzwa",
        "td_sales": "Mauzo ya Leo", "td_cogs": "Gharama ya Bidhaa Leo", "td_exp": "Matumizi ya Leo", "td_prof": "Faida Halisi ya Leo",
        "daily_prod": "📦 Gharama & Faida ya Kila Bidhaa kwa Siku",
        "top_prod": "🔥 Bidhaa Zinazouzika Zaidi", "forecast": "🔮 Utabiri wa Soko Siku 30 Zijazo",
        "n7_sales": "Mauzo Siku 7 Zijazo", "n30_sales": "Mauzo Siku 30 Zijazo", "n30_prof": "Faida Siku 30 Zijazo",
        "signals": "📈 Dalili za Mwenendo wa Faida"
    },
    "中文 (Chinese)": {
        "welcome": "欢迎使用 Jaguar System TZ",
        "choose_auth": "请选择操作以继续：",
        "btn_signin": "🔐 登录（已有账号）",
        "btn_register": "📝 注册（新用户）",
        "reset_tab": "🔑 重置密码 (OTP)",
        "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱",
        "conf_pass": "确认密码", "signup_btn": "创建账号",
        "reg_success": "✅ 账号创建成功！请立即登录。",
        "login_err": "用户名或密码错误！",
        "fill_all": "请填写所有字段！",
        "pass_mismatch": "两次输入的密码不一致！",
        "logout": "🚪 退出登录", "menu_suf": "菜单:",
        "nav_tip": "💡 即使在手机上，您也可以直接在页面顶部选择菜单 1–9！",
        "days": ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"],
        "time_lbl": "时间",
        "menus": [
            "1. 销售与PDF小票", "2. 添加新商品/补货", "3. 资本与库存对比(旧库存vs新库存)",
            "4. 客户欠款与付款记录", "5. 客户还款与短信", "6. 催款短信",
            "7. 记录每日支出", "8. 资本、每日利润与商品成本报表", "9. AI市场与利润预测"
        ],
        "no_stock": "库存暂无商品，请先在菜单2中添加商品！",
        "sel_prod": "选择商品", "price": "单价", "avail": "可用库存", "qty": "数量", "total": "总计",
        "cust_name": "客户姓名", "phone": "电话号码", "pay_type": "付款方式",
        "full_pay": "全额付款 (Paid)", "part_pay": "赊账 / 部分付款",
        "amt_paid": "本次实付金额", "due_date": "还款日期 (DD/MM/YYYY)",
        "btn_sale": "✅ 完成销售并生成PDF", "err_overpay": "实付金额不能超过总金额！",
        "sale_done": "销售已完成！", "dl_pdf": "📄 下载小票 (PDF)",
        "stock_type": "选择库存操作：", "new_prod": "🆕 添加全新商品", "restock": "🔄 现有商品补货",
        "prod_name": "商品名称", "buy_price": "进货单价", "sell_price": "销售单价",
        "init_qty": "初始库存数量", "btn_save_prod": "💾 保存新商品与资本",
        "add_qty": "新增补货数量", "new_buy": "新进货单价（若未变动请留空）",
        "btn_restock": "🔄 保存补货", "dl_excel": "📥 下载报表 (Excel)",
        "no_debts": "🎉 所有客户已结清欠款！", "sel_rec": "选择客户小票",
        "rem_debt": "剩余欠款", "btn_pay_debt": "✅ 确认还款并生成短信",
        "exp_desc": "支出说明", "exp_amt": "支出金额", "btn_save_exp": "💾 保存今日支出",
        "rec_exp": "📋 近期每日支出",
        "cap_ov": "💼 资本与今日财务概览", "tot_cap": "总投入资本",
        "cur_stock_val": "当前库存价值", "cogs": "已售商品成本 (COGS)",
        "td_sales": "今日销售额", "td_cogs": "今日商品成本", "td_exp": "今日支出", "td_prof": "今日净利润",
        "daily_prod": "📦 每日各商品成本与利润",
        "top_prod": "🔥 热销商品排行", "forecast": "🔮 未来30天市场预测",
        "n7_sales": "未来7天预计销售额", "n30_sales": "未来30天预计销售额", "n30_prof": "未来30天预计利润",
        "signals": "📈 利润趋势信号"
    }
}


if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "lang" not in st.session_state:
    st.session_state.lang = "English"
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""
    st.session_state.username = ""
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = None

def onyesha_powered_by():
    st.markdown("""
    <style>
        @keyframes wakaZima {
            0%, 100% { opacity: 1; text-shadow: 0 0 8px currentColor; }
            50%      { opacity: 0.35; text-shadow: none; }
        }
        .jgr-let {
            display: inline-block;
            font-size: 13px;
            font-weight: 900;
            letter-spacing: 1px;
            animation: wakaZima 1.6s infinite ease-in-out;
        }
    </style>
    <div style="display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:10px; background:#000000; border:1px solid #f59e0b; margin-bottom:8px;">
        <span style="font-size:16px;">🐆</span>
        <div>
            <div style="font-size:9px; color:#cbd5e1; font-weight:700; letter-spacing:1px;">POWERED BY</div>
            <div>
                <span class="jgr-let" style="color:#FF3B30; animation-delay:0.0s;">J</span>
                <span class="jgr-let" style="color:#FF9500; animation-delay:0.1s;">A</span>
                <span class="jgr-let" style="color:#FFCC00; animation-delay:0.2s;">G</span>
                <span class="jgr-let" style="color:#34C759; animation-delay:0.3s;">U</span>
                <span class="jgr-let" style="color:#00C7BE; animation-delay:0.4s;">A</span>
                <span class="jgr-let" style="color:#32ADE6; animation-delay:0.5s;">R</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#007AFF; animation-delay:0.6s;">S</span>
                <span class="jgr-let" style="color:#5856D6; animation-delay:0.7s;">Y</span>
                <span class="jgr-let" style="color:#AF52DE; animation-delay:0.8s;">S</span>
                <span class="jgr-let" style="color:#FF2D55; animation-delay:0.9s;">T</span>
                <span class="jgr-let" style="color:#FFD60A; animation-delay:1.0s;">E</span>
                <span class="jgr-let" style="color:#30D158; animation-delay:1.1s;">M</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#38BDF8; animation-delay:1.2s;">T</span>
                <span class="jgr-let" style="color:#F472B6; animation-delay:1.3s;">Z</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<style>
    .stApp {
        background-color: #000000 !important;
        color: #FFFFFF !important;
    }
    [data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }
    [data-testid="stSidebar"] {
        background-color: #050505 !important;
        border-right: 2px solid #F59E0B !important;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {
        color: #FFFFFF !important;
        font-weight: 500 !important;
    }
    /* Vitufe vyote (ikiwemo Logout) viwe Black Background */
    .stButton > button, [data-testid="stSidebar"] button, [data-testid="stDownloadButton"] > button {
        background: #000000 !important;
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1.5px solid #F59E0B !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }
    .stButton > button:hover, [data-testid="stSidebar"] button:hover {
        background-color: #1E293B !important;
        border-color: #FFFFFF !important;
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 880px !important;
        margin: 0.8rem auto !important;
        background-color: #000000 !important;
        border: 1.5px solid #334155 !important;
        border-radius: 18px !important;
        padding: 1.4rem 1.5rem !important;
        box-shadow: 0 15px 45px rgba(0,0,0,0.95) !important;
        position: relative !important;
        z-index: 2 !important;
    }
    [data-testid="stMainBlockContainer"] h1, 
    [data-testid="stMainBlockContainer"] h2, 
    [data-testid="stMainBlockContainer"] h3, 
    [data-testid="stMainBlockContainer"] p, 
    [data-testid="stMainBlockContainer"] label,
    [data-testid="stMainBlockContainer"] span {
        color: #FFFFFF !important;
    }
    [data-testid="stMainBlockContainer"] input, 
    [data-testid="stMainBlockContainer"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1.5px solid #475569 !important;
        border-radius: 8px !important;
    }
    /* Vikengele vya Taarifa (Alerts) viwe Black Background */
    [data-testid="stAlert"] {
        background-color: #000000 !important;
        border: 1.5px solid #FFD700 !important;
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] div, [data-testid="stAlert"] span {
        color: #FFD700 !important;
        font-weight: 700 !important;
    }
    /* Majedwali ya Data (Tables & Dataframes) yawe Black Background */
    [data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stDataFrame"] > div, table {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #111827 !important;
        color: #FFFFFF !important;
        border: 1px solid #F59E0B !important;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    onyesha_powered_by()

hdr_l, hdr_r1 = st.columns([3, 1.5])
with hdr_l:
    onyesha_powered_by()
with hdr_r1:
    st.session_state.lang = st.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang), label_visibility="collapsed")

T = LANG[st.session_state.lang]

def pata_wakati_tz():
    tz_eat = timezone(timedelta(hours=3))
    sasa = datetime.now(tz_eat)
    siku = T["days"][sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | {T['time_lbl']} {saa}"

siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()



if st.session_state.user_id is None:
    st.title(f"🐆 {T['welcome']}")
    st.caption(f"🕒 {muda_kamili} (EAT)")

    # Kama hajakamilisha usajili, mpe machaguo mawili wazi mwanzoni
    if st.session_state.auth_mode is None:
        st.subheader(T["choose_auth"])
        c_reg, c_log = st.columns(2)
        with c_reg:
            if st.button(T["btn_register"], use_container_width=True):
                st.session_state.auth_mode = "Register"
                st.rerun()
        with c_log:
            if st.button(T["btn_signin"], use_container_width=True):
                st.session_state.auth_mode = "Sign In"
                st.rerun()

    else:
        nav_b1, nav_b2, nav_b3 = st.columns(3)
        with nav_b1:
            if st.button(T["btn_signin"], use_container_width=True):
                st.session_state.auth_mode = "Sign In"
                st.rerun()
        with nav_b2:
            if st.button(T["btn_register"], use_container_width=True):
                st.session_state.auth_mode = "Register"
                st.rerun()
        with nav_b3:
            if st.button(T["reset_tab"], use_container_width=True):
                st.session_state.auth_mode = "Reset"
                st.rerun()

        st.divider()

        if st.session_state.get("reg_done"):
            st.success(T["reg_success"])
            st.session_state.reg_done = False

        # --- SIGN IN ---
        if st.session_state.auth_mode == "Sign In":
            st.subheader(T["btn_signin"])
            u_in = st.text_input(T["user"], key="l_user")
            p_in = st.text_input(T["pass"], type="password", key="l_pass")
            if st.button(T["login_btn"], use_container_width=True):
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT id, jina_duka, username FROM watumiaji WHERE username = %s AND password_hash = %s", (u_in.strip(), hash_password(p_in)))
                row = cur.fetchone()
                conn.close()
                if row:
                    st.session_state.user_id, st.session_state.jina_duka, st.session_state.username = row[0], row[1], row[2]
                    st.rerun()
                else:
                    st.error(T["login_err"])

        # --- REGISTER (NEW USER) ---
        elif st.session_state.auth_mode == "Register":
            st.subheader(T["btn_register"])
            d_new = st.text_input(T["shop_name"])
            e_new = st.text_input(T["email"])
            u_new = st.text_input(T["user"], key="r_user")
            p_new = st.text_input(T["pass"], type="password", key="r_pass")
            p_cnf = st.text_input(T["conf_pass"], type="password")
            if st.button(T["signup_btn"], use_container_width=True):
                if not d_new or not e_new or not u_new or not p_new:
                    st.warning(T["fill_all"])
                elif p_new != p_cnf:
                    st.error(T["pass_mismatch"])
                else:
                    try:
                        conn = get_conn()
                        cur = conn.cursor()
                        cur.execute("INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)", (d_new.strip(), e_new.strip(), u_new.strip(), hash_password(p_new)))
                        conn.commit()
                        conn.close()
                        st.session_state.reg_done = True
                        st.session_state.auth_mode = "Sign In"
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

        # --- FORGOT PASSWORD ---
        elif st.session_state.auth_mode == "Reset":
            st.subheader(T["reset_tab"])
            reset_email = st.text_input(T["email"])
            if st.button("📩 Send OTP"):
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT id FROM watumiaji WHERE email = %s", (reset_email.strip(),))
                if cur.fetchone():
                    otp = str(random.randint(100000, 999999))
                    cur.execute("UPDATE watumiaji SET otp_code = %s WHERE email = %s", (otp, reset_email.strip()))
                    conn.commit()
                    res = tuma_otp_email(reset_email.strip(), otp)
                    st.success("OTP Sent!") if res is True else st.warning(f"OTP: {otp}")
                else:
                    st.error(T["login_err"])
                conn.close()

            otp_in = st.text_input("OTP")
            new_p = st.text_input(T["pass"], type="password")
            if st.button("✅ Reset"):
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("SELECT id FROM watumiaji WHERE email = %s AND otp_code = %s", (reset_email.strip(), otp_in.strip()))
                if cur.fetchone() and new_p:
                    cur.execute("UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE email = %s", (hash_password(new_p), reset_email.strip()))
                    conn.commit()
                    st.session_state.reg_done = True
                    st.session_state.auth_mode = "Sign In"
                    st.rerun()
                else:
                    st.error(T["login_err"])
                conn.close()

else:
    uid = st.session_state.user_id
    duka_bg = st.session_state.jina_duka.upper()
    mstari_mrefu = (f"{duka_bg}  •  ") * 12
    mstari_juu = (f"🏪 {duka_bg}  •  ") * 10

    st.markdown(f"""
    <style>
        @keyframes tembeaNaRangiBg {{
            0%   {{ transform: translateX(0%); color: rgba(250, 204, 21, 0.16); }}
            25%  {{ color: rgba(56, 189, 248, 0.16); }}
            50%  {{ color: rgba(74, 222, 128, 0.16); }}
            75%  {{ color: rgba(244, 114, 182, 0.16); }}
            100% {{ transform: translateX(-50%); color: rgba(251, 146, 60, 0.16); }}
        }}
        @keyframes tembeaBanner {{
            0%   {{ transform: translateX(0%); color: #FACC15; text-shadow: 0 0 10px #FACC15; }}
            25%  {{ color: #38BDF8; text-shadow: 0 0 10px #38BDF8; }}
            50%  {{ color: #4ADE80; text-shadow: 0 0 10px #4ADE80; }}
            75%  {{ color: #F472B6; text-shadow: 0 0 10px #F472B6; }}
            100% {{ transform: translateX(-50%); color: #FB923C; text-shadow: 0 0 10px #FB923C; }}
        }}
        .bg-wall {{
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            overflow: hidden; pointer-events: none; z-index: 0;
            display: flex; flex-direction: column; justify-content: space-around;
        }}
        .bg-row {{
            white-space: nowrap; font-size: 38px; font-weight: 900; letter-spacing: 6px;
            animation: tembeaNaRangiBg 24s linear infinite;
        }}
        .form-top-banner {{
            overflow: hidden; white-space: nowrap;
            background: #000000; border: 1.5px solid #F59E0B; border-radius: 10px;
            padding: 10px 0; margin-bottom: 12px;
        }}
        .form-top-text {{
            display: inline-block; font-size: 20px; font-weight: 900; letter-spacing: 2px;
            animation: tembeaBanner 18s linear infinite;
        }}
    </style>
    <div class="bg-wall">
        <div class="bg-row">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 30s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 19s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 27s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 22s;">{mstari_mrefu}</div>
    </div>
    <div class="form-top-banner">
        <div class="form-top-text">{mstari_juu}</div>
    </div>
    """, unsafe_allow_html=True)

    rangi_herufi = ["#FF3B30", "#FFD700", "#34C759", "#38BDF8", "#F472B6", "#FB923C", "#A855F7", "#2DD4BF"]
    herufi_html = "".join(
        "<span style='display:inline-block; width:8px;'></span>" if ch == " "
        else f"<span style='display:inline-block; color:{rangi_herufi[i % len(rangi_herufi)]} !important; animation: wakaZima 1.5s infinite ease-in-out {(i % 10)*0.12}s; font-size:18px; font-weight:900; letter-spacing:1.2px;'>{ch}</span>"
        for i, ch in enumerate(duka_bg)
    )
    st.sidebar.markdown(f"<div style='background:#000; border:1.5px solid #FFD700; border-radius:10px; padding:10px; margin-bottom:8px;'>🏪 {herufi_html}</div>", unsafe_allow_html=True)
    st.sidebar.caption(f"🕒 {muda_kamili}")

    nav_c1, nav_c2 = st.columns([3.5, 1])
    with nav_c1:
        menu_idx = st.selectbox(f"📌 {duka_bg} {T['menu_suf']}", range(len(T["menus"])), format_func=lambda i: T["menus"][i])
    with nav_c2:
        st.write("")
        if st.button(T["logout"], use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.rerun()

    st.sidebar.info(T["nav_tip"])
    if st.sidebar.button(T["logout"], key="side_logout", use_container_width=True):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.session_state.username = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: SALES & PDF RECEIPT ---
    if menu_idx == 0:
        st.header(T["menus"][0])
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info(T["no_stock"])
        else:
            chaguo = st.selectbox(T["sel_prod"], df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_sel = chaguo.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
            st.info(f"{T['price']}: {float(row['bei_kuuzia']):,.0f} | {T['avail']}: {row['idadi_stock']}")
            idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"{T['total']}: {jumla:,.0f}")
            mteja = st.text_input(T["cust_name"])
            simu = st.text_input(T["phone"])
            aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
            if aina == T["full_pay"]:
                lipwa, tarehe_deni = jumla, "None"
            else:
                lipwa_txt = st.text_input(T["amt_paid"])
                lipwa = soma_kiasi(lipwa_txt)
                tarehe_deni = st.text_input(T["due_date"])

            if st.button(T["btn_sale"]):
                if lipwa > jumla:
                    st.error(T["err_overpay"])
                else:
                    jina_mteja_safi = mteja.strip() if mteja.strip() else "Customer"
                    deni = hesabuDeni(jumla, lipwa)
                    hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM miamala")
                    risiti = f"INV-{uid}-{1001 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (uid, risiti, siku_leo, tarehe_leo, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni))
                    cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_sel))
                    conn.commit()
                    st.success(f"{T['sale_done']} | {risiti} | {hali} | {muda_kamili}")
                    sms_text = f"Habari {jina_mteja_safi}, malipo yako ya Tsh {lipwa:,.0f}/= ({row['jina']}) yamepokelewa {st.session_state.jina_duka} ({muda_kamili}). Hali: {hali}. Deni lililobaki: Tsh {deni:,.0f}/=. Asante!"
                    st.text_area("📲 SMS:", sms_text, height=85)
                    wa_link = tengeneza_link_whatsapp(simu, sms_text)
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {jina_mteja_safi}", wa_link)
                    pdf_bytes = tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, lipwa, deni, hali)
                    st.download_button(T["dl_pdf"], data=pdf_bytes, file_name=f"{risiti}.pdf", mime="application/pdf")

    # --- MENU 2: ADD NEW PRODUCT OR RESTOCK ---
    elif menu_idx == 1:
        st.header(T["menus"][1])
        aina_stock = st.radio(T["stock_type"], [T["new_prod"], T["restock"]])

        if aina_stock == T["new_prod"]:
            jina = st.text_input(T["prod_name"])
            nunua_txt = st.text_input(T["buy_price"])
            uza_txt = st.text_input(T["sell_price"])
            idadi = st.number_input(T["init_qty"], min_value=1, step=1)
            if st.button(T["btn_save_prod"]):
                nunua = soma_kiasi(nunua_txt)
                uza = soma_kiasi(uza_txt)
                if not jina.strip() or uza <= 0:
                    st.warning(T["fill_all"])
                else:
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                    kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (uid, kodi, jina.strip(), nunua, uza, idadi, 0, idadi))
                    conn.commit()
                    st.success(f"✅ {jina.strip()} ({kodi}) | {nunua * idadi:,.0f}")
        else:
            df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
            if df_old.empty:
                st.info(T["no_stock"])
            else:
                chaguo_old = st.selectbox(T["sel_prod"], df_old["kodi"] + " - " + df_old["jina"])
                kodi_old = chaguo_old.split(" - ")[0]
                r_old = df_old[df_old["kodi"] == kodi_old].iloc[0]
                stock_zamani = int(r_old["idadi_stock"])
                st.info(f"{T['avail']}: **{stock_zamani}** | {T['buy_price']}: **{float(r_old['bei_kununua']):,.0f}**")
                mzigo_mpya = st.number_input(T["add_qty"], min_value=1, step=1)
                bei_mpya_txt = st.text_input(T["new_buy"], placeholder=f"{float(r_old['bei_kununua']):,.0f}")
                if st.button(T["btn_restock"]):
                    bei_mpya = soma_kiasi(bei_mpya_txt) if bei_mpya_txt.strip() else float(r_old["bei_kununua"])
                    cur.execute("UPDATE stock SET opening_stock = %s, added_stock = %s, idadi_stock = idadi_stock + %s, bei_kununua = %s WHERE user_id = %s AND kodi = %s", (stock_zamani, mzigo_mpya, mzigo_mpya, bei_mpya, uid, kodi_old))
                    conn.commit()
                    st.success(f"✅ {stock_zamani} + {mzigo_mpya} = {stock_zamani + mzigo_mpya}")

    
        # --- MENU 3: STOCK & CAPITAL VALUATION ---
    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi AS Code, jina AS Product, bei_kununua AS Unit_Cost, bei_kuuzia AS Sell_Price, COALESCE(opening_stock, 0) AS Old_Stock, COALESCE(added_stock, 0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info(T["no_stock"])
        else:
            df["Capital_Value"] = df["unit_cost"].astype(float) * df["current_stock"].astype(int)
            df["Expected_Profit"] = (df["sell_price"].astype(float) - df["unit_cost"].astype(float)) * df["current_stock"].astype(int)
            df["Status"] = df["current_stock"].apply(lambda x: "⚠️ LOW STOCK" if int(x) <= 5 else "✅ Available")

            c1, c2 = st.columns(2)
            c1.metric(T["cur_stock_val"], f"{df['Capital_Value'].sum():,.0f}")
            c2.metric(T["td_prof"], f"{df['Expected_Profit'].sum():,.0f}")

            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(T["dl_excel"], data=badili_kuwa_excel(df), file_name="Stock_Capital_Report.xlsx")

    # --- MENU 4: CUSTOMERS, DEBTS & TIMESTAMP LOGS ---
    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti AS Receipt, COALESCE(muda, tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, hali_ya_mteja AS Status FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info(T["no_debts"])
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.error(f"{T['rem_debt']}: {float(df['balance'].astype(float).sum()):,.0f}")
            st.download_button(T["dl_excel"], data=badili_kuwa_excel(df), file_name="Customer_Ledger.xlsx")


    # --- MENU 5: PAY DEBT & SEND SMS ---
    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info(T["no_debts"])
        else:
            chaguo = st.selectbox(T["sel_rec"], df_w["risiti"] + " - " + df_w["jina_mteja"])
            r_sel = chaguo.split(" - ")[0]
            row = df_w[df_w["risiti"] == r_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.info(f"{T['cust_name']}: **{row['jina_mteja']}** ({row['simu_mteja']}) | {T['rem_debt']}: **{deni_sasa:,.0f}**")
            lipa_txt = st.text_input(T["amt_paid"], placeholder=f"{deni_sasa:,.0f}")

            if st.button(T["btn_pay_debt"]):
                lipa_sasa = soma_kiasi(lipa_txt)
                if lipa_sasa <= 0 or lipa_sasa > deni_sasa:
                    st.error(T["err_overpay"])
                else:
                    deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                    hali_mpya = "PAID" if deni_jipya == 0 else "PARTIAL PAID"
                    cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s, muda = %s, tarehe = %s, siku = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, muda_kamili, tarehe_leo, siku_leo, uid, r_sel))
                    conn.commit()
                    st.success(f"✅ {lipa_sasa:,.0f} | **{hali_mpya}** | **{muda_kamili}**")
                    sms_confirm = f"Habari {row['jina_mteja']}, malipo yako ya deni Tsh {lipa_sasa:,.0f}/= (Risiti {r_sel}) yamepokelewa {st.session_state.jina_duka} tarehe {muda_kamili}. Hali: {hali_mpya}. Deni lililobaki: Tsh {deni_jipya:,.0f}/=. Asante!"
                    st.text_area("📲 SMS:", sms_confirm, height=90)
                    wa_link = tengeneza_link_whatsapp(row["simu_mteja"], sms_confirm)
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {row['jina_mteja']}", wa_link)

    # --- MENU 6: SMS REMINDERS ---
    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info(T["no_debts"])
        else:
            for _, r in df_w.iterrows():
                msg = f"Habari {r['jina_mteja']}, tunakukumbusha kulipa deni lako la Tsh {float(r['deni_lililobaki']):,.0f}/= (Risiti {r['risiti']}) kabla ya {r['tarehe_kulipa_deni']}. Asante - {st.session_state.jina_duka}."
                st.text_area(f"{r['jina_mteja']} ({r['simu_mteja']})", msg, height=80)
                wa_link = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                if wa_link:
                    st.link_button(f"📲 WhatsApp -> {r['jina_mteja']}", wa_link)

    # --- MENU 7: DAILY EXPENSES ---
    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input(T["exp_desc"])
        kiasi_txt = st.text_input(T["exp_amt"])
        if st.button(T["btn_save_exp"]):
            kiasi = soma_kiasi(kiasi_txt)
            if not maelezo.strip() or kiasi <= 0:
                st.warning(T["fill_all"])
            else:
                vocha = f"EXP-{random.randint(100, 999)}"
                cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi))
                conn.commit()
                st.success(f"✅ {muda_kamili}!")

        st.subheader(T["rec_exp"])
        df_exp = soma_jedwali(cur, "SELECT vocha AS Voucher, COALESCE(muda, tarehe) AS Time, maelezo AS Description, kiasi AS Amount FROM matumizi WHERE user_id = %s ORDER BY id DESC", (uid,))
        if not df_exp.empty:
            st.dataframe(df_exp, use_container_width=True, hide_index=True)


    # --- MENU 8: CAPITAL, DAILY PROFIT & PRODUCT COST REPORT ---
    elif menu_idx == 7:
        st.header(T["menus"][7])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s ORDER BY id DESC", (uid,))
        df_s = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s", (uid,))

        mtaji_stock_sasa = float((df_s["bei_kununua"].astype(float) * df_s["idadi_stock"].astype(int)).sum()) if not df_s.empty else 0.0
        gharama_bidhaa_zilizouzwa = float((df_m["jumla_bei"].astype(float) - df_m["faida_halisi"].astype(float)).sum()) if not df_m.empty else 0.0
        mtaji_wote_uliowekwa = mtaji_stock_sasa + gharama_bidhaa_zilizouzwa

        df_m_leo = df_m[df_m["tarehe"] == tarehe_leo] if not df_m.empty else pd.DataFrame()
        df_e_leo = df_e[df_e["tarehe"] == tarehe_leo] if not df_e.empty else pd.DataFrame()

        mauzo_leo = float(df_m_leo["jumla_bei"].astype(float).sum()) if not df_m_leo.empty else 0.0
        gharama_bidhaa_leo = float((df_m_leo["jumla_bei"].astype(float) - df_m_leo["faida_halisi"].astype(float)).sum()) if not df_m_leo.empty else 0.0
        matumizi_leo = float(df_e_leo["kiasi"].astype(float).sum()) if not df_e_leo.empty else 0.0
        faida_leo = hesabuFaidaKuu(float(df_m_leo["faida_halisi"].astype(float).sum()) if not df_m_leo.empty else 0.0, matumizi_leo)

        st.subheader(T["cap_ov"])
        c1, c2, c3 = st.columns(3)
        c1.metric(T["tot_cap"], f"{mtaji_wote_uliowekwa:,.0f}")
        c2.metric(T["cur_stock_val"], f"{mtaji_stock_sasa:,.0f}")
        c3.metric(T["cogs"], f"{gharama_bidhaa_zilizouzwa:,.0f}")

        t1, t2, t3, t4 = st.columns(4)
        t1.metric(T["td_sales"], f"{mauzo_leo:,.0f}")
        t2.metric(T["td_cogs"], f"{gharama_bidhaa_leo:,.0f}")
        t3.metric(T["td_exp"], f"{matumizi_leo:,.0f}")
        t4.metric(T["td_prof"], f"{faida_leo:,.0f}")

        st.divider()
        st.subheader(T["daily_prod"])
        if not df_m.empty:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
            df_m["Product_Cost"] = df_m["jumla_bei"] - df_m["faida_halisi"]

            prod_daily = df_m.groupby(["tarehe", "jina_bidhaa"], as_index=False).agg(
                Qty_Sold=("idadi", "sum"),
                Purchase_Cost=("Product_Cost", "sum"),
                Total_Sales=("jumla_bei", "sum"),
                Product_Profit=("faida_halisi", "sum")
            )
            st.dataframe(prod_daily, use_container_width=True, hide_index=True)
            st.download_button(T["dl_excel"], data=badili_kuwa_excel(prod_daily), file_name="Product_Daily_Profit.xlsx")

    # --- MENU 9: AI MARKET PREDICTION ---
    elif menu_idx == 8:
        st.header(T["menus"][8])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
        if df_m.empty:
            st.info(T["no_stock"])
        else:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
            st.subheader(T["top_prod"])
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg(Units_Sold=("idadi", "sum"), Revenue=("jumla_bei", "sum"), Profit=("faida_halisi", "sum")).sort_values(by="Units_Sold", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["Units_Sold"])
            st.dataframe(top_df, use_container_width=True, hide_index=True)
            st.divider()
            st.subheader(T["forecast"])
            siku_z = max(df_m["tarehe"].nunique(), 1)
            p1, p2, p3 = st.columns(3)
            p1.metric(T["n7_sales"], f"{(df_m['jumla_bei'].sum()/siku_z)*7:,.0f}")
            p2.metric(T["n30_sales"], f"{(df_m['jumla_bei'].sum()/siku_z)*30:,.0f}")
            p3.metric(T["n30_prof"], f"{(df_m['faida_halisi'].sum()/siku_z)*30:,.0f}")
            st.divider()
            st.subheader(T["signals"])
            if len(df_m) >= 2:
                nusu = len(df_m) // 2
                f_awali = df_m.iloc[:nusu]["faida_halisi"].mean()
                f_sasa = df_m.iloc[nusu:]["faida_halisi"].mean()
                pct = ((f_sasa - f_awali) / max(f_awali, 1)) * 100
                if pct > 5:
                    st.success(f"🟢 PROFIT RISING (+{pct:.1f}%)")
                elif pct < -5:
                    st.error(f"🔴 PROFIT FALLING ALERT ({pct:.1f}%)")
                else:
                    st.info(f"🟡 PROFIT STABLE ({pct:+.1f}%)")
                st.line_chart(df_m["faida_halisi"].reset_index(drop=True))

    conn.close()
