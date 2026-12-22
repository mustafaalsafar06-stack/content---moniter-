import streamlit as st

import ai

from database import connect, create_tables

st.set_page_config(

    page_title="نظام الرصد الذكي",

    page_icon="🛡",

    layout="wide"

)

create_tables()

# تنسيق الواجهة

st.markdown("""

<style>

.stApp {

    background-color: #081321;

    color: #e5edf7;

}

[data-testid="stSidebar"] {

    background-color: #101f32;

}

h1, h2, h3, p, label {

    color: #e5edf7 !important;

}

.metric-card {

    background: #12243a;

    border: 1px solid #1e4565;

    border-radius: 14px;

    padding: 20px;

    text-align: center;

}

.metric-number {

    color: #35c8f4;

    font-size: 30px;

    font-weight: bold;

}

.metric-label {

    color: #b5c7da;

    font-size: 15px;

}

.stButton button {

    background: #087eae;

    color: white;

    border-radius: 9px;

    width: 100%;

}

</style>

""", unsafe_allow_html=True)

# دالة قراءة البيانات

def read_data(sql):

    conn = connect()

    cursor = conn.cursor()

    cursor.execute(sql)

    result = cursor.fetchall()

    conn.close()

    return result

# القائمة الجانبية

st.sidebar.title("🛡 نظام الرصد الذكي")

st.sidebar.caption("SMART CONTENT MONITORING")

page = st.sidebar.radio(

    "القائمة الرئيسية",

    [

        "لوحة التحكم",

        "فحص الرسائل",

        "سجل الرسائل",

        "المخالفات والمراجعة",

        "عن النظام"

    ]

)

# الإحصائيات

total = read_data(

    "SELECT COUNT(*) FROM messages"

)[0][0]

violations = read_data(

    "SELECT COUNT(*) FROM messages WHERE category NOT LIKE 'سليم%'"

    " AND category != 'يحتاج مراجعة بشرية'"

)[0][0]

needs_review = read_data(

    "SELECT COUNT(*) FROM messages WHERE category = 'يحتاج مراجعة بشرية'"

)[0][0]

safe = total - violations - needs_review

categories_count = len(getattr(ai, "CATEGORIES", {}))

# العنوان

st.title("🛡 نظام رصد المحتوى المحظور قانونياً عبر الشبكات")

st.caption("مركز مراقبة وتحليل الرسائل الرقمية")

# لوحة التحكم

if page == "لوحة التحكم":

    st.subheader("نظرة عامة على النظام")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:

        st.metric("الرسائل المفحوصة", total)

    with col2:

        st.metric("المخالفات المكتشفة", violations)

    with col3:

        st.metric("الرسائل السليمة", safe)

    with col4:

        st.metric("تحتاج مراجعة", needs_review)

    with col5:

        st.metric("تصنيفات المحتوى", categories_count)

    st.divider()

    st.subheader("📊 آخر الرسائل")

    recent = read_data("""

        SELECT message_text, category, created_at

        FROM messages

        ORDER BY id DESC

        LIMIT 5

    """)

    if recent:

        for message, category, date in recent:

            st.write("التصنيف:", category)

            st.write("الرسالة:", message)

            st.caption(date)

            st.divider()

    else:

        st.info("لا توجد رسائل محفوظة حالياً.")

# فحص الرسائل

elif page == "فحص الرسائل":

    st.subheader("🔍 تحليل رسالة")

    message = st.text_area(

        "اكتب الرسالة المراد فحصها",

        height=150,

        placeholder="اكتب الرسالة هنا..."

    )

    if st.button("فحص وحفظ الرسالة"):

        if message.strip():

            try:

                category, confidence = ai.classify_message(message)

            except ai.ClassificationError as e:

                st.error(f"لم تُفحص الرسالة ولم تُحفظ. {e}")

                st.stop()

            if isinstance(category, list):

                category = "، ".join(category)

            conn = connect()

            cursor = conn.cursor()

            cursor.execute("""

                INSERT INTO messages

                (message_text, category, confidence)

                VALUES (?, ?, ?)

            """, (message, category, confidence))

            conn.commit()

            conn.close()

            st.success("تم فحص الرسالة وحفظها بنجاح")

            st.write("التصنيف:", category)

            st.write("نسبة الثقة:", confidence)

        else:

            st.warning("يرجى كتابة رسالة أولاً.")

# سجل الرسائل

elif page == "سجل الرسائل":

    st.subheader("📩 جميع الرسائل")
    rows = read_data("""

        SELECT message_text, category, confidence, created_at

        FROM messages

        ORDER BY id DESC

    """)

    if rows:

        for message, category, confidence, date in rows:

            with st.expander(f"{category} | {date}"):

                st.write("نص الرسالة:", message)

                st.write("نسبة الثقة:", confidence)

    else:
        st.info("لا توجد رسائل محفوظة.")

# المخالفات

elif page == "المخالفات والمراجعة":

    st.subheader("🚫 الرسائل التي تحتاج مراجعة")

    rows = read_data("""

        SELECT message_text, category, confidence, created_at

        FROM messages

        WHERE category NOT LIKE 'سليم%'

        ORDER BY id DESC

    """)

    if rows:

        for message, category, confidence, date in rows:

            with st.expander(f"⚠️ {category}"):

                st.write("الرسالة:", message)

                st.write("نسبة الثقة:", confidence)

                st.caption(date)

    else:

        st.success("لا توجد رسائل تحتاج مراجعة حالياً.")

# عن النظام

elif page == "عن النظام":

    st.subheader("🤖 معلومات النظام")

    st.write("""

    نظام رصد المحتوى المحظور قانونياً عبر الشبكات.

    أهداف النظام:

    - تحليل الرسائل النصية.

    - تصنيف المحتوى حسب نوع المخالفة المحتملة.

    - تخزين الرسائل في قاعدة البيانات.

    - عرض الإحصائيات والتقارير.

    - مساعدة المشرف على مراجعة المحتوى.

    ملاحظة: التصنيف الحالي يعتمد على مطابقة الكلمات والعبارات،

    ويحتاج إلى مراجعة بشرية قبل اعتبار الرسالة مخالفة قانونياً.

    """)

st.divider()

st.caption("SMART CONTENT MONITORING SYSTEM")
