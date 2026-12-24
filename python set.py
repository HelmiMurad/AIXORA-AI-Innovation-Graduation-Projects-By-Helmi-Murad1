# ==========================================
# SET - المجموعات في Python
# ==========================================

# 1. إنشاء Set
numbers = {10, 20, 30, 40, 50}
names = {"Ali", "Sara", "Ahmed"}

# إزالة التكرار تلقائياً
values = {1, 2, 2, 3, 3, 4}
print(values)

# إنشاء Set فارغة
empty_set = set()

# 2. إضافة العناصر
numbers.add(60)
numbers.update([70, 80, 90])

# 3. حذف العناصر
numbers.remove(20)           # يحذف ويرفع خطأ إذا لم يوجد
numbers.discard(100)         # يحذف دون خطأ إذا لم يوجد
numbers.pop()                # حذف عنصر عشوائي
# numbers.clear()            # حذف الجميع

# 4. البحث عن العناصر
print(30 in numbers)
print(100 not in numbers)

# 5. عدد العناصر
print(len(numbers))

# 6. الدوال العامة
print(max(numbers))
print(min(numbers))
print(sum(numbers))

# 7. الاتحاد Union
set1 = {1, 2, 3, 4}
set2 = {3, 4, 5, 6}

print(set1.union(set2))
print(set1 | set2)

# 8. التقاطع Intersection
print(set1.intersection(set2))
print(set1 & set2)

# 9. الفرق Difference
print(set1.difference(set2))
print(set1 - set2)

# 10. الفرق المتماثل Symmetric Difference
print(set1.symmetric_difference(set2))
print(set1 ^ set2)

# 11. مقارنة المجموعات
print(set1.issubset(set2))
print(set1.issuperset(set2))
print(set1.isdisjoint(set2))

# 12. تحديث المجموعات
set1.update(set2)
print(set1)

# 13. المرور على العناصر
for item in numbers:
    print(item)

# 14. نسخ المجموعة
copy_set = numbers.copy()

# 15. تحويل القائمة إلى Set لإزالة التكرار
data = [10, 20, 20, 30, 30, 40]
unique_data = set(data)

print(unique_data)

# 16. تطبيق في الذكاء الاصطناعي
# تحديد الكلمات الفريدة في النصوص
text = "AI Machine Learning AI Deep Learning"

words = text.split()

unique_words = set(words)

print("All Words:", words)
print("Unique Words:", unique_words)

# تحديد العناصر المشتركة بين مجموعتي بيانات
training_classes = {"Pneumonia", "Normal", "COVID"}
testing_classes = {"Normal", "COVID", "Asthma"}

common_classes = training_classes.intersection(testing_classes)

print("Common Classes:", common_classes)