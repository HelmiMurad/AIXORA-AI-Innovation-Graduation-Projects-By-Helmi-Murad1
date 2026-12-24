"""
# 1. إنشاء القائمة
numbers = [10, 20, 30, 40, 50]
names = ["Ali", "Sara", "Ahmed"]
mixed = [10, "Python", 3.5, True]

# 2. الوصول إلى العناصر
print(numbers[0:2])
print(numbers[-1])
print(names [0:2])
print(names [0])
print(*mixed [0:2])
print(mixed [0:3])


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
print(students["student2"]["name"])
print(students["student1"]["grade"])
print(students["student2"]["grade"])





#إضافة المعدل وأعلى درجة
from tabulate import tabulate

students = {
    1: {
        "name": "Ali",
        "grade": 90
    },
   2: {
        "name": "Sara",
        "grade": 95
    },
   3: {
        "name": "Ahmed",
        "grade": 85
    },
   4: {
        "name": "Helmi Murad",
        "grade": 98
    }
}

# تجهيز بيانات الجدول
table = []

for student_id, info in students.items():
    table.append([
        student_id,
        info["name"],
        info["grade"]
    ])

# طباعة الجدول
print(tabulate(
    table,
    headers=["Student ID", "Name", "Grade"],
    tablefmt="grid"


))



from tabulate import tabulate

students = [
    [1,"Ali", 90],
    [2,"Sara", 95],
    [3,"Ahmed", 85]
]

print(tabulate(
    students,
    headers=["ID","Name", "Grade"],
    tablefmt="fancy_grid"
))






grades = []

for student in students.values():
    grades.append(student["grade"])

print("Number of Students:", len(students))
print("Total Grades:", sum(grades))
print("Average:", sum(grades) / len(grades))
print("Highest Grade:", max(grades))
print("Lowest Grade:", min(grades))



print(tabulate(
    table,
    headers=["Name", "Grade"],
    tablefmt="{chosen}"
))



"""




X={"Id":1,
   "Name":"Ali",
   "Grade":90,
   "Student ID":2,
   "Student Name":"Sara",
   "Student Grade":95}
Y={"Id":3,
   "Name":"Ahmed",
   "Grade":95,
   "Student ID":4,
   "Student Name":"Helmi Murad",
   "Student Grade":98
}
print(X)
print(Y)
