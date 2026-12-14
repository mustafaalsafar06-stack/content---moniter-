import json
import os
import streamlit as st
from google import genai
from google.genai import types
CATEGORIES = [
"محتوى هابط",
"محتوى متطرف أو إرهابي",
"تحريض على الكراهية والعنف",
"محتوى عنصري أو طائفي",
"محتوى احتيالي",
"سليم مبدئياً",
"يحتاج مراجعة بشرية"
]
def classify_message(message):
try:
# قراءة مفتاح Gemini
api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        api_key = st.secrets["GEMINI_API_KEY"]

    # الاتصال بـ Gemini
    client = genai.Client(api_key=api_key)

    # تعليمات التصنيف
    prompt = f"""
أنت نظام ذكي لتحليل وتصنيف الرسائل باللغة العربية
واللهجات العراقية.
حلل معنى الرسالة وسياقها، وليس الكلمات المفردة فقط.
الفئات المسموحة:
{json.dumps(CATEGORIES, ensure_ascii=False)}
قواعد التصنيف:
ميّز بين التهديد الحقيقي والمزاح.
ميّز بين التحريض والنقاش أو نقل الأخبار.
لا تعتبر الاقتباس أو الإدانة مخالفة بحد ذاته.
إذا كان السياق غير واضح اختر يحتاج مراجعة بشرية.
لا تعتبر الرسالة سليمة لمجرد عدم وجود كلمات ممنوعة.
لا تخترع معلومات غير موجودة في الرسالة.
الرسالة:
{message}
أرجع JSON فقط بهذا الشكل:
{{
"category": "اسم الفئة",
"confidence": 0.0,
"reason": "سبب مختصر باللغة العربية"
}}
"""
    # إرسال الرسالة إلى Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    # قراءة النتيجة
    result = json.loads(response.text)

    category = result.get(
        "category",
        "يحتاج مراجعة بشرية"
    )

    confidence = float(
        result.get("confidence", 0.0)
    )

    # التحقق من الفئة
    if category not in CATEGORIES:
        category = "يحتاج مراجعة بشرية"

    # ضبط نسبة الثقة
    confidence = max(
        0.0,
        min(1.0, confidence)
    )

    return category, confidence

except Exception as e:
    print("Gemini Error:", repr(e))

    try:
        st.error(f"حدث خطأ أثناء تحليل الرسالة: {str(e)[:200]}")
    except Exception:
        pass

    return "يحتاج مراجعة بشرية", 0.0
