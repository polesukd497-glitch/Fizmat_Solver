import flet as ft
import math
import re
import mymath


def main(page: ft.Page):
    page.title = "FizMat Solver"
    page.bgcolor = "#1e1e1e"
    page.padding = 6
    page.theme_mode = ft.ThemeMode.DARK
    page.window.orientation = ft.PageOrientation.LANDSCAPE

    history = []
    current_page = 1

    # --- Математические помощники ---
    def sin_deg(x): return math.sin(math.radians(x))
    def cos_deg(x): return math.cos(math.radians(x))
    def tan_deg(x): return math.tan(math.radians(x))

    def custom_log(a, b=None):
        return math.log10(a) if b is None else math.log(b, a)

    # --- Главный экран ввода ---
    display = ft.TextField(
        value="",
        text_align=ft.TextAlign.RIGHT,
        text_size=22,
        bgcolor="#2d2d2d",
        color="white",
        border_color="transparent",
        read_only=True,  # Чтобы не вылезала клавиатура Android!
        expand=True,
    )

    def add_sym(s):
        if display.value == "Ошибка":
            display.value = ""
        display.value += s
        page.update()

    def add_func(fn):
        if display.value == "Ошибка":
            display.value = ""
        display.value += f"{fn}("
        page.update()

    def clear_disp(_=None):
        display.value = ""
        page.update()

    def backspace(_=None):
        if display.value == "Ошибка":
            display.value = ""
        else:
            display.value = display.value[:-1]
        page.update()

    def calculate(_=None):
        raw = display.value
        if not raw:
            return
        try:
            expr = raw.replace("^", "**").replace("π", "math.pi")
            expr = re.sub(r"\be\b", "math.e", expr)
            expr = expr.replace("√(", "math.sqrt(").replace("log(", "custom_log(")
            expr = expr.replace("ln(", "math.log(").replace("sin(", "sin_deg(")
            expr = expr.replace("cos(", "cos_deg(").replace("tan(", "tan_deg(")
            expr = expr.replace("fact(", "math.factorial(")
            expr = re.sub(r"(\d+(?:\.\d+)?)\s*([+-])\s*(\d+(?:\.\d+)?)%", r"\1\2(\1*\3/100)", expr)
            expr = expr.replace("%", "/100")

            # Автозакрытие скобок, если забыли закрыть в конце
            open_b = expr.count("(") - expr.count(")")
            if open_b > 0:
                expr += ")" * open_b

            res = round(eval(expr), 10)
            history.append(f"{raw} = {res}")
            display.value = str(res)
        except Exception:
            display.value = "Ошибка"
        page.update()

    # --- Вспомогательная мини-клавиатура для всплывающих окон ---
    def make_numpad(fields, active_idx, on_solve, btn_label="Посчитать", btn_color="#ff9500", with_minus=False):
        def press(s):
            fields[active_idx[0]].value += s
            page.update()

        def clr():
            fields[active_idx[0]].value = ""
            page.update()

        def nxt():
            active_idx[0] = (active_idx[0] + 1) % len(fields)
            for i, f in enumerate(fields):
                f.border_color = "#0a84ff" if i == active_idx[0] else "#444444"
            page.update()

        def mk(txt, fn, bg="#333333", fg="white", exp=1):
            return ft.ElevatedButton(
                txt, on_click=fn, bgcolor=bg, color=fg, expand=exp,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=6), padding=4),
            )

        rows = [
            ft.Row([mk("7", lambda _: press("7")), mk("8", lambda _: press("8")), mk("9", lambda _: press("9"))], spacing=4),
            ft.Row([mk("4", lambda _: press("4")), mk("5", lambda _: press("5")), mk("6", lambda _: press("6"))], spacing=4),
            ft.Row([mk("1", lambda _: press("1")), mk("2", lambda _: press("2")), mk("3", lambda _: press("3"))], spacing=4),
            ft.Row([
                mk("C", lambda _: clr(), "#a5a5a5", "black"),
                mk("0", lambda _: press("0")),
                mk(".", lambda _: press(".")),
            ], spacing=4),
            ft.Row([
                mk("-", lambda _: press("-")) if with_minus else mk("Поле ⇄", lambda _: nxt(), "#333333", "#0a84ff"),
                mk("Поле ⇄", lambda _: nxt(), "#333333", "#0a84ff") if with_minus else mk(btn_label, on_solve, btn_color, "white", exp=2),
            ], spacing=4),
        ]
        if with_minus:
            rows.append(ft.Row([mk(btn_label, on_solve, btn_color, "white")], spacing=4))
        return ft.Column(rows, spacing=4, expand=True)

    def show_dialog(title, content_ctrl):
        dlg = ft.AlertDialog(
            title=ft.Text(title, size=16, weight=ft.FontWeight.BOLD),
            content=content_ctrl,
            bgcolor="#1e1e1e",
            actions=[ft.TextButton("Закрыть", on_click=lambda _: page.close(dlg))],
        )
        page.open(dlg)

    # --- Всплывающие окна модулей ---
    def open_physics(title, l1, l2, res_name, unit, op):
        f1 = ft.TextField(label=l1, read_only=True, border_color="#0a84ff", text_size=14, height=45)
        f2 = ft.TextField(label=l2, read_only=True, border_color="#444444", text_size=14, height=45)
        res_txt = ft.Text(f"{res_name} = ?", size=16, weight=ft.FontWeight.BOLD, color="#ff9500")
        idx = [0]

        def solve(_):
            try:
                a, b = float(f1.value), float(f2.value)
                ans = a * b if op == "*" else a / b
                res_txt.value = f"{res_name} = {round(ans, 6)} {unit}"
            except Exception:
                res_txt.value = "Ошибка ввода!"
            page.update()

        left = ft.Column([f1, f2, res_txt], spacing=8, expand=True)
        right = make_numpad([f1, f2], idx, solve, f"= {res_name}")
        show_dialog(title, ft.Row([left, right], spacing=10, width=420, height=230))

    def open_quad(_):
        fa = ft.TextField(label="a", read_only=True, border_color="#0a84ff", text_size=12, height=32, content_padding=4)
fb = ft.TextField(label="b", read_only=True, border_color="#444444", text_size=12, height=32, content_padding=4)
fc = ft.TextField(label="c", read_only=True, border_color="#444444", text_size=12, height=32, content_padding=4)
res_txt = ft.Text("Введи a, b, c", size=12, weight=ft.FontWeight.BOLD, color="#ff9500")
idx = [0]

def solve(_):
    try:
        res_txt.value = mymath.solve_quadratic(float(fa.value), float(fb.value), float(fc.value))
    except Exception:
        res_txt.value = "Ошибка! Проверь числа"
    page.update()

left = ft.Column([fa, fb, fc, res_txt], spacing=3, expand=True)
right = make_numpad([fa, fb, fc], idx, solve, "Решить", "#30d158", with_minus=True)
show_dialog("ax² + bx + c = 0", ft.Row([left, right], spacing=8, width=460, height=185))

    def open_tri_wizard(_):
        box = ft.Column(spacing=8, width=420, height=240)

        def step1():
            box.controls = [
                ft.Text("Какой треугольник?", size=15, weight=ft.FontWeight.BOLD),
                ft.ElevatedButton("Прямоугольный", bgcolor="#bf5af2", color="white", width=220, on_click=lambda _: step2("Прямоугольный")),
                ft.ElevatedButton("Равнобедренный", bgcolor="#bf5af2", color="white", width=220, on_click=lambda _: step2("Равнобедренный")),
            ]
            page.update()

        def step2(t_type):
            targets = ["Площадь", "Периметр", "Гипотенуза", "Катет"] if t_type == "Прямоугольный" else ["Площадь", "Периметр"]
            box.controls = [ft.Text(f"{t_type}: что найти?", size=14, weight=ft.FontWeight.BOLD)] + [
                ft.ElevatedButton(t, bgcolor="#333333", color="#bf5af2", width=200, on_click=lambda _, trg=t: step3(t_type, trg))
                for t in targets
            ] + [ft.TextButton("← Назад", on_click=lambda _: step1())]
            page.update()

        def step3(t_type, target):
            l1, l2 = ("Катет a", "Гипотенуза c") if (t_type == "Прямоугольный" and target == "Катет") else (
                ("Катет a", "Катет b") if t_type == "Прямоугольный" else ("Основание a", "Боковая b")
            )
            f1 = ft.TextField(label=l1, read_only=True, border_color="#0a84ff", text_size=13, height=42)
            f2 = ft.TextField(label=l2, read_only=True, border_color="#444444", text_size=13, height=42)
            res_txt = ft.Text("Введи стороны", size=13, weight=ft.FontWeight.BOLD, color="#bf5af2")
            idx = [0]

            def solve(_):
                try:
                    a, b = float(f1.value), float(f2.value)
                    res_txt.value = mymath.solve_triangle(a, b, target) if t_type == "Прямоугольный" else mymath.solve_isosceles(a, b, target)
                except Exception:
                    res_txt.value = "Ошибка! Введи числа"
                page.update()

            left = ft.Column([f1, f2, res_txt], spacing=6, expand=True)
            right = make_numpad([f1, f2], idx, solve, "Найти", "#bf5af2")
            box.controls = [ft.Row([left, right], spacing=10, expand=True)]
            page.update()

        step1()
        show_dialog("Геометрия: Треугольники", box)

    def open_geom(mode):
        f1 = ft.TextField(label="Радиус r" if mode == "Круг" else "Сторона a", read_only=True, border_color="#0a84ff", text_size=13, height=42)
        f2 = ft.TextField(label="(не нужно)" if mode == "Круг" else "Сторона b", read_only=True, border_color="#444444", text_size=13, height=42)
        res_txt = ft.Text("Введи данные", size=13, weight=ft.FontWeight.BOLD, color="#bf5af2")
        idx = [0]

        def solve(_):
            try:
                a = float(f1.value)
                res_txt.value = mymath.solve_circle(a) if mode == "Круг" else mymath.solve_rect(a, float(f2.value))
            except Exception:
                res_txt.value = "Ошибка! Введи числа"
            page.update()

        left = ft.Column([f1, f2, res_txt], spacing=6, expand=True)
        right = make_numpad([f1, f2], idx, solve, "Посчитать", "#bf5af2")
        show_dialog(f"Геометрия: {mode}", ft.Row([left, right], spacing=10, width=420, height=230))

    def open_hist(_):
        items = ft.Column(
            [ft.TextButton(h, on_click=lambda _, txt=h: add_sym(txt.split(" = ")[-1])) for h in reversed(history)]
            or [ft.Text("История пока пуста", color="#a5a5a5")],
            scroll=ft.ScrollMode.AUTO, width=320, height=180,
        )
        show_dialog("История (нажми чтобы вставить)", items)

    def open_about(_):
        info = ft.Column([
            ft.Text("FizMat Solver v1.0", size=20, weight=ft.FontWeight.BOLD, color="#ff9500"),
            ft.Text("Разработчик: Дмитрий\nСтек: Python • Flet • mymath", size=13),
            ft.Text("• Инженерный калькулятор\n• Физика и Геометрия\n• Квадратные уравнения через D", size=12, color="#a5a5a5"),
        ], spacing=8, width=320, height=160)
        show_dialog("О программе", info)

    # --- Сборка сетки кнопок главного экрана ---
    def btn(txt, fn, bg="#333333", fg="white", sz=14):
        return ft.ElevatedButton(
            txt, on_click=fn, bgcolor=bg, color=fg, expand=True,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8), padding=2, text_style=ft.TextStyle(size=sz, weight=ft.FontWeight.W_600)),
        )

    # Динамические кнопки правой колонки (Стр. 1 <-> Стр. 2)
    slot1 = btn("ρ=m/V", lambda _: open_physics("Плотность", "Масса m", "Объём V", "ρ", "кг/м³", "/"), "#0a84ff", "white", 12)
    slot2 = btn("P=F/S", lambda _: open_physics("Давление", "Сила F", "Площадь S", "P", "Па", "/"), "#0a84ff", "white", 12)
    slot3 = btn("ax²+bx+c", open_quad, "#30d158", "black", 11)
    page_btn = btn("Стр. 1 ⇄", None, "#48484a", "white", 11)

    def switch_page(_):
        nonlocal current_page
        if current_page == 1:
            slot1.text, slot1.bgcolor, slot1.on_click = "Δ Треуг.", "#bf5af2", open_tri_wizard
            slot2.text, slot2.bgcolor, slot2.on_click = "◯ Круг", "#bf5af2", lambda _: open_geom("Круг")
            slot3.text, slot3.bgcolor, slot3.color, slot3.on_click = "▭ Прямоуг", "#bf5af2", "white", lambda _: open_geom("Прямоугольник")
            page_btn.text = "Стр. 2 ⇄"
            current_page = 2
        else:
            slot1.text, slot1.bgcolor, slot1.on_click = "ρ=m/V", "#0a84ff", lambda _: open_physics("Плотность", "Масса m", "Объём V", "ρ", "кг/м³", "/")
            slot2.text, slot2.bgcolor, slot2.on_click = "P=F/S", "#0a84ff", lambda _: open_physics("Давление", "Сила F", "Площадь S", "P", "Па", "/")
            slot3.text, slot3.bgcolor, slot3.color, slot3.on_click = "ax²+bx+c", "#30d158", "black", open_quad
            page_btn.text = "Стр. 1 ⇄"
            current_page = 1
        page.update()

    page_btn.on_click = switch_page

    grid = ft.Column([
        ft.Row([display, btn("Info", open_about, "#333333", "#0a84ff", 12)], spacing=4, expand=True),
        ft.Row([
            btn("C", clear_disp, "#a5a5a5", "black"), btn("⌫", backspace, "#a5a5a5", "black"),
            btn("(", lambda _: add_sym("(")), btn("/", lambda _: add_sym("/")),
            btn("π", lambda _: add_sym("π")), btn("log", lambda _: add_func("log"), "#262626", "#ff9500", 12),
            btn("sin", lambda _: add_func("sin"), "#262626", "#ff9500", 12), slot1,
        ], spacing=4, expand=True),
        ft.Row([
            btn("7", lambda _: add_sym("7")), btn("8", lambda _: add_sym("8")), btn("9", lambda _: add_sym("9")),
            btn("*", lambda _: add_sym("*")), btn("e", lambda _: add_sym("e")),
            btn("ln", lambda _: add_func("ln"), "#262626", "#ff9500", 12),
            btn("cos", lambda _: add_func("cos"), "#262626", "#ff9500", 12), slot2,
        ], spacing=4, expand=True),
        ft.Row([
            btn("4", lambda _: add_sym("4")), btn("5", lambda _: add_sym("5")), btn("6", lambda _: add_sym("6")),
            btn("-", lambda _: add_sym("-")), btn("^", lambda _: add_sym("^")),
            btn("fact", lambda _: add_func("fact"), "#262626", "#ff9500", 11),
            btn("tan", lambda _: add_func("tan"), "#262626", "#ff9500", 12), slot3,
        ], spacing=4, expand=True),
        ft.Row([
            btn("1", lambda _: add_sym("1")), btn("2", lambda _: add_sym("2")), btn("3", lambda _: add_sym("3")),
            btn("+", lambda _: add_sym("+")), btn("√", lambda _: add_func("√")),
            btn("|x|", lambda _: add_func("abs"), "#262626", "#ff9500", 12),
            btn("F=ma", lambda _: open_physics("Сила", "Масса m", "Ускорение a", "F", "Н", "*"), "#0a84ff", "white", 11),
            btn("История", open_hist, "#333333", "#ff9500", 11),
        ], spacing=4, expand=True),
        ft.Row([
            btn(")", lambda _: add_sym(")")), btn("0", lambda _: add_sym("0")), btn(".", lambda _: add_sym(".")),
            btn("=", calculate, "#ff9500", "white"), btn(",", lambda _: add_sym(",")), btn("%", lambda _: add_sym("%")),
            btn("S=vt", lambda _: open_physics("Расстояние", "Скорость v", "Время t", "S", "м", "*"), "#0a84ff", "white", 11),
            page_btn,
        ], spacing=4, expand=True),
    ], spacing=4, expand=True)

    page.add(grid)


ft.app(target=main)
