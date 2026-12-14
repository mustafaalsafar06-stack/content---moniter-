import json

import streamlit as st

from google import genai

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

        api_key = st.secrets["GEMINI_API_KEY"]

        client = genai.Client(api_key=api_key)

        prompt = f"""

أنت نظام ذكي لتحليل الرسائل العربية واللهجة العراقية.

حلل معنى الرسالة وسياقها، وليس الكلمات المفردة فقط.

الفئات المتاحة:

{CATEGORIES}

التعليمات:

- ميّز بين التهديد الحقيقي والمزاح.

- ميّز بين التحريض والنقاش ونقل الأخبار.

- لا تعتبر الاقتباس أو الإدانة مخالفة.

- إذا كان السياق غير واضح اختر يحتاج مراجعة بشرية.

- لا تعتبر الرسالة سليمة لمجرد عدم وجود كلمات ممنوعة.

الرسالة:

{message}

أرجع JSON فقط بهذا الشكل:

{{

    "category": "اسم الفئة",

    "confidence": 0.85

}}

"""

        response = client.models.generate_content(

            model="gemini-2.5-flash",

            contents=prompt

        )

        result_text = response.text.strip()

        result_text = result_text.replace("```json", "")

        result_text = result_text.replace("```", "")

        result = json.loads(result_text)

        category = result.get(

            "category",

            "يحتاج مراجعة بشرية"

        )

        confidence = float(

            result.get("confidence", 0.0)

        )

        if category not in CATEGORIES:

            category = "يحتاج مراجعة بشرية"

        confidence = max(0.0, min(1.0, confidence))

        return category, confidence

    except Exception as e:

        print("Gemini Error:", repr(e))

        return "يحتاج مراجعة بشرية", 0.0
