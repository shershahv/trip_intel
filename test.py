values = [10,8,6,5,0,4,3,2]

for value in values:
    try:
        print(10/value)
    except ZeroDivisionError:
        # print("zer division")
        # pass
        continue
print("looop out")



# the difference between finally and else in exception handling
