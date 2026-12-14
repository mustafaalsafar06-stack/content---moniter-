import json

import os

import streamlit as st

from google import genai as genai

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

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:

            api_key = st.secrets["GEMINI_API_KEY"]

        client = genai.Client(api_key=api_key)

        prompt = f"""

أنت نظام ذكي لتحليل وتصنيف الرسائل باللغة العربية واللهجات العراقية.

حلل معنى الرسالة وسياقها، وليس الكلمات المفردة فقط.

صنف الرسالة ضمن واحدة من الفئات التالية:

{CATEGORIES}

انتبه إلى:

- التمييز بين التهديد الحقيقي والمزاح.

- التمييز بين التحريض والنقاش أو نقل الأخبار.

- عدم اعتبار الاقتباس أو الإدانة مخالفة بحد ذاته.

- إذا كان السياق غير واضح اختر يحتاج مراجعة بشرية.

- لا تعتبر الرسالة سليمة لمجرد عدم وجود كلمات ممنوعة.

الرسالة:

{message}

أرجع النتيجة بصيغة JSON فقط:

{{

  "category": "اسم الفئة",

  "confidence": 0.0,

  "reason": "سبب مختصر باللغة العربية"

}}

"""

        response = client.models.generate_content(

            model="gemini-2.5-flash",

            contents=prompt

        )

        result = json.loads(response.text)

        category = result.get("category", "يحتاج مراجعة بشرية")

        confidence = float(result.get("confidence", 0.0))

        if category not in CATEGORIES:

            category = "يحتاج مراجعة بشرية"

        confidence = max(0.0, min(1.0, confidence))

        return category, confidence

    except Exception as e:

        print("Gemini Error:", e)

        return "يحتاج مراجعة بشرية", 0.0
