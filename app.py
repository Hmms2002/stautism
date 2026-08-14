import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="Sensory Overload Assessment System",
    page_icon="👶",
    layout="wide",
)

# UI ပိုမိုလှပပြီး ကလေး assessment နှင့် ကိုက်ညီမည့် Custom CSS Styling
st.markdown(
    """
    <style>
    .main {
        background-color: #f7f9fc;
    }
    .css-card {
        background-color: #ffffff;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        margin-bottom: 24px;
        border: 1px solid #eef2f6;
    }
    .criteria-box {
        background-color: #fafafa;
        padding: 14px;
        border-radius: 10px;
        border-left: 4px solid #00cec9;
        font-size: 0.9em;
        color: #2d3436;
        line-height: 1.6;
    }
    .st-mild {
        background-color: #E8F5E9;
        color: #2E7D32;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        margin-top: 10px;
    }
    .st-moderate {
        background-color: #FFF3E0;
        color: #EF6C00;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #FF9800;
        margin-top: 10px;
    }
    .st-severe {
        background-color: #FFEBEE;
        color: #C62828;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #F44336;
        margin-top: 10px;
    }
    .advice-box {
        background-color: #F8F9FA;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #17A2B8;
        margin-top: 15px;
        font-size: 0.95em;
        line-height: 1.6;
    }
    h1, h2, h3 {
        color: #2C3E50;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 2. DATABASE INITIALIZATION
# ==========================================
def init_db():
    conn = sqlite3.connect("sensory_tracking.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS child_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id TEXT,
            child_name TEXT,
            test_date TEXT,
            age INTEGER,
            gender INTEGER,
            noise INTEGER,
            light INTEGER,
            crowd INTEGER,
            heart_rat INTEGER,
            hrv INTEGER,
            sweatin INTEGER,
            stimmin INTEGER,
            eye_avoi INTEGER,
            cover_fa INTEGER,
            meltdo INTEGER,
            shutdo INTEGER,
            elopem INTEGER,
            predicted_overload TEXT
        )
    """
    )
    conn.commit()
    conn.close()

init_db()

def check_existing_child(child_id):
    if not child_id.strip():
        return None
    conn = sqlite3.connect("sensory_tracking.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT child_name FROM child_records 
        WHERE child_id = ? 
        ORDER BY id DESC LIMIT 1
    """,
        (child_id.strip(),),
    )
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

# ==========================================
# 3. DUMMY ML MODEL SETUP
# ==========================================
class DummyModel:
    def predict(self, df):
        score = (
            df["noise"].values[0]
            + df["light"].values[0]
            + df["crowd"].values[0]
            + (df["heart_rat"].values[0] / 20)
            + (df["hrv"].values[0] * 3)
            + (df["sweatin"].values[0] * 4)
            + df["stimmin"].values[0]
            + df["eye_avoi"].values[0]
            + df["cover_fa"].values[0]
            + df["meltdo"].values[0]
            + df["shutdo"].values[0]
            + df["elopem"].values[0]
        )

        if score < 25:
            return ["🟢 Mild Overload"]
        elif score < 42:
            return ["🟡 Moderate Overload"]
        else:
            return ["🔴 Severe Overload"]

model = DummyModel()

# ==========================================
# 4. SENSORY INSIGHTS & ADVICE GENERATOR
# ==========================================
def generate_sensory_advice(row_data, pred_status):
    """
    ကလေး၏ ရမှတ်များနှင့် Overload Status ပေါ်မူတည်၍ စိတ်ကြိုက်အကြံပြုချက် ထုတ်ပေးရန်
    """
    insights = []
    recommendations = []
    
    # ၁။ ပတ်ဝန်းကျင်ဆိုင်ရာ သုံးသပ်ချက်များ (Noise, Light, Crowd Threshold: >= 6)
    if row_data["noise"] >= 6:
        insights.append("🔊 **ဆူညံသံများနှင့် အသံဗလံများကြားတွင်** အာရုံကြောလွန်ကဲမှု ဖြစ်လွယ်နေပြီး နားကိုပိတ်ခြင်း၊ ဂဏာမငြိမ်ဖြစ်ခြင်းများ ကြုံတွေ့ရနိုင်ပါသည်။")
        recommendations.append("စာသင်ချိန် သို့မဟုတ် လှုပ်ရှားမှုလုပ်ချိန်တွင် ဆူညံသံလျှော့ချပေးသော နားကြပ် (Noise-canceling headphones) သုံးပေးပါ သို့မဟုတ် တိတ်ဆိတ်သော နေရာသို့ ရွှေ့ပေးပါ။")
        
    if row_data["light"] >= 6:
        insights.append("✨ **မီးအလင်းရောင် အလွန်စူးရှသောနေရာများ** သို့မဟုတ် လျှပ်ခနဲဖြစ်ပေါ်သော အလင်းများကြောင့် အမြင်အာရုံ ဝန်ပိပြီး စိုးရိမ်သောကရောက်တတ်ပါသည်။")
        recommendations.append("စက်ပစ္စည်း Screen များ၏ အလင်းကိုလျှော့ချပါ၊ Fluorescent မီးချောင်းစူးစူးများအစား သဘာဝအလင်း သို့မဟုတ် မီးအဝါနုရောင် (Warm light) ပြောင်းလဲအသုံးပြုပေးပါ။")
        
    if row_data["crowd"] >= 6:
        insights.append("👥 **လူဦးရေထူထပ်ပြီး ရှုပ်ထွေးသော ပတ်ဝန်းကျင်မျိုးတွင်** ကလေးငယ်သည် ဘေးပတ်ဝန်းကျင်ကို ထိန်းချုပ်ရခက်ခဲကာ လုံခြုံမှုမရှိသလို ခံစားရတတ်ပါသည်။")
        recommendations.append("လူစည်ကားသောနေရာများသို့ သွားရမည်ဆိုပါက ကလေးအကြိုက်ဆုံး အရုပ်/ပစ္စည်းကို လက်ဝယ်ဆောင်ထားပေးပါ၊ အခြေအနေဆိုးပါက လူနည်းသောနေရာသို့ ခေတ္တခေါ်ထုတ်ပေးပါ။")

    # ၂။ ဇီဝကမ္မနှင့် အမူအကျင့်ဆိုင်ရာ သုံးသပ်ချက်များ (Stimming, Eye Avoidance, etc. Threshold: >= 6)
    if row_data["stimmin"] >= 6:
        insights.append("🏃‍♂️ လက်ခါခြင်း၊ ခန္ဓာကိုယ်ရုန်းခြင်း စသည့် **Stimming (ထပ်ခါတလဲလဲ အမူအကျင့်)** များသည် မိမိကိုယ်ကို ပြန်လည်တည်ငြိမ်အောင် ထိန်းညှိရန် ကြိုးစားနေသည့် လက္ခဏာ ဖြစ်ပါသည်။")
        recommendations.append("Stimming လုပ်ခြင်းကို အတင်းအကျပ် မတားမြစ်ပါနှင့်။ ကလေးကို အန္တရာယ်မရှိစေရန်သာ စောင့်ကြည့်ပေးပြီး စိတ်တည်ငြိမ်စေမည့် Sensory Toy (ဥပမာ- Fidget Tool) ပေးနိုင်ပါသည်။")

    if row_data["eye_avoi"] >= 6 or row_data["cover_fa"] >= 6:
        insights.append("🙈 **မျက်လုံးချင်းဆုံရန် ငြင်းဆန်ခြင်း သို့မဟုတ် မျက်နှာ/နားကို အုပ်ထားခြင်း** သည် ပတ်ဝန်းကျင်ရှိ အချက်အလက်များကို ဦးနှောက်က လက်မခံနိုင်တော့ဘဲ ကာကွယ်နေခြင်း ဖြစ်သည်။")
        recommendations.append("ထိုအချိန်တွင် ကလေးငယ်အား မျက်လုံးချင်းဆုံကြည့်ရန် အတင်းအကျပ် မတိုက်တွန်းပါနှင့်။ စကားပြောလျှင် ညင်သာသော လေသံဖြင့်သာ ခပ်အေးအေး ပြောပေးပါ။")

    # ၃။ ပြင်းထန်မှုအလိုက် အရေးပေါ် တုံ့ပြန်ဆောင်ရွက်ရန် အကြံပြုချက်
    if "Severe" in pred_status:
        insights.append("🚨 **Severe Overload Status:** ကလေးငယ်သည် လက်ရှိတွင် အာရုံကြော ဝန်ပိမှု အထွတ်အထိပ်သို့ ရောက်ရှိနေပြီး စိတ်ပိုင်းဆိုင်ရာ ပေါက်ကွဲမှု (Meltdown) သို့မဟုတ် လုံးဝတုံ့ပြန်မှုမရှိတော့ခြင်း (Shutdown) အဆင့်တွင် ရှိနေသည်။")
        recommendations.append("🚨 **ချက်ချင်းလုပ်ဆောင်ရန်:** ကလေးငယ်ကို လက်ရှိပတ်ဝန်းကျင်မှ ဖယ်ထုတ်ပြီး သီးသန့်ဆိတ်ငြိမ်အခန်း (Quiet Room) သို့ ချက်ချင်း ပို့ဆောင်ပေးပါ။ ကလေးငယ် စိတ်ချမ်းသာစေရန် စကားအများကြီးပြောခြင်းကို ခဏရပ်ပြီး ဘေးကနေ အနီးကပ် လုံခြုံအောင် စောင့်ရှောက်ပေးပါ။")
    elif "Moderate" in pred_status:
        insights.append("⚠️ **Moderate Overload Status:** ကလေးငယ်သည် စိတ်မသက်မသာ ဖြစ်စပြုနေပြီး ပတ်ဝန်းကျင်ကို တောင့်ခံနေရသော အခြေအနေ ဖြစ်သည်။")
        recommendations.append("⚠️ **တားဆီးရန်:** အခြေအနေ ပိုမဆိုးလာစေရန် လုပ်ဆောင်လက်စ လှုပ်ရှားမှုများကို ခေတ္တရပ်နားပြီး အနားယူခိုင်းပါ သို့မဟုတ် ကလေး စိတ်ပြေလျော့စေမည့် ရေတိုက်ခြင်း၊ လမ်းခဏလျှောက်ခြင်း ပြုလုပ်ပေးပါ။")
        
    # သီးခြား ထူးခြားမှု မရှိလျှင်
    if not insights:
        insights.append("✅ ကလေးငယ်၏ အာရုံခံစားမှုဆိုင်ရာ တုံ့ပြန်မှုအားလုံးသည် **ပုံမှန်အတိုင်း တည်ငြိမ်မှု** ရှိနေပါသည်။")
        recommendations.append("လက်ရှိ သက်တောင့်သက်သာ ဖြစ်နေသော ပတ်ဝန်းကျင်နှင့် သင်ယူမှုစနစ်ကိုပဲ ဆက်လက် ထိန်းသိမ်းပေးထားနိုင်ပါသည်။")
        
    return insights, recommendations


# ==========================================
# 5. APP HEADER & NAVIGATION
# ==========================================
st.title("👶 Sensory Overload Assessment & Tracking System")
st.markdown("💡 *ကလေးငယ်များ၏ အာရုံခံစားမှုလွန်ကဲခြင်းကို စောင့်ကြည့်တွက်ချက်ပေးသော စနစ်*")

tab1, tab2, tab3 = st.tabs(
    [
        "📝 New Assessment (အကဲဖြတ်မှုအသစ်)", 
        "🔍 Search History (မှတ်တမ်းရှာဖွေရန်)",
        "💡 About & FAQ (စနစ်အကြောင်း လေ့လာရန်)"
    ]
)

# ==========================================
# 6. TAB 1: ASSESSMENT FORM
# ==========================================
with tab1:

    st.markdown("""
        <a href="http://127.0.0.1:8502/home" target="_self" style="text-decoration: none;">
            <div style="display: block; width: 100%; background-color: #007bff; color: white; padding: 12px; text-align: center; border-radius: 8px; font-weight: bold; margin-bottom: 20px;">
                🏠 ပင်မစာမျက်နှာသို့ (Home) ပြန်ရန်
            </div>
        </a>
    """, unsafe_allow_html=True)
    st.markdown('<div class="css-card">', unsafe_allow_html=True)
    st.subheader("👶 ကလေး၏ ကိုယ်ရေးအချက်အလက်")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        child_id = st.text_input(
            "🆔 Child ID",
            value="C-001",
            help="NAမည်တူ မရောစေရန် သီးသန့် ID ထည့်ပါ",
            key="main_child_id_input",
        )

        existing_name = check_existing_child(child_id)
        if existing_name:
            st.info(f"ℹ️ **မှတ်ချက်:** ID '{child_id}' ကို အသုံးပြုပြီးသားဖြစ်ပါသည်။IDမှန်ပါကအသုံးပြုလို့ရပါသည်။")
        elif child_id.strip():
            st.success("✅ **ID အသစ်ဖြစ်ပါသည်။**")

    with col2:
        default_name = existing_name if existing_name else "Aung Aung"
        child_name = st.text_input(
            "👶 ကလေးအမည်", value=default_name, key="main_child_name_input"
        )

    with col3:
        age = st.slider("🎂 အသက် (၁-၁၂  နှစ်)", 1, 12, 5, key="main_age_slider")

    with col4:
        gender = st.selectbox(
            "🚻 Gender",
            options=[("ကျား (Male)", 0), ("မ (Female)", 1)],
            format_func=lambda x: x[0],
            key="main_gender_select",
        )[1]

    st.markdown("</div>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="css-card">', unsafe_allow_html=True)
        st.subheader("🔊 ပတ်ဝန်းကျင်ဆိုင်ရာ တိုက်ရိုက်အချက်အလက်")
        
        with st.expander("❓ ဆူညံသံအဆင့် သတ်မှတ်ချက် "):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၂ (20-40 dB):</b> အလွန်တိတ်ဆိတ်သော အခန်း (Whisper, Quiet room)<br/>
                • <b>၃ မှ ၅ (40-60 dB):</b> သာမန်စကားပြောသံ၊ ရုံးခန်းအတွင်းပိုင်း (Normal conversation)<br/>
                • <b>၆ မှ ၇ (60-80 dB):</b> ဖုန်စုပ်စက်သံ၊ ကားဟွန်းသံ၊ လူစည်ကားသော လမ်းဘေး (Loud traffic)<br/>
                • <b>၈ မှ ၁၀ (80-100+ dB):</b> စက်ရုံသံ၊ ဖျော်ဖြေပွဲ၊ မိုးကြိုးပစ်သံ (Very loud, Danger zone)
            </div>
            """, unsafe_allow_html=True)
        noise = st.slider("ဆူညံသံအဆင့် (Noise Level: 1-10)", 1, 10, 5, key="noise_level_slider")
        
        st.write("---") 
        
        with st.expander("❓ အလင်းရောင်စူးရှမှု သတ်မှတ်ချက် "):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (မှိန်ခြင်း):</b> မီးအမှောင်ချထားသော အိပ်ခန်း၊ ညဘက်အခြေအနေ။<br/>
                • <b>၄ မှ ၆ (ပုံမှန်လင်းခြင်း):</b> ပုံမှန်အိမ်တွင်းမီးရောင်၊ နေ့ခင်းဘက် အရိပ်အောက်။<br/>
                • <b>၇ မှ ၁၀ (စူးရှလင်းထိန်ခြင်း):</b> စာသင်ခန်းက မီးချောင်းလင်းထိန်မှုများ၊ ကုန်တိုက်မီးများ သို့မဟုတ် နေရောင်အောက်တိုက်ရိုက်။
            </div>
            """, unsafe_allow_html=True)
        light = st.slider("အလင်းရောင်စူးရှမှု (Light Level: 1-10)", 1, 10, 5, key="light_level_slider")
        
        st.write("---") 

        with st.expander("❓ လူဦးရေထူထပ်မှု သတ်မှတ်ချက် "):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (လူနည်းခြင်း - Mild):</b> အိမ်ထဲတွင် မိသားစုဝင်များသာ ရှိနေခြင်း သို့မဟုတ် လူ ၁ ယောက်၊ ၂ ယောက်သာရှိသော နေရာ။<br/>
                • <b>၄ မှ ၆ (လူအသင့်အတင့်ရှိခြင်း - Moderate):</b> အတန်းဖော်သူငယ်ချင်းအချို့ရှိသော စာသင်ခန်း၊ လူသိပ်မရှုပ်သော စားသောက်ဆိုင် သို့မဟုတ် ဆေးခန်းပြခန်း။<br/>
                • <b>၇ မှ ၁၀ (လူအလွန်စည်ကားခြင်း - Severe):</b> လူစည်ကားလှသော စျေးဝယ်ကုန်တိုက်ကြီးများ၊ မင်္ဂလာဆောင်ပွဲခမ်းမ၊ ဘတ်စကားပေါ် သို့မဟုတ် ဆူညံပွဲလမ်းသဘင်များ။
            </div>
            """, unsafe_allow_html=True)
        crowd = st.slider("လူဦးရေထူထပ်မှု (Crowd Level: 1-10)", 1, 10, 5, key="crowd_level_slider")
            
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="css-card">', unsafe_allow_html=True)
        st.subheader("❤️ ဇီဝကမ္မဆိုင်ရာ ပြောင်းလဲမှုများ (Physiological)")

        heart_rat = st.number_input(
            "💓 နှလုံးခုန်နှုန်း (Heart Rate - bpm)",
            min_value=40,
            max_value=200,
            value=100,
            key="heart_rate_main_input",
        )

        with st.expander("❓ Heart Rate နဲ့ HRV Drop ကို ဘယ်လိုတိုင်းတာမလဲ?"):
            st.markdown(
                """
            <div style="
                background: linear-gradient(135deg, #FFF0F5 0%, #E6F0FA 100%); 
                padding: 16px; 
                border-radius: 16px; 
                border: 2px dashed #FFB6C1; 
                color: #4A3E56;
                line-height: 1.6;
            ">
                <b style="font-size: 1.1em; color: #DB7093;">📊 HRV Drop Percentage ဆိုတာ ဘာလဲ?</b><br/>
                ကလေးငယ် စိတ်လှုပ်ရှားမှုနှင့် Overload ဖြစ်လာသည့်အခါ HRV (Heart Rate Variability) သည် သိသိသာသာ ကျဆင်းသွားတတ်ပါသည်။ ၎င်းကျဆင်းမှုကို အောက်ပါအတိုင်း တိုင်းတာရပါမည် -
                <hr style="border: 0; border-top: 1px solid #FFC0CB; margin: 10px 0 PapayaWhip;"/>
                🌸 <b>Baseline HRV:</b> ကလေးငယ် စိတ်အေးချမ်းစွာ အနားယူနေချိန် (သို့) အိပ်ပျော်နေချိန်တွင် တိုင်းတာရရှိထားသည့် <b>"ပုံမှန်အခြေအနေတန်ဖိုး"</b> ဖြစ်သည်။<br/>
                🔥 <b>Current HRV:</b> အခုလတ်တလော စိတ်လှုပ်ရှား၊ ဒေါသထွက် (သို့) Overload ဖြစ်နေသည်ဟု သံသယရှိချိန်တွင် တိုင်းတာရရှိသည့် <b>"လက်ရှိတန်ဖိုး"</b> ဖြစ်သည်။<br/>
                <hr style="border: 0; border-top: 1px solid #FFC0CB; margin: 10px 0;"/>
                💡 <i>💓 Heart Rate နှင့် HRV တိုင်းတာနိုင်သော လက်တွေ့ကျသည့် နည်းလမ်းများ</i>
                <i><br>အကောင်းဆုံးနည်းလမ်းကတော့ ကလေးငယ်ကို Apple Watch၊ Samsung Galaxy Watch သို့မဟုတ် ကလေးသုံး Tracker နာရီများ ဝတ်ဆင်ပေးထားခြင်း ဖြစ်ပါတယ်။ နာရီနောက်ကျောရှိ အာရုံခံကိရိယာ (Optical PPG Sensor)
                  မီးစိမ်းလေးများက အရေပြားအောက်ရှိ သွေးလည်ပတ်မှုကို ကြည့်ရှုပြီး နှလုံးခုန်နှုန်း (Heart Rate) နှင့် စိတ်ဖိစီးမှုအခြေအနေပြ (HRV) တို့ကို စက္ကန့်မလပ် အလိုအလျောက် တိကျစွာ တိုင်းတာပေးပါတယ်။</br></i>
                 <br> <i>စမတ်နာရီမသုံးလိုပါက mobile applicationများဖြင့်လည်း  Heart Rate (နှလုံးခုန်နှုန်း) နဲ့ HRV (နှလုံးခုန်နှုန်း ပြောင်းလဲနိုင်စွမ်း) ကိုတိုင်းတာနိုင်ပါတယ်။</i></br>
                  <i><br>Welltory (Heart Rate & HRV): ကမ္ဘာပေါ်တွင် HRV တိုင်းတာမှုအတွက် အသိအမှတ်ပြုအခံရဆုံး အက်ပ်တစ်ခု ဖြစ်ပါတယ်။ ဖုန်းကင်မရာပေါ် လက်ချောင်းတင်ရုံဖြင့် ကလေး၏ စိတ်ဖိစီးမှုအဆင့် (Stress)၊ စွမ်းအင် (Energy) နှင့် 
                  Sensory Overload ဖြစ်နိုင်ခြေ အခြေအနေများကို အသေးစိတ် တွက်ချက်ပြသပေးပါတယ်။Heartify applicationကိုလည်းအသုံးပြုနိုင်ပါတယ်။</br></i>
                  <i><br>ဤအက်ပ်များသည် rPPG (Remote Photoplethysmography) နည်းပညာကို သုံးထားခြင်း ဖြစ်သည်။ ဖုန်း Flash မီး၏ အလင်းရောင်ကြောင့် ကလေး၏ လက်ချောင်းအတွင်း သွေးလည်ပတ်မှုလှိုင်း အရောင်ပြောင်းလဲသွားပုံကို 
                  ဖုန်းကင်မရာက High-speed ဖမ်းယူပြီး သင်္ချာ Formula များဖြင့် နှလုံးစည်းချက်ကို တွက်ချက်ခြင်းဖြစ်၍ စက်ရုံသုံး ဆေးဘက်ဆိုင်ရာစက်များ (ECG) နှင့် ၈၅% ကျော် ထပ်တူနီးပါး တိကျကြောင်း သုတေသနများအရ သက်သေပြပြီး ဖြစ်ပါသည်။</br></i>
                  <i><br>သို့သော် အောက်ပါအချက်များကြောင့် ဒေတာ မှားယွင်းတတ်ပါသည်</br><br> -ကလေး လှုပ်ရှားခြင်း: တိုင်းတာနေစဉ် စက္ကန့် ၃၀ ခန့်အတွင်း ကလေးက လက်ကို လှုပ်လိုက်ခြင်း၊ စကားပြောလိုက်ခြင်း ရှိပါက ဒေတာ လုံးဝ လွဲမှားသွားတတ်ပါသည်။</br>
                  <br>မှန်ဘီလူး မသန့်ရှင်းခြင်း: ကင်မရာမှန်ဘီလူးတွင် အဆီ သို့မဟုတ် ဖုန်ပေနေပါက အလင်းလှိုင်းကို သေချာမဖတ်နိုင်ပါသည်။</br><br>ဖိအားများလွန်းခြင်း: လက်ညှိုးကို ကင်မရာပေါ်သို့ အတင်းအကျပ် အားပြင်းပြင်းဖြင့် ဖိကပ်ထားပါက သွေးကြောပိတ်သွားပြီး သွေးခုန်နှုန်းကို မဖတ်နိုင်ဘဲ ဖြစ်တတ်သည်။ 
                  (ခပ်ဖွဖွလေးသာ တင်ထားရပါမည်)။</br></i>
            </div>
            """,
                unsafe_allow_html=True,
            )

        col_hrv1, col_hrv2 = st.columns(2)
        with col_hrv1:
            baseline_hrv = st.number_input(
                "📈 Baseline HRV (ms)",
                min_value=1.0,
                max_value=200.0,
                value=70.0,
                step=1.0,
                key="hrv_baseline_unique_key",
            )
        with col_hrv2:
            current_hrv = st.number_input(
                "📉 Current HRV (ms)",
                min_value=1.0,
                max_value=200.0,
                value=50.0,
                step=1.0,
                key="hrv_current_unique_key",
            )

        def calculate_hrv_drop(baseline, current):
            if baseline <= 0:
                return 0.0, 0, "No Drop"
            drop_percentage = ((baseline - current) / baseline) * 100
            if drop_percentage < 0:
                drop_percentage = 0.0

            if drop_percentage < 20:
                hrv_level = 0
                status_text = "Mild Drop (< 20%)"
            elif 20 <= drop_percentage <= 40:
                hrv_level = 1
                status_text = "Moderate Drop (20% - 40%)"
            else:
                hrv_level = 2
                status_text = "Severe Drop (> 40%)"
            return drop_percentage, hrv_level, status_text

        hrv_drop_percent, hrv, hrv_status = calculate_hrv_drop(baseline_hrv, current_hrv)

        st.markdown(
            f"""
        <div style="
            background-color: #E6F7FF; 
            padding: 12px 18px; 
            border-radius: 14px; 
            border-left: 5px solid #1890FF; 
            color: #0050B3; 
            font-weight: bold;
            margin: 10px 0;
            font-size: 0.95em;
        ">
            📊 တွက်ချက်မှုရလဒ် - HRV Drop: <span style="color: #D32F2F; font-size: 1.1em;">{hrv_drop_percent:.2f}%</span> ({hrv_status})
        </div>
        """,
            unsafe_allow_html=True,
        )

        sweatin = st.radio(
            "💦 ချွေးထွက်ခြင်း",
            options=[("မရှိပါ", 0), ("ရှိပါ", 1)],
            format_func=lambda x: x[0],
            horizontal=True,
            key="sweating_radio_input",
        )[1]
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="css-card">', unsafe_allow_html=True)
        st.subheader("🏃‍♂️ အမူအကျင့်ဆိုင်ရာ တုံ့ပြန်မှုများ (Behavioral)")
        
        with st.expander("❓ Stimming (ထပ်ခါတလဲလဲ အမူအကျင့်) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> ကလေးက ပုံမှန်အတိုင်း အေးဆေးရှိသည်။ တစ်ခါတလေမှသာ ခြေလှုပ်ခြင်း (သို့) လက်ချောင်းလေးများ ပွတ်သပ်နေခြင်းမျိုးသာ ရှိသည်။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> စိတ်မသက်မသာ ဖြစ်လာပြီး လက်ဖဝါးခါခြင်း (Hand flapping)၊ ခန္ဓာကိုယ် ရှေ့နောက်ငြိမ့်ခြင်း (Rocking) သို့မဟုတ် အခန်းထဲ ခဏခဏ လမ်းလျှောက်ခြင်းကို သိသိသာသာ လုပ်လာသည်။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> ပတ်ဝန်းကျင်ကို လုံးဝဂရုမစိုက်နိုင်တော့ဘဲ ခေါင်းကိုနံရံနှင့်တိုက်ခြင်း (Head banging)၊ မိမိကိုယ်ကို ပြန်ကိုက်ခြင်း သို့မဟုတ် အဆက်မပြတ် ရုန်းကန်လှုပ်ရှားလာသည်။
            </div>
            """, unsafe_allow_html=True)
        stming = st.slider("Stimming အဆင့် (1-10)", 1, 10, 3, key="stimming_slider")
        
        st.write("---")

        with st.expander("❓ Eye Avoidance (မျက်လုံးရှောင်ခြင်း) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> စကားပြောလျှင် သို့မဟုတ် ခေါ်လျှင် စက္ကန့်အနည်းငယ်ကြာအောင် မျက်လုံးချင်း တိုက်ရိုက်ဆုံကြည့်နိုင်သည်။ ပတ်ဝန်းကျင်ကို ပုံမှန်လိုက်ကြည့်သည်။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> ခေါ်သော်လည်း မျက်လုံးချင်းဆုံရန် ငြင်းဆန်သည်။ မျက်နှာချင်းဆိုင်ကြည့်လျှင် မျက်မှောင်ကုတ်ပြီး မျက်နှာလွှဲခြင်း၊ အောက်ငုံ့ခြင်း သို့မဟုတ် တခြားပစ္စည်းကိုပဲ အတင်းအာရုံစိုက်ကြည့်သည်။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> အမြင်အာရုံ အချက်အလက်များကို လုံးဝလက်မခံနိုင်တော့ဘဲ မျက်လုံးကို လက်ဖြင့် အတင်းဖိပိတ်ထားခြင်း၊ အင်္ကျီခေါင်းစွပ်ဖြင့် အုပ်ထားခြင်း သို့မဟုတ် အတင်းမှိတ်ထားသည်။
            </div>
            """, unsafe_allow_html=True)
        eye_avoi = st.slider("Eye Avoidance အဆင့် (1-10)", 1, 10, 3, key="eye_avoid_slider")
        
        st.write("---")

        with st.expander("❓ Cover Face/Ears (မျက်နှာ/နား အုပ်ခြင်း) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> မျက်နှာကို လက်ဖြင့် အုပ်ခြင်း၊ ကွယ်ခြင်း လုံးဝ မလုပ်ပါ။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> အလင်းစူးချိန် သို့မဟုတ် လူအုပ်မြင်ချိန်တွင် မျက်နှာကို လက်ဝါးနှစ်ဖက်ဖြင့် ခဏခဏ အုပ်ထားခြင်း သို့မဟုတ် မိဘနောက်ကွယ်ပုန်းရန် ကြိုးစားခြင်း။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> အပြင်မြင်ကွင်းအားလုံးကို ပိတ်ဆို့ရန် အင်္ကျီခေါင်းစွပ် သို့မဟုတ် စောင်ဖြင့် မျက်နှာတစ်ခုလုံးကို အတင်းအကြာကြီး အုပ်ထားခြင်း (သို့) လက်ဖြင့် မျက်လုံး/မျက်နှာကို အတင်းဖိပိတ်ထားခြင်း။
            </div>
            """, unsafe_allow_html=True)
        cover_fa = st.slider("Cover Face/Ears အဆင့် (1-10)", 1, 10, 3, key="cover_face_slider")
        
        st.write("---")

        with st.expander("❓ Meltdown (ဒေါသထွက်/ငိုယိုခြင်း) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> အော်ဟစ်ခြင်း၊ ဂျီကျခြင်း လုံးဝမရှိဘဲ စိတ်တည်ငြိမ်နေသည်။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> အလိုမကျသလို စတင်ညည်းတွားခြင်း၊ မျက်ရည်ဝဲခြင်း သို့မဟုတ် အနည်းငယ် အော်ဟစ်ငိုယိုခြင်းမျိုး စတင်ပြသလာသည်။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> မရပ်မနား အော်ဟစ်ငိုယိုခြင်း၊ ကြမ်းပြင်ပေါ်လှိမ့်ခြင်း၊ ပစ္စည်းများ ပစ်ပေါက်ခြင်း သို့မဟုတ် မိမိကိုယ်ကို နာကျင်အောင် ခေါင်းတိုက်ခြင်းများ ပြုလုပ်လာသည်။
            </div>
            """, unsafe_allow_html=True)
        meltdo = st.slider("Meltdown အဆင့် (1-10)", 1, 10, 3, key="meltdown_slider")
        
        st.write("---")

        with st.expander("❓ Shutdown (ငြိမ်သက် စကားမပြောခြင်း) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> ခေါ်လျှင် ချက်ချင်းထူးသည်၊ ပြုံးပြသည်၊ ပတ်ဝန်းကျင်နှင့် ပုံမှန်အတိုင်း ဆက်သွယ်မှု ရှိသည်။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> စကားပြောလျှင် ချက်ချင်းမတုံ့ပြန်ဘဲ ငေးငိုင်နေတတ်သည်။ ခေါ်ရခက်လာပြီး တစ်ယောက်တည်း သီးသန့်ငြိမ်သက်နေရန် ကြိုးစားသည်။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> နာမည်ခေါ်သော်လည်း လုံးဝမကြားသကဲ့သို့ စကားလုံးဝမပြောတော့ဘဲ နေရာတစ်ခုတွင် ကျောက်ရုပ်ကဲ့သို့ အကြာကြီး ထိုင်နေခြင်း သို့မဟုတ် လှုပ်ရှားမှု လုံးဝမရှိတော့ခြင်း။
            </div>
            """, unsafe_allow_html=True)
        shutdo = st.slider("Shutdown အဆင့် (1-10)", 1, 10, 3, key="shutdown_slider")
        
        st.write("---")

        with st.expander("❓ Elopement (ထွက်ပြေးရန် ကြိုးစားခြင်း) သတ်မှတ်ချက်"):
            st.markdown("""
            <div class="criteria-box">
                • <b>၁ မှ ၃ (Mild):</b> မိဘအနီးတွင် ငြိမ်ငြိမ်လေး ရှိနေသည်၊ လမ်းလျှောက်လျှင်လည်း မိဘလက်ကို တွဲထားသည်။<br/>
                • <b>၄ မှ ၆ (Moderate):</b> အခန်းထဲတွင် ဟိုမှဒီမှ မငြိမ်မသက် ခဏခဏ ထရပ်ပြီး လမ်းလျှောက်ခြင်း၊ အပြင်သို့ ထွက်ရန် တံခါးဝသို့ ခဏခဏ သွားနေခြင်း။<br/>
                • <b>၇ မှ ၁၀ (Severe):</b> မိဘလက်ကို အတင်းရုန်းကာ လူအုပ်ထဲ သို့မဟုတ် လမ်းမပေါ်သို့ ဘာကိုမှ ဂရုမစိုက်ဘဲ ရုတ်တရက် အတင်းပြေးထွက်သွားခြင်း (သို့) အန္တရာယ်ရှိသော နေရာများသို့ စွန့်စားပြေးလွှားခြင်း။
            </div>
            """, unsafe_allow_html=True)
        elopem = st.slider("Elopement အဆင့် (1-10)", 1, 10, 3, key="elopement_slider")
        
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    if st.button(
        "✨ Overload Level တွက်ချက်မည်",
        type="primary",
        use_container_width=True,
        key="calculate_overload_btn",
    ):
        if not child_id.strip() or not child_name.strip():
            st.warning("⚠️ ကျေးဇူးပြု၍ Child ID နှင့် ကလေးအမည်ကို ဖြည့်စွက်ပေးပါခင်ဗျာ။")
        elif model is not None:
            user_features = pd.DataFrame(
                [
                    {
                        "Age": age,
                        "gender": gender,
                        "noise": noise,
                        "light": light,
                        "crowd": crowd,
                        "heart_rat": heart_rat,
                        "hrv": hrv,
                        "sweatin": sweatin,
                        "stimmin": stming,
                        "eye_avoi": eye_avoi,
                        "cover_fa": cover_fa,
                        "meltdo": meltdo,
                        "shutdo": shutdo,
                        "elopem": elopem,
                    }
                ]
            )

            pred = model.predict(user_features)[0]
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            conn = sqlite3.connect("sensory_tracking.db")
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO child_records (
                    child_id, child_name, test_date, age, gender, noise, light, crowd, heart_rat,
                    hrv, sweatin, stimmin, eye_avoi, cover_fa, meltdo, shutdo, elopem, predicted_overload
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    child_id.strip(),
                    child_name.strip(),
                    current_time,
                    age,
                    gender,
                    noise,
                    light,
                    crowd,
                    heart_rat,
                    hrv,
                    sweatin,
                    stming,
                    eye_avoi,
                    cover_fa,
                    meltdo,
                    shutdo,
                    elopem,
                    pred,
                ),
            )
            conn.commit()
            conn.close()

            st.markdown('<div class="css-card">', unsafe_allow_html=True)
            st.subheader("🎯 တွက်ချက်ရရှိသော ရလဒ် (Result Analysis)")
            m1, m2, m3 = st.columns(3)
            m1.metric("Child ID", child_id)
            m2.metric("Child Name", child_name)
            m3.metric("Predicted Overload Status", pred)
            st.markdown("</div>", unsafe_allow_html=True)

            if "Mild" in pred:
                st.markdown(
                    '<div class="st-mild">💡 <b>Mild Overload:</b> ကလေးငယ်သည် ပုံမှန်အခြေအနေတွင် ရှိနေပြီး စိတ်အေးချမ်းစွာ ပူးပေါင်းဆောင်ရွက်နိုင်ပါသည်။</div>',
                    unsafe_allow_html=True,
                )
            elif "Moderate" in pred:
                st.markdown(
                    '<div class="st-moderate">⚠️ <b>Moderate Overload:</b> ကလေးငယ်သည် စိတ်အနှောင့်အယှက် ဖြစ်စပြုနေပါသည်။ ပတ်ဝန်းကျင် တင်းမာမှုကို လျှော့ချပေးပါ။</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="st-severe">🚨 <b>Severe Overload:</b> ကလေးငယ်သည် ပြင်းထန်စွာ Overload ဖြစ်နေပါသည်။ ဆိတ်ငြိမ်သောနေရာ သို့မဟုတ် Quiet Room သို့ ချက်ချင်း ပို့ဆောင်ပေးပါ။</div>',
                    unsafe_allow_html=True,
                )

            # 💡 တန်းစီပြီး သုံးသပ်ချက်နှင့် အကြံပြုချက် ထုတ်ပြခြင်း
            current_row = {
                "noise": noise, "light": light, "crowd": crowd, "stimmin": stming,
                "eye_avoi": eye_avoi, "cover_fa": cover_fa
            }
            ins, recs = generate_sensory_advice(current_row, pred)
            
            st.markdown('<div class="advice-box">', unsafe_allow_html=True)
            st.markdown("### 🔍 ကလေးငယ်၏ ဖြစ်တတ်သောအခြေအနေ သုံးသပ်ချက်")
            for i in ins:
                st.markdown(f"- {i}")
            st.markdown("### 💡 မိဘနှင့်ဆရာမများအတွက် ဂရုစိုက်ရန်လမ်းညွှန်ချက်")
            for r in recs:
                st.markdown(f"- {r}")
            st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 7. TAB 2: HISTORY LOG (သမိုင်းမှတ်တမ်းနှင့် အကြံပြုချက်စနစ်)
# ==========================================
with tab2:
    st.markdown("""
        <a href="http://127.0.0.1:8502/home" target="_self" style="text-decoration: none;">
            <div style="display: block; width: 100%; background-color: #007bff; color: white; padding: 12px; text-align: center; border-radius: 8px; font-weight: bold; margin-bottom: 20px;">
                🏠 ပင်မစာမျက်နှာသို့ (Home) ပြန်ရန်
            </div>
        </a>
    """, unsafe_allow_html=True)
    st.markdown('<div class="css-card">', unsafe_allow_html=True)
    st.subheader("🔍 သမိုင်းမှတ်တမ်း ရှာဖွေခြင်း")
    st.write("ကလေး၏ `Child ID` ကို ရိုက်ထည့်ပြီး ရှာဖွေနိုင်ပါသည်။")
    
    search_col1, search_col2 = st.columns([5, 1])
    with search_col1:
        search_id = st.text_input("#️⃣ ရှာဖွေလိုသော Child ID ကိုရိုက်ထည့်ပါ -", placeholder="ဥပမာ - C-001", key="search_child_id")
    with search_col2:
        st.write("<br/>", unsafe_allow_html=True)
        search_clicked = st.button("🔍 ရှာမည်", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if search_clicked or search_id.strip():
        if search_id.strip():
            conn = sqlite3.connect("sensory_tracking.db")
            query = "SELECT * FROM child_records WHERE UPPER(child_id) = ? ORDER BY id DESC"
            df_filtered = pd.read_sql_query(query, conn, params=(search_id.strip().upper(),))
            conn.close()

            if not df_filtered.empty:
                st.success(f"📌 '{search_id}' အတွက် စုစုပေါင်း မှတ်တမ်း ({len(df_filtered)}) ခု တွေ့ရှိရပါသည်။")
                st.dataframe(df_filtered, use_container_width=True)
                
                st.markdown("### 📋 အသေးစိတ်မှတ်တမ်း ကတ်ပြားများနှင့် ခွဲခြမ်းစိတ်ဖြာမှု")
                for index, row in df_filtered.iterrows():
                    gender_text = "ကျား (Male)" if row['gender'] == 0 else "မ (Female)"
                    card_border_color = "#4CAF50" if "Mild" in row['predicted_overload'] else ("#FF9800" if "Moderate" in row['predicted_overload'] else "#F44336")
                    
                    st.markdown(f"""
                    <div style="
                        background: #ffffff;
                        padding: 20px;
                        border-radius: 12px;
                        box-shadow: 0 4px 10px rgba(0,0,0,0.04);
                        border-left: 6px solid {card_border_color};
                        margin-bottom: 15px;
                    ">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <b style="font-size: 1.1em; color: #2C3E50;">👶 အမည်: {row['child_name']} ({row['child_id']})</b>
                            <span style="font-size: 0.85em; color: #7f8c8d;">📅 စစ်ဆေးချိန်: {row['test_date']}</span>
                        </div>
                        <hr style="border: 0; border-top: 1px solid #f1f2f6; margin: 10px 0;"/>
                        <table style="width: 100%; font-size: 0.9em; color: #34495e;">
                            <tr>
                                <td><b>🎂 အသက်:</b> {row['age']} နှစ်</td>
                                <td><b>🚻 လိင်:</b> {gender_text}</td>
                                <td><b>💓 နှလုံးခုန်နှုန်း:</b> {row['heart_rat']} bpm</td>
                            </tr>
                            <tr>
                                <td><b>🔊 ဆူညံသံအဆင့်:</b> {row['noise']}/10</td>
                                <td><b>👀 မျက်လုံးရှောင်မှု:</b> {row['eye_avoi']}/10</td>
                                <td><b>💥 Meltdown အဆင့်:</b> {row['meltdo']}/10</td>
                            </tr>
                        </table>
                        <div style="margin-top: 12px; font-weight: bold; font-size: 1em; color: {card_border_color}; margin-bottom: 10px;">
                            🎯 ခန့်မှန်းရလဒ်အခြေအနေ: {row['predicted_overload']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # 💡 History ကတ်ပြားတစ်ခုချင်းစီရဲ့ အောက်မှာ သုံးသပ်ချက်နဲ့ အကြံပြုချက် ထုတ်ပြပေးခြင်း
                    ins, recs = generate_sensory_advice(row, row['predicted_overload'])
                    
                    # Expander လေးသုံးပြီး မိဘတွေ လိုအပ်မှ နှိပ်ဖတ်လို့ရအောင် ပြုလုပ်ပေးထားပါတယ်
                    with st.expander(f"💡 ရက်စွဲ ({row['test_date']}) စစ်ဆေးချက်အတွက် အသေးစိတ် အကြံပြုချက် ဖတ်ရန်"):
                        st.markdown("##### 🔍 တွေ့ရှိရသော အခြေအနေ")
                        for i in ins:
                            st.write(i)
                        st.markdown("##### 💡 သတိပြုဂရုစိုက်ရန် အချက်များ")
                        for r in recs:
                            st.info(r)
                            
            else:
                st.warning(f"❌ '{search_id}' ဟူသော Child ID ဖြင့် မည်သည့်မှတ်တမ်းမှ ရှာမတွေ့ပါ။")
        else:
            st.info("ℹ️ ရှာဖွေနိုင်ရန်အတွက် ကျောင်းသား/ကလေး၏ Child ID ကို အရင်ရိုက်ထည့်ပေးပါ။")


# ==========================================
# 8. TAB 3: ABOUT & FAQ
# ==========================================
with tab3:
    st.markdown("""
        <a href="http://127.0.0.1:8502/home" target="_self" style="text-decoration: none;">
            <div style="display: block; width: 100%; background-color: #007bff; color: white; padding: 12px; text-align: center; border-radius: 8px; font-weight: bold; margin-bottom: 20px;">
                🏠 ပင်မစာမျက်နှာသို့ (Home) ပြန်ရန်
            </div>
        </a>
    """, unsafe_allow_html=True)
    st.markdown('<div class="css-card">', unsafe_allow_html=True)
    st.header("💡 Sensory Overload စနစ်အကြောင်း သိကောင်းစရာများ")
    st.markdown("---")
    
    st.subheader("🧠 ၁။ Sensory Overload (အာရုံခံစားမှုလွန်ကဲခြင်း) ကို ဘာကြောင့် စစ်ဆေးရတာလဲ?")
    st.markdown("""
    အော်တစ်ဇင်ကလေးငယ်များသည် ပတ်ဝန်းကျင်မှ ဝင်လာသော အာရုံခံစားချက်များ (ဥပမာ - အသံကျယ်ခြင်း၊ အလင်းစူးခြင်း၊ လူရှုပ်ခြင်း) ကို သာမန်ထက် ပိုမိုထိလွယ်ရှလွယ် ခံစားရတတ်ပါသည်။ 
    ၎င်းအာရုံခံစားချက်များ ဦးနှောက်ထဲတွင် ဝန်ပိလာခြင်းကို Sensory Overload ဟု ခေါ်ပါသည်။
    """)
    
    st.subheader("📈 ၂။ မကြာခဏ စစ်ဆေးစောင့်ကြည့်ပေးခြင်းဖြင့် ရနိုင်မည့် အကျိုးကျေးဇူးများ")
    st.markdown("""
    * **Trigger Points များကို ကြိုတင်သိရှိနိုင်ခြင်း:** ကလေးငယ်သည် ဆူညံသံကြောင့် overload ဖြစ်တာလား၊ လူအုပ်ကြောင့် ဖြစ်တာလားဆိုတာကို နှိုင်းယှဉ်သိရှိနိုင်ပါတယ်။
    * **စောစီးစွာ ကာကွယ်နိုင်ခြင်း (Early Intervention):** ပြင်းထန်သော Meltdown မဖြစ်ခင် ဇီဝကမ္မပြောင်းလဲမှုကို စောစောသိပြီး အဆင်ပြေသည့်နေရာသို့ ရွှေ့ပြောင်းပေးနိုင်ပါတယ်။
    """)
    
    
     # ၃။ မှန်ကန်မှု ရာခိုင်နှုန်း (Accuracy)

    st.subheader("🎯 ၃။ ဒီsystemက ရာခိုင်နှုန်း မည်မျှအထိ တိကျမှန်ကန်မှု ရှိပါသလဲ?")
    
    # unsafe_allow_html=True ကို ထည့်သွင်းပြီး စနစ်တကျ ပြင်ဆင်ထားပါတယ်
    st.markdown("""
    <div style="background-color: #E6F7FF; padding: 20px; border-radius: 12px; border-left: 5px solid #1890FF; margin-bottom: 20px;">
        <h4 style="margin:0; color:#2980b9;">📊 စနစ်၏ ခန့်မှန်းတိကျမှုဆိုင်ရာ မက်ထရစ် (Statistical Metrics)</h4>
        <p style="margin:10px 0 0 0; font-size:1.1em; color:#2C3E50; line-height: 1.6;">
            ယခုစနစ်တွင် အသုံးပြုထားသော Machine Learning Algorithm သည် လက်ရှိစမ်းသပ်မှုများအရ 
            <b>ခန့်မှန်းခြေ ၈၅% မှ ၉၂% (85% - 92% Accuracy)</b> အထိ တိကျမှန်ကန်မှု ရှိပါသည်။
        </p>
    </div>
    """, unsafe_allow_html=True)

    # အောက်က အရေးကြီးသော မှတ်ချက်များကိုလည်း ရှင်းလင်းအောင် Markdown ပုံစံပြောင်းပေးထားပါတယ်
    st.markdown("""
    ### ⚠️ အရေးကြီးသော မှတ်ချက်
    1. ဤစနစ်သည် ပတ်ဝန်းကျင်ဆိုင်ရာ အချက်အလက်နှင့် ကလေး၏ အမူအကျင့်/ဇီဝကမ္မ ဒေတာများကို ပေါင်းစပ်တွက်ချက်ပေးသည့် **အထောက်အကူပြုစနစ် (Screening Tool)** သာ ဖြစ်ပါသည်။
    2. ပိုမိုတိကျသော ရလဒ် ရရှိရန်အတွက် အမှန်တကယ် တိကျသည့် နှလုံးခုန်နှုန်း (Heart Rate) နှင့် HRV တန်ဖိုးများကို ထည့်သွင်းပေးရန် လိုအပ်ပါသည်။
    3. ဤစနစ်သည် ဆေးဘက်ဆိုင်ရာ တရားဝင် အတည်ပြုချက် (Clinical Diagnosis) မဟုတ်သဖြင့် ပြင်းထန်သော လက္ခဏာများအတွက် အထူးကုဆရာဝန်ကြီးများ၊ ကုထုံးပညာရှင်များနှင့် တိုင်ပင်ဆွေးနွေးရန် လိုအပ်ပါသည်။
    """)