import os

import streamlit as st

from groq import Groq

CATEGORIES = [

    “محتوى هابط”,

    “محتوى متطرف أو إرهابي”,

    “تحريض على الكراهية والعنف”,

    “محتوى عنصري أو طائفي”,

    “محتوى احتيالي”,

    “سليم مبدئياً”,

    “يحتاج مراجعة بشرية”

]

def classify_message(message):

    try:

        api_key = os.getenv(“GROQ_API_KEY”)

        if not api_key:

            api_key = st.secrets[“GROQ_API_KEY”]

        client = Groq(api_key=api_key)

        prompt = f”””

أنت نظام ذكي لتحليل وتصنيف الرسائل باللغة العربية

واللهجة العراقية.

حلل معنى الرسالة وسياقها، وليس الكلمات المفردة فقط.

الفئات:

{CATEGORIES}

التعليمات:

- ميّز بين التهديد الحقيقي والمزاح.

- ميّز بين التحريض والنقاش أو نقل الأخبار.

- لا تعتبر الاقتباس أو الإدانة مخالفة بحد ذاته.

- إذا كان السياق غير واضح اختر يحتاج مراجعة بشرية.

- لا تعتبر الرسالة سليمة لمجرد عدم وجود كلمات ممنوعة.

الرسالة:

{message}

أرجع JSON فقط:

{{

“category”: “اسم الفئة”,

“confidence”: 0.0

}}

“””

        response = client.chat.completions.create(

            model=“llama-3.3-70b-versatile”,

            messages=[

                {

                    “role”: “user”,

                    “content”: prompt

                }

            ],

            temperature=0.1,

            response_format={“type”: “json_object”}

        )

        result = response.choices[0].message.content

        import json

        data = json.loads(result)

        category = data.get(

            “category”,

            “يحتاج مراجعة بشرية”

        )

        confidence = float(

            data.get(“confidence”, 0.0)

        )

        if category not in CATEGORIES:

            category = “يحتاج مراجعة بشرية”

        confidence = max(0.0, min(1.0, confidence))

        return category, confidence

    except Exception as e:

        print(“Groq Error:”, repr(e))

        return “يحتاج مراجعة بشرية”, 0.0
