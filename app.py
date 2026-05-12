import streamlit as st
import pandas as pd
import plotly.express as px

# --- ตั้งค่าลิงก์ Google Sheets ของคุณตรงนี้ ---
# วางลิงก์ที่ได้จาก "Publish to the web" (ที่เป็น .csv) ลงในเครื่องหมายคำพูดด้านล่าง
SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQnHIF8HRAnj7XXbVIGehIzmQ9PSnJEnUn7GOTRoJGhf526yRAPZQcsKwVPmKc0hsDJ_RLz4Z4_6rV3/pub?gid=0&single=true&output=csv"

st.set_page_config(page_title="Khon Kaen Live Dashboard", layout="wide", page_icon="📊")

st.title("📊 ระบบวิเคราะห์ความคิดเห็นชาวขอนแก่น (Live)")
st.markdown("ข้อมูลดึงจาก Google Sheets โดยตรง - อัปเดตข้อมูลที่ต้นทางได้ทันที")

# Dictionary สำหรับแก้คำผิดและจัดกลุ่ม (เหมือนเดิม)
CATEGORIES = {
    "🚧 ถนน/พื้นผิวจราจร": ["ถนน", "หลุม", "บ่อ", "พัง", "ซ่อม", "ราดยาง", "ลาดยาง", "ขรุขระ", "ถถน"],
    "🚦 จราจร/ไฟแดง": ["ไฟแดง", "ไฟเขียว", "จราจร", "รถติด", "สัญญาณไฟ", "ยูเทิร์น", "กลับรถ", "ตำรวจ", "แยก", "ไฟเเดง"],
    "🌊 น้ำท่วม/ท่อระบายน้ำ": ["น้ำท่วม", "นํ้าท่วม", "น้ามท่วม", "ท่วม", "ท่อ", "ระบายน้ำ", "ประปา", "น้ำขัง", "น้ำ"],
    "🗑️ ความสะอาด/ขยะ": ["ขยะ", "สะอาด", "เหม็น", "รก", "สกปรก", "กลิ่น"],
    "👔 การบริหาร/ผู้นำ": ["นายก", "ผู้บริหาร", "เทศบาล", "อบจ", "วิสัยทัศน์", "งบ"],
    "🚶 ฟุตบาท/ทางเท้า": ["ฟุตบาท", "ทางเท้า", "คนเดิน", "สายไฟ", "สายสื่อสาร", "ทางม้าลาย"],
    "🚌 ขนส่งสาธารณะ": ["รถเมล์", "สองแถว", "ขนส่ง", "แท็กซี่", "บขส", "สมาร์ทบัส", "รถสาธารณะ", "รถโดยสาร"],
    "👮 วินัยจราจร/ที่จอดรถ": ["จอดรถ", "มักง่าย", "ย้อนศร", "วินัย", "ซ้อนคัน", "จับ", "หมวกกันน็อค"]
}

def get_categories(text):
    if not isinstance(text, str): return ["อื่นๆ"]
    text_lower = text.lower()
    cats = []
    for cat, keywords in CATEGORIES.items():
        if any(kw in text_lower for kw in keywords):
            cats.append(cat)
    return cats if cats else ["อื่นๆ"]

# ฟังก์ชันดึงข้อมูลจาก Google Sheets
@st.cache_data(ttl=600) # อัปเดตข้อมูลทุกๆ 10 นาที
def load_data(url):
    try:
        return pd.read_csv(url)
    except:
        return None

df = load_data(SHEET_URL)

if df is not None:
    # ประมวลผลข้อมูล
    comment_col = df.columns[0]
    comments = df[comment_col].dropna().astype(str).tolist()
    df_processed = pd.DataFrame({"ความคิดเห็น": comments})
    df_processed['หมวดหมู่'] = df_processed['ความคิดเห็น'].apply(get_categories)

    # แตกหมวดหมู่
    df_exploded = df_processed.explode('หมวดหมู่')
    category_counts = df_exploded['หมวดหมู่'].value_counts().reset_index()
    category_counts.columns = ['หมวดหมู่ปัญหา', 'จำนวนเสียง']
    category_counts = category_counts[category_counts['หมวดหมู่ปัญหา'] != 'อื่นๆ']

    # แสดงผล Dashboard
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("📈 ปัญหาที่คนพูดถึงมากที่สุด")
        fig = px.bar(category_counts, x="จำนวนเสียง", y="หมวดหมู่ปัญหา", orientation='h',
                     color="จำนวนเสียง", color_continuous_scale="Reds", text="จำนวนเสียง")
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🍩 สัดส่วนปัญหา")
        fig_pie = px.pie(category_counts, values="จำนวนเสียง", names="หมวดหมู่ปัญหา", hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("📝 กรองดูความคิดเห็น")
    selected_cat = st.selectbox("เลือกหมวดหมู่ที่ต้องการอ่าน:", ["ทั้งหมด"] + list(CATEGORIES.keys()))
    if selected_cat == "ทั้งหมด":
        st.dataframe(df_processed[['ความคิดเห็น']], use_container_width=True)
    else:
        filtered = df_processed[df_processed['หมวดหมู่'].apply(lambda x: selected_cat in x)]
        st.dataframe(filtered[['ความคิดเห็น']], use_container_width=True)
else:
    st.error("ไม่สามารถดึงข้อมูลจาก Google Sheets ได้ กรุณาตรวจสอบลิงก์ในหน้า Publish to the web อีกครั้ง")
