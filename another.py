

student = {
    
    "name": "Meraol",
    "age": 20,
    "major": "Computer Science",
    "CGPA": 3.8

}
print(student["name"])

student["CGPA"] = 2.9
student["city"] = "Ambo"
print(student)

for key in student:
    print(key)

for value in student.values():
    print(value)

 #Exercise 2

words = {
    "python": 3,
    "java": 5,
    "c++": 2
}

words["python"] = 4
words.pop("c++")
for key , value in words.items():
    print (key ,":", value)


#Exercise 3

university = {
    "student1": {
        "name": "Abel",
        "age": 22
    },

    "student2": {
        "name": "Meraol",
        "age": 24
    }
}

print(university["student2"]["name"])
university["student1"]["age"] = 23
university["student1"]["department"] = "CS"
for item, value in university.student1.student2.item():
    print(name)