# ==========================================
# TUPLE - الصفوف في Python
# ==========================================

# 1. إنشاء Tuple
numbers = (30, 20, 100, 40, 50)


# 2. إنشاء Tuple من قائمة
data = tuple([1, 2, 3, 4])

# 3. الوصول إلى العناصر
print(numbers[0])
print(numbers[-1])

# 4. التقطيع Slicing
print(numbers[1:4])
print(numbers[:3])
print(numbers[::-1])

# 5. البحث عن العناصر
print(20 in numbers)
print(numbers.index(30))
print(numbers.count(10))

# 6. الدوال العامة
print(len(numbers))
print(max(numbers))
print(min(numbers))
print(sum(numbers))
print(sorted(numbers))

# 7. دمج Tuple
tuple1 = (1, 2, 3)
tuple2 = (4, 5, 6)

combined = tuple1 + tuple2
print(combined)

# 8. تكرار العناصر
repeated = tuple1 * 3
print(repeated)

# 9. المرور على العناصر
for item in numbers:
    print(item)

for index, value in enumerate(numbers):
    print(index, value)

# 10. Unpacking - فك العناصر
student = ("Helmi", 25, "AI")

name, age, major = student

print(name)
print(age)
print(major)

# 11. تحويل Tuple إلى List والعكس
my_list = list(numbers)
my_list.append(60)

new_tuple = tuple(my_list)
print(new_tuple)

# 12. تطبيق في الذكاء الاصطناعي
# حفظ إحداثيات موقع ثابت
coordinates = (15.3694, 44.1910)

# حفظ أبعاد صورة
image_shape = (224, 224, 3)

height, width, channels = image_shape

print("Coordinates:", coordinates)
print("Image Height:", height)
print("Image Width:", width)
print("Channels:", channels)

# حفظ حدود ثابتة للبيانات
normal_range = (90, 120)

print("Minimum:", normal_range[0])
print("Maximum:", normal_range[1])