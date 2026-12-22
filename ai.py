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

    try:

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:

            api_key = st.secrets.get("GROQ_API_KEY")

        if not api_key:

            return "يحتاج مراجعة بشرية", 0.0

        client = Groq(api_key=api_key)

        prompt = f"""

أنت نظام متخصص بتحليل المحتوى العربي والعراقي.

حلل معنى الرسالة وسياقها، وليس الكلمات وحدها.

الفئات:

{CATEGORIES}

قواعد التصنيف:

- ميّز التهديد الحقيقي عن المزاح.

- ميّز التحريض عن نقل الأخبار أو رفض العنف.

- ميّز الاحتيال والابتزاز عن التحذير منهما.

- إذا كان المعنى غير واضح اختر يحتاج مراجعة بشرية.

- لا تصنف الرسالة مخالفة لمجرد احتوائها على كلمة مسيئة ضمن اقتباس أو إدانة.

الرسالة:

{message}

أرجع JSON فقط بهذا الشكل:

{{

 "category": "اسم الفئة",

 "confidence": 0.90

}}

"""

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[

                {

                    "role": "system",

                    "content": "أنت محلل محتوى دقيق. أرجع JSON صالحاً فقط."

                },

                {

                    "role": "user",

                    "content": prompt

                }

            ],

            temperature=0.1,

            response_format={"type": "json_object"}

        )

        result = json.loads(response.choices[0].message.content)

        category = result.get("category", "يحتاج مراجعة بشرية")

        confidence = float(result.get("confidence", 0.0))

        if category not in CATEGORIES:

            category = "يحتاج مراجعة بشرية"

        confidence = max(0.0, min(1.0, confidence))

        return category, confidence

    except Exception as e:

        print("Groq Error:", repr(e))

        return "يحتاج مراجعة بشرية", 0.0
