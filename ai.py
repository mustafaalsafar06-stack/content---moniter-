import os

import json

import streamlit as st

from groq import Groq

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

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:

        try:

            api_key = st.secrets["GROQ_API_KEY"]

        except Exception:

            return "يحتاج مراجعة بشرية", 0.0

    if not api_key:

        return "يحتاج مراجعة بشرية", 0.0

    try:

        client = Groq(api_key=api_key)

        prompt = f"""

أنت نظام ذكي لتصنيف المحتوى العربي والعراقي.

حلل معنى الرسالة وسياقها وليس الكلمات وحدها.

الفئات:

{CATEGORIES}

التعليمات:

1. ميّز بين التهديد الحقيقي والمزاح.

2. ميّز بين التحريض والنقاش ونقل الأخبار.

3. لا تعتبر الاقتباس أو الإدانة مخالفة.

4. إذا كان المعنى غير واضح اختر يحتاج مراجعة بشرية.

5. اختر فئة واحدة فقط.

الرسالة:

{message}

أعد JSON فقط:

{{

    "category": "اسم الفئة",

    "confidence": 0.0

}}

"""

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[

                {"role": "user", "content": prompt}

            ],

            temperature=0.1,

            response_format={"type": "json_object"}

        )

        result = json.loads(

            response.choices[0].message.content

        )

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

    except Exception as error:

        print("Groq Error:", repr(error))

        return "يحتاج مراجعة بشرية", 0.0
