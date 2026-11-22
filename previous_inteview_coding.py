in1="a2b5c4"
exp1="aabbbbbcccc"
out1=""
for i in range(len(in1)):
    # BOTH WORKS
    # if i%2==0:
    #     out1+=in1[i]*int(in1[i+1])
    if in1[i].isinstance(str):
        out1+=in1[i]*int(in1[i+1])
print(out1)