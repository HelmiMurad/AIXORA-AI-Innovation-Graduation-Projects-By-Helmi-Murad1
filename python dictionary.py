# ==========================================
# DICTIONARY - القواميس في Python
# ==========================================

# 1. إنشاء Dictionary
student = {
    "name": "Helmi",
    "age": 25,
    "major": "AI",
    "grade": 95
}

# 2. الوصول إلى القيم
print(student["name"])
print(student["age"])

# استخدام get لتجنب KeyError
print(student.get("grade"))
print(student.get("phone", "Not Found"))

# 3. إضافة عنصر جديد
student["country"] = "Yemen"

# 4. تعديل قيمة
student["age"] = 26

# 5. إضافة وتحديث عدة عناصر
student.update({
    "grade": 98,
    "level": 4
})

# 6. حذف العناصر
student.pop("level")
student.popitem()            # حذف آخر زوج
# del student["age"]         # حذف مفتاح محدد
# student.clear()            # حذف الجميع

# 7. عرض المفاتيح
print(student.keys())

# 8. عرض القيم
print(student.values())

# 9. عرض المفاتيح والقيم
print(student.items())

# 10. البحث عن مفتاح
print("name" in student)
print("phone" not in student)

# 11. عدد العناصر
print(len(student))

# 12. نسخ القاموس
copy_student = student.copy()

# 13. إنشاء قاموس باستخدام fromkeys
keys = ["name", "age", "grade"]
new_student = dict.fromkeys(keys, 0)

print(new_student)

# 14. المرور على المفاتيح
for key in student:
    print(key)

# 15. المرور على القيم
for value in student.values():
    print(value)

# 16. المرور على المفتاح والقيمة
for key, value in student.items():
    print(key, ":", value)

# 17. Dictionary Comprehension
squares = {x: x**2 for x in range(1, 6)}

print(squares)

# 18. قاموس متداخل Nested Dictionary
students = {
    "student1": {
        "name": "Ali",
        "grade": 90
    },
    "student2": {
        "name": "Sara",
        "grade": 95
    }
}

print(students["student1"]["name"])

# 19. تطبيق في الذكاء الاصطناعي
# تخزين نتائج نموذج التشخيص الطبي
prediction = {
    "patient_id": 101,
    "prediction": "Pneumonia",
    "confidence": 0.96,
    "status": "Positive"
}

print("Patient:", prediction["patient_id"])
print("Disease:", prediction["prediction"])
print("Confidence:", prediction["confidence"])
print("Status:", prediction["status"])

# تحديث نتيجة التنبؤ
prediction["confidence"] = 0.98

# استخراج البيانات
for key, value in prediction.items():
    print(key, ":", value)

# 20. حساب تكرار الكلمات
words = ["AI", "Python", "AI", "ML", "Python", "AI"]

frequency = {}

for word in words:
    frequency[word] = frequency.get(word, 0) + 1

print("Word Frequency:", frequency)