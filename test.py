value = -2000000
countDecimals = 2
value = round(value,int(countDecimals))
valueFormated = str(value).replace('.',',')

commaPos = valueFormated.find(',')

if commaPos == -1 :
    valueFormated += ','

    for n in range(0,countDecimals) :
        valueFormated += '0'
else:
    diff = len(valueFormated) - 1 - commaPos  
    decimalsToAdd = int(countDecimals) - diff

    for n in range(0,decimalsToAdd):
        valueFormated += '0'

commaPos = valueFormated.find(',')
i = len(valueFormated) - 1
n = 0
valueTemp = ''
while i >= 0:
    print(i)
    if i >= commaPos:
        valueTemp = valueFormated[i] + valueTemp
    else:
        print('entra')
        n += 1
        valueTemp = valueFormated[i] + valueTemp
        if i > 0 and valueFormated[i-1] != '-':
            if(n == 3):
                valueTemp = '.' + valueTemp
                n = 0
    
    i -= 1 

valueFormated = valueTemp

print(valueFormated)