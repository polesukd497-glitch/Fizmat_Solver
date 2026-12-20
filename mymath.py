import math

def solve_quadratic(a, b, c):
    D=b**2-4*a*c
    text = f"1)D={D}\n"
    if D > 0:
        x1=(-b+math.sqrt(D))/(2*a)
        x2=(-b-math.sqrt(D))/(2*a)
        text +=f"2) x = {round(x1, 4)}, x2 = {round(x2, 4)}"
    elif D==0:
        x= -b/(2*a)
        text += f"2) x = {round(x, 4)}"
    else:
        text+="2 Действительных корней нет"
    return text

def solve_triangle(a, b, target):
    if a<=0 or b<=0:
        return "Стороны должны быть больше нуля"
    if target == "Гипотенуза":
        c = math.sqrt(a**2+b**2)
        return f"Гипотенуза c = \u221a({a}\u00b2 + {b}\u00b2) = {round(c, 4)}"
    elif target == "Площадь":
        S = 0.5 * a * b
        return f"Площадь S = \u00bd * {a} * {b} = {round(S, 4)}"
    elif target == "Периметр":
        c = math.sqrt(a**2 + b**2)
        P = a + b + c
        return f"1) Гипотенуза c = {round(c, 4)}\n2) Периметр P = {round(P, 4)}"
    elif  target == "Катет":
        if b<=a:
            return "Гипотенуза должна быть больше катета"
        katet = math.sqrt(b**2-a**2)
        return f"Второй катет = \u221a({b}\u00b2- {a}\u00b2) = {round(katet, 4)}"
        
# 1. Равнобедренный треугольник (a — основание, b — боковая сторона)
def solve_isosceles(a, b, target):
    if a <= 0 or b <= 0 or 2 * b <= a:
        return "Такого треугольника не существует!"

    h = math.sqrt(b**2 - (a / 2)**2)

    if target == "Площадь":
        S = 0.5 * a * h
        return f"1) Высота h = {round(h, 4)}\n2) Площадь S = {round(S, 4)}"
    elif target == "Периметр":
        P = a + 2 * b
        return f"Периметр P = {a} + 2·{b} = {round(P, 4)}"


# 2. Круг и окружность (r — радиус)
def solve_circle(r):
    if r <= 0:
        return "Радиус должен быть больше нуля!"

    L = 2 * math.pi * r
    S = math.pi * (r**2)
    return f"1) Длина окружности L = {round(L, 4)}\n2) Площадь круга S = {round(S, 4)}"


# 3. Прямоугольник и квадрат (a, b — стороны)
def solve_rect(a, b):
    if a <= 0 or b <= 0:
        return "Стороны должны быть больше нуля!"

    figura = "Квадрат" if a == b else "Прямоугольник"
    S = a * b
    P = 2 * (a + b)
    d = math.sqrt(a**2 + b**2)
    return f"Фигура: {figura}\n1) Площадь S = {round(S, 4)}\n2) Периметр P = {round(P, 4)}\n3) Диагональ d = {round(d, 4)}"

