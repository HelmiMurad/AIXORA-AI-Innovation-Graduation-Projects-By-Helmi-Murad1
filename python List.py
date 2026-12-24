# ==========================================
# LIST - القوائم في Python
# ==========================================

# 1. إنشاء القائمة
numbers = [10, 20, 30, 40, 50]
names = ["Ali", "Sara", "Ahmed"]
mixed = [10, "Python", 3.5, True]
# 2. الوصول إلى العناصر
print(numbers[0])
print(numbers[-1])

# 3. التقطيع Slicing
print(numbers[1:4])
print(numbers[:3])
print(numbers[::-1])

# 4. إضافة العناصر
numbers.append(60)           # إضافة عنصر في النهاية
numbers.insert(1, 15)        # إضافة عنصر بموقع محدد
numbers.extend([70, 80])     # إضافة قائمة أخرى

# 5. تعديل العناصر
numbers[0] = 100

# 6. حذف العناصر
numbers.remove(30)           # حذف بالقيمة
numbers.pop()                # حذف آخر عنصر
numbers.pop(0)               # حذف حسب الفهرس
# del numbers[0]             # حذف باستخدام del
# numbers.clear()            # حذف جميع العناصر

# 7. البحث عن العناصر
print(numbers.index(40))     # موقع العنصر
print(40 in numbers)         # هل العنصر موجود؟
print(numbers.count(40))     # عدد مرات التكرار

# 8. ترتيب العناصر
numbers.sort()               # تصاعدي
numbers.sort(reverse=True)   # تنازلي
numbers.reverse()            # عكس الترتيب

# 9. دوال القوائم العامة
print(len(numbers))          # عدد العناصر
print(max(numbers))          # أكبر قيمة
print(min(numbers))          # أصغر قيمة
print(sum(numbers))          # مجموع القيم
print(sorted(numbers))       # ترتيب دون تغيير الأصل
print(list(range(1, 6)))     # إنشاء قائمة من مدى

# 10. المرور على العناصر
for item in numbers:
    print(item)

# مع الفهرس
for index, value in enumerate(numbers):
    print(index, value)

# 11. List Comprehension
squares = [x ** 2 for x in range(1, 6)]
even = [x for x in range(1, 11) if x % 2 == 0]

print(squares)
print(even)

# 12. نسخ القوائم
copy_list = numbers.copy()

# 13. تطبيق في الذكاء الاصطناعي
# تخزين خصائص مريض (Features)
patient_features = [45, 120, 80, 98.6]

# حساب متوسط الخصائص الرقمية
average = sum(patient_features) / len(patient_features)

# استخراج الخصائص الأكبر من 100
high_features = [x for x in patient_features if x > 100]

print("Features:", patient_features)
print("Average:", average)
print("High Features:", high_features)