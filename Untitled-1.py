# print("welcome")
# age=int(input("enter age: "))
# print(age + 10)
# print(float(age + 10))

# Asignment Operator
# a=10
# b=3

# Arithmatic Operator
# print(a+b)
# print(a-b)
# print(a*b)
# print(a/b)
# print(a//b)
# print(a%b)
# print(a**b)

# # Comparision Operator
# print(a==b)
# print(a!=b)
# print(a>b)
# print(a<b)
# print(a>=b)
# print(a<=b)

# name="khushi"
# print(name[0])
# print(name[1])
# # print(name[2])
# # print(name[3])
# # print(name[4])
# # print(name[5])

# # poem='''Twinkle Twinkle little star
# #          How are wonder
# #          What are you'''
# # print(poem[0])

# name="khushi "
# print(name)
# print(len(name))
# print(name.lower())
# print(name.upper())
# print(name.strip())
# print(len(name.strip()))
# print(name.replace("khushi","Ayushi"))

# name="khushi"
# print(name[0:3])
# print(name[1:4])
# print(name[1:-1])
# print(name[0:6])

# name=input("enter your name: ")
# work=input("enter your work: ")
# city=input("enter the city: ")
# print(f" My name is {name} and I worked in {work} company, I am living in {city}")

# numbers=(1,4,6)
# print(numbers[0])
# print(numbers[1])
# print(numbers[2])

# single=(1,)

# items=("apple","orange","banana")
# print(items[-1])
# print(len(items))
# print(items.count("apple"))

# print(items.index("banana"))
# list_1=list(items)
# print(list_1)

# set
# items={"apple","banana","orange"}
# print(items)
# items.add("apple")
# print(items)
# items.update(["mango","peach"])
# print(items)
# # items.remove("bananae")
# items.discard("bananae")
# print(items)

# a={1,2,4}
# b={3,4,5}
# result=a.union(b)
# print(result)
# result=a.intersection(b)
# print(result)

# Dictionary
# student={
#     "name":"Khushi",
#     "city":"Pune",
#     "Company":"Meta"    
# }
# print(student)

# print(student["Company"])
# print(student["city"])
# print(student["name"])
# # print(student["namee"]) # Errrr
# print(student.get("nameee"))
# print(student.get("name"))

# Conditional
# a=int(input("enter a number: "))
# if(a>40):
#     print("a is greater than 40")
# else:
#     print("a is not greater than 40")

# age=16

# if age>=18:
#     print("you can drive!")
# else:
#     print("you can not drive")

# marks=70
# if marks>=80:
#     print("A grade")
# elif marks>=65:
#     print("B grade")
# else:
#     print("C grade")

# Loops

# items=["apple",34,"bananas","oranges"]

# for item in items:
#     print(item)

# for i in range(0,11,2):
#     print(i)

# for char in "khushi":
#     print(char)

# count=1
# while count <=5:
#     print(count)
#     count+=1
# print("end of programs")

# for i in range(10):
#     if(i==5):
#         break
#     print(i)
#     print("end of loop")

# for i in range(10):
#     if(i==5):
#         continue
#     print(i)

# print("end of program")

# FUNCTIONS
# def greet(name):
#     print("Good Morming!",name)
#     print("How are you!")
#     print("Thank you!")

# greet("khushi")

# add=lambda a,b:a+b
# print(add(5,7))

# Local Global variables
# def show_value():
#     x=11   # local variable
#     print(x)
# show_value()
# x=78     # Global variable
# show_value()

# FILE HANDLING
a="Khushi is good"
# file=open("khushi.txt","w")
# file.write(a)

# file=open("khushi.txt","r")
# content=file.read()
# print(content)
# file.close()

# with open("khushi.txt","a") as file:
#     file.write(a)

# ERROR HANDLING
# print("intializing...")
# a=int(input("enter a: \n"))
# b=int(input("enter b: \n"))
# try:
#     print("the value of a/b is",a/b)
# except Exception as e:
#     print("some error occurred")
# finally:
#      print("I will always run")

# print("Thank you...")

# SNAKE WATER GUN
import random
def game_win(user,computer):
    if user==computer:
        return None
    if user=="s"and computer=="w":
        return True
    if user=="w" and computer=="s":
        return False

rand_no=random.randint(1,3)
print("Coputer's turn: Snake(s), Water(w),Gun(g)")
if rand_no==1:
    computer="s"
elif rand_no==2:
    comuter="w"
else:
    computer="g"
user=input("Your turn: Snake(s), Water(w),Gun(g)").lower()
result=game_win(user,computer)
print(f"\nYou chose:{user}")
print(f"\nComputer chose:{computer}")
if result is None:
    print("Its a draw")
elif(result):
    print("you win!")
else:
    print("You lose!")


   