import re

CATEGORIES = {

    "محتوى هابط": [

        "محتوى جنسي صريح",

        "نشر صور جنسية",

        "تحرش جنسي",

        "ألفاظ نابية",

        "سب",

        "قذف",

        "إهانة"

    ],

    "محتوى متطرف أو إرهابي": [

        "تمجيد الإرهاب",

        "الترويج للإرهاب",

        "الانضمام لتنظيم إرهابي",

        "تجنيد إرهابي",

        "أفكار إرهابية",

        "الترويج للعنف"

    ],

    "تحريض على الكراهية والعنف": [

        "تحريض على العنف",

        "قتلهم",

        "هاجمهم",

        "إثارة الفتنة",

        "خطاب الكراهية"

    ],

    "محتوى عنصري أو طائفي": [

        "كراهية طائفية",

        "تحريض طائفي",

        "تمييز عنصري",

        "إساءة طائفية",

        "إساءة عنصرية"

    ],

    "محتوى احتيالي": [

        "احتيال",

        "نصب",

        "ابتزاز",

        "سرقة الحساب",

        "سرقة كلمة المرور",

        "راح أنشر صورك"

    ]

}

def normalize(text):

    text = text.lower()

    text = re.sub(r"[إأآا]", "ا", text)

    text = re.sub(r"ى", "ي", text)

    text = re.sub(r"[ًٌٍَُِّْـ]", "", text)

    return text

def classify_message(message):

    message = normalize(message)

    results = []

    for category, keywords in CATEGORIES.items():

        for word in keywords:

            if normalize(word) in message:

                results.append(category)

                break

    if results:

        return "، ".join(results), 0.85

    return "سليم مبدئياً", 0.95
