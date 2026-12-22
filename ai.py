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
    
    "محتوى ابتزاز",

    "يحتاج مراجعة بشرية"

]

# يمكن تغيير النموذج دون تعديل الكود عبر متغير البيئة GROQ_MODEL

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

class ClassificationError(Exception):

    """فشل التحليل: الرسالة لم تُفحص ويجب عدم حفظها كنتيجة."""

def get_api_key():

    api_key = os.getenv("GROQ_API_KEY")

    if api_key:

        return api_key

    try:

        return st.secrets.get("GROQ_API_KEY")

    except FileNotFoundError:  # لا يوجد ملف secrets.toml

        return None

def classify_message(message):

    api_key = get_api_key()

    if not api_key:

        raise ClassificationError("مفتاح GROQ_API_KEY غير مضبوط.")

    try:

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

            model=MODEL,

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

        raise ClassificationError("تعذر الاتصال بخدمة التحليل أو قراءة ردها.") from e
        
