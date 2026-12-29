
import streamlit as st
import tensorflow as tf
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from PIL import Image
from datetime import datetime

st.set_page_config(
    page_title="Smart Agriculture AI",
    page_icon="🌿",
    layout="wide"
)

# ===================== STYLE =====================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
    direction: rtl;
}

.stApp {
    background:
        radial-gradient(circle at top right, #123d2b 0%, transparent 30%),
        linear-gradient(135deg, #04110c, #081b12, #06130d);
    color: #ecfdf5;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(135deg, #123c29, #07170f);
    border: 1px solid #2d8050;
    border-radius: 30px;
    padding: 35px;
    text-align: center;
    box-shadow: 0 0 35px rgba(34,197,94,.08);
}

.hero h1 {
    font-size: 46px;
    font-weight: 800;
    color: #86efac;
}

.hero p {
    font-size: 18px;
    color: #d1fae5;
}

.section-title {
    color: #86efac;
    font-size: 27px;
    font-weight: 800;
    margin-top: 30px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #102b1e, #07180f);
    border: 1px solid #286342;
    border-radius: 20px;
    padding: 20px;
}

div[data-testid="stMetricLabel"] {
    color: #bbf7d0;
}

div[data-testid="stMetricValue"] {
    color: #86efac;
}

div[data-testid="stFileUploader"] {
    background: #10291e;
    border: 2px dashed #3b8d5b;
    border-radius: 22px;
    padding: 20px;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #15803d, #22c55e);
    color: white;
    border: none;
    border-radius: 16px;
    padding: 15px;
    font-size: 19px;
    font-weight: 800;
    transition: .3s;
}

.stButton > button:hover {
    transform: translateY(-3px);
    background: linear-gradient(90deg, #166534, #16a34a);
}

.panel {
    background: linear-gradient(145deg, #102b1e, #07180f);
    border: 1px solid #286342;
    border-radius: 24px;
    padding: 25px;
    margin: 15px 0;
}

.footer {
    text-align: center;
    color: #6ee7a0;
    padding: 30px;
    margin-top: 40px;
    border-top: 1px solid #245c3e;
}
</style>
""", unsafe_allow_html=True)

# ===================== MODEL =====================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        "models/tomato_mobilenet_model.keras"
    )

model = load_model()

# ترتيب الفئات حسب مجلدات التدريب
class_names = [
    "Early_Blight",
    "Late_Blight",
    "Healthy"
]

arabic_names = {
    "Early_Blight": "اللفحة المبكرة",
    "Late_Blight": "اللفحة المتأخرة",
    "Healthy": "ورقة سليمة"
}

# ===================== HEADER =====================

st.markdown("""
<div class="hero">
    <h1>🌿 Smart Agriculture AI</h1>
    <p>نظام ذكي لتحليل أمراض أوراق الطماطم</p>
    <p>Artificial Intelligence • Deep Learning • Smart Farming</p>
</div>
""", unsafe_allow_html=True)

st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("🧠 تقنية النظام", "MobileNetV2")

with c2:
    st.metric("🍅 النبات المستهدف", "Tomato")

with c3:
    st.metric("🔬 الفئات", "3 حالات")

# ===================== UPLOAD =====================

st.markdown(
    '<div class="section-title">📷 مركز التحليل الذكي</div>',
    unsafe_allow_html=True
)

st.write("ارفع صورة ورقة طماطم واضحة لبدء التحليل.")

uploaded_file = st.file_uploader(
    "اختر صورة النبات",
    type=["jpg", "jpeg", "png"]
)

# ===================== PREDICTION =====================

if uploaded_file:

    image = Image.open(uploaded_file).convert("RGB")

    left, right = st.columns([1.15, 1])

    with left:
        st.image(
            image,
            caption="الصورة المدخلة",
            use_container_width=True
        )

    with right:
        st.markdown("""
        <div class="panel">
            <h2 style="color:#86efac;text-align:center">
                🍃 الصورة جاهزة
            </h2>
            <p style="text-align:center;color:#d1fae5">
                تم استقبال الصورة بنجاح.
                <br>
                اضغط على الزر لبدء التحليل.
            </p>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🚀 بدء التحليل الذكي"):

        with st.spinner("🧠 جاري تحليل الصورة..."):

            resized = image.resize((224, 224))
            arr = np.array(resized)
            arr = np.expand_dims(arr, axis=0)

            predictions = model.predict(
                arr,
                verbose=0
            )[0]

            idx = int(np.argmax(predictions))
            predicted_class = class_names[idx]
            confidence = float(predictions[idx] * 100)

        st.markdown("---")

        st.markdown(
            '<div class="section-title">📊 تقرير التحليل</div>',
            unsafe_allow_html=True
        )

        if predicted_class == "Healthy":
            title = "🍃 الورقة تبدو سليمة"
            recommendation = (
                "استمر في مراقبة النبات والاهتمام بالري "
                "والظروف الزراعية المناسبة."
            )

        elif predicted_class == "Early_Blight":
            title = "🍂 اللفحة المبكرة"
            recommendation = (
                "راقب الأوراق المصابة، واحرص على التهوية الجيدة "
                "وتجنب بلل الأوراق لفترات طويلة."
            )

        else:
            title = "🍂 اللفحة المتأخرة"
            recommendation = (
                "افحص النبات بعناية واستشر مختصًا زراعيًا "
                "لتأكيد الحالة."
            )

        st.markdown(f"""
        <div class="panel" style="text-align:center">
            <h1 style="color:#86efac">{title}</h1>
            <p style="color:#d1fae5;font-size:19px">
                الفئة المتوقعة: {arabic_names[predicted_class]}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # ===================== CONFIDENCE GAUGE =====================

        gauge_col, metrics_col = st.columns([1, 1])

        with gauge_col:

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=confidence,
                    number={
                        "suffix": "%",
                        "font": {"size": 38, "color": "#86efac"}
                    },
                    title={
                        "text": "نسبة ثقة النموذج",
                        "font": {"size": 20, "color": "#d1fae5"}
                    },
                    gauge={
                        "axis": {
                            "range": [0, 100],
                            "tickcolor": "#d1fae5"
                        },
                        "bar": {"color": "#22c55e"},
                        "bgcolor": "#0b1e15",
                        "bordercolor": "#286342",
                        "steps": [
                            {"range": [0, 50], "color": "#17291e"},
                            {"range": [50, 80], "color": "#163b25"},
                            {"range": [80, 100], "color": "#14532d"}
                        ]
                    }
                )
            )

            gauge.update_layout(
                paper_bgcolor="#0b1e15",
                font={"family": "Cairo"},
                height=330,
                margin=dict(l=20, r=20, t=60, b=20)
            )

            st.plotly_chart(
                gauge,
                use_container_width=True
            )

        with metrics_col:

            st.metric(
                "🔎 التصنيف",
                arabic_names[predicted_class]
            )

            st.metric(
                "🎯 Confidence",
                f"{confidence:.2f}%"
            )

            st.markdown(
                '<div class="panel"><h3 style="color:#86efac">'
                '💡 توصية أولية</h3></div>',
                unsafe_allow_html=True
            )

            st.info(recommendation)

        # ===================== CLASS CHART =====================

        st.markdown(
            '<div class="section-title">📈 تحليل احتمالات الفئات</div>',
            unsafe_allow_html=True
        )

        # ===================== PREMIUM CLASS PROBABILITY ANALYSIS =====================

        st.markdown("""
        <div style="
            margin: 25px 0 18px 0;
            padding: 18px 22px;
            background: linear-gradient(135deg, #0b1e15, #102d20);
            border: 1px solid rgba(34,197,94,0.25);
            border-radius: 18px;
            box-shadow: 0 0 25px rgba(22,163,74,0.08);
        ">
            <div style="display:flex; align-items:center; gap:12px;">
                <div style="
                    font-size:28px;
                    background:rgba(34,197,94,0.12);
                    padding:10px;
                    border-radius:12px;
                ">📊</div>
                <div>
                    <div style="
                        color:#ecfdf5;
                        font-size:21px;
                        font-weight:800;
                    ">تحليل احتمالات الفئات</div>
                    <div style="
                        color:#86efac;
                        font-size:12px;
                        margin-top:4px;
                    ">AI CLASS PROBABILITY ANALYTICS</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        chart_df = pd.DataFrame({
            "الفئة": [arabic_names[n] for n in class_names],
            "الاحتمال": predictions.flatten() * 100
        })

        chart_df = chart_df.drop_duplicates(subset=["الفئة"])

        # ترتيب الفئات من الأعلى إلى الأقل
        chart_df = chart_df.sort_values(
            by="الاحتمال",
            ascending=True
        )
        highest_probability = chart_df["الاحتمال"].max()

        fig = go.Figure()

        for _, row in chart_df.iterrows():

            probability = row["الاحتمال"]

            if probability == highest_probability:
                bar_color = "#22c55e"
            elif probability >= 50:
                bar_color = "#16a34a"
            else:
                bar_color = "#365b46"

            fig.add_trace(
                go.Bar(
                    x=[probability],
                    y=[row["الفئة"]],
                    orientation="h",
                    text=[f"{probability:.2f}%"],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(
                        family="Cairo",
                        size=16,
                        color="#ffffff"
                    ),
                    marker=dict(
                        color=bar_color,
                        line=dict(
                            color="#86efac",
                            width=0.7
                        ),
                        cornerradius=8
                    ),
                    hovertemplate=
                    "<b>%{y}</b><br>" +
                    "الاحتمال: %{x:.2f}%" +
                    "<extra></extra>",
                    showlegend=False
                )
            )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(11,30,21,0.35)",
            font=dict(
                family="Cairo",
                color="#ecfdf5"
            ),
            xaxis=dict(
                range=[0, 100],
                title=dict(
                    text="نسبة الاحتمال (%)",
                    font=dict(color="#86efac", size=13)
                ),
                ticksuffix="%",
                gridcolor="rgba(134,239,172,0.08)",
                zeroline=False,
                tickfont=dict(color="#a7f3d0")
            ),
            yaxis=dict(
                title="",
                tickfont=dict(
                    family="Cairo",
                    size=15,
                    color="#d1fae5"
                ),
                gridcolor="rgba(0,0,0,0)"
            ),
            height=380,
            bargap=0.48,
            margin=dict(
                l=20,
                r=45,
                t=30,
                b=45
            ),
            showlegend=False
        )

        st.markdown("""
        <div style="
            background:linear-gradient(135deg,rgba(16,45,32,0.65),rgba(11,30,21,0.9));
            border:1px solid rgba(134,239,172,0.12);
            border-radius:18px;
            padding:10px 8px 2px 8px;
        ">
        """, unsafe_allow_html=True)

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": False,
                "responsive": True
            }
        )

        st.markdown("</div>", unsafe_allow_html=True)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ===================== HISTORY =====================

        if "history" not in st.session_state:
            st.session_state.history = []

        st.session_state.history.append({
            "الوقت": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "اسم الصورة": uploaded_file.name,
            "التصنيف": arabic_names[predicted_class],
            "الثقة": f"{confidence:.2f}%"
        })

        st.markdown(
            '<div class="section-title">📜 سجل التحليلات</div>',
            unsafe_allow_html=True
        )

        st.dataframe(
            pd.DataFrame(st.session_state.history),
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            "هذا نموذج تعليمي تجريبي. نسبة الثقة لا تعني بالضرورة "
            "صحة التشخيص، ولا يغني عن مراجعة مختص زراعي."
        )

# ===================== FOOTER =====================

st.markdown("""
<div class="footer">
    🌱 Smart Agriculture AI
    <br>
    Powered by Artificial Intelligence & Deep Learning
    <br>
    نظام تجريبي لدعم التحليل الزراعي
</div>
""", unsafe_allow_html=True)
