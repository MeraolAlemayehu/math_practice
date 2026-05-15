# NEW set
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

c = a.symmetric_difference(b)   # or a ^ b
print(c)                        # {1, 2, 5, 6}
print(a)                        # {1, 2, 3, 4} ← unchanged

# IN-PLACE
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

a.symmetric_difference_update(b)   # or a ^= b
print(a)                           # {1, 2, 5, 6} ← a changed!
print(b)                           # {3, 4, 5, 6} ← unchanged