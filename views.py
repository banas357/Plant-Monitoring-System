from abc import ABC, abstractmethod
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, List, Optional

from controllers import (
    КонтроллерАналитики,
    КонтроллерМониторинга,
    КонтроллерРеагирования,
    КонтроллерУгодий,
)
from model import Агроном, Инцидент, Пользователь, УчастокПоля


# ==================== Интерфейсы представления ====================

class Представление(ABC):
    @abstractmethod
    def отобразить(self, данные: object = None) -> None:
        pass

    @abstractmethod
    def обновить(self, данные: object = None) -> None:
        pass


class ПредставлениеМониторинга(Представление):
    @abstractmethod
    def показатьКартуПолей(self, участки: List[УчастокПоля]) -> None:
        pass

    @abstractmethod
    def обновитьПоказатели(self, данные: List[object]) -> None:
        pass


class ПредставлениеАналитики(Представление):
    @abstractmethod
    def показатьГрафики(self, история: List[object]) -> None:
        pass

    @abstractmethod
    def показатьПрогноз(self, прогноз: object) -> None:
        pass


class ПредставлениеИнцидентов(Представление):
    @abstractmethod
    def показатьАлерт(self, инцидент: object) -> None:
        pass

    @abstractmethod
    def открытьФормуРешения(self, инцидент: object) -> None:
        pass


class ПредставлениеУгодий(Представление):
    @abstractmethod
    def открытьФормуРегистрации(self) -> None:
        pass

    @abstractmethod
    def показатьНастройкиНорм(self) -> None:
        pass


class БазовоеПредставление(Представление):
    def __init__(self, идПредставления: str) -> None:
        self.идПредставления = идПредставления

    def отобразить(self, данные: object = None) -> None:
        pass

    def обновить(self, данные: object = None) -> None:
        pass


# ==================== <<UI>> Конкретные экраны UI ====================

class ЭкранЗагрузки:
    """UI_Загрузка"""

    def __init__(self, root: tk.Tk, on_complete: Callable[[], None]) -> None:
        self.frame = tk.Frame(root, bg="#1E3A5F")
        self.on_complete = on_complete

        tk.Label(
            self.frame,
            text="🌱 Система мониторинга состояния растений",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#1E3A5F",
        ).pack(pady=(160, 12))

        tk.Label(
            self.frame,
            text="Инициализация приложения и проверка подключения к IoT-датчикам...",
            font=("Segoe UI", 11),
            fg="#CBD5E1",
            bg="#1E3A5F",
        ).pack(pady=(0, 20))

        self.progress = ttk.Progressbar(self.frame, mode="indeterminate", length=320)
        self.progress.pack(pady=10)

    def показать(self) -> None:
        self.frame.pack(fill="both", expand=True)
        self.progress.start(15)
        self.frame.after(900, self._завершить)

    def _завершить(self) -> None:
        self.progress.stop()
        self.frame.pack_forget()
        self.on_complete()


class ЭкранАвторизации:
    """UI_Авторизация и UI_Ошибка"""

    def __init__(
        self,
        root: tk.Tk,
        on_success: Callable[[Пользователь], None],
    ) -> None:
        self.root = root
        self.on_success = on_success
        self.frame = tk.Frame(root, bg="#F1F5F9")

        card = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=36, pady=32)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="Авторизация в системе",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#0F172A",
        ).pack(pady=(0, 6))

        tk.Label(
            card,
            text="Демо-вход: логин agronom, пароль 1234",
            font=("Segoe UI", 9),
            bg="white",
            fg="#64748B",
        ).pack(pady=(0, 16))

        tk.Label(card, text="Логин:", bg="white", anchor="w").pack(fill="x")
        self.login_var = tk.StringVar(value="agronom")
        tk.Entry(card, textvariable=self.login_var, width=32, font=("Segoe UI", 11)).pack(pady=(2, 12))

        tk.Label(card, text="Пароль:", bg="white", anchor="w").pack(fill="x")
        self.pass_var = tk.StringVar(value="1234")
        tk.Entry(card, textvariable=self.pass_var, show="*", width=32, font=("Segoe UI", 11)).pack(pady=(2, 18))

        tk.Button(
            card,
            text="Войти",
            command=self._войти,
            bg="#2563EB",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
        ).pack(fill="x")

    def показать(self) -> None:
        self.frame.pack(fill="both", expand=True)

    def _войти(self) -> None:
        if self.login_var.get().strip() == "agronom" and self.pass_var.get().strip() == "1234":
            self.frame.pack_forget()
            user = Агроном("USR-1", "Иван Иванов", "agronom", "Агроном", "Ведущий агроном")
            self.on_success(user)
        else:
            # UI_Ошибка
            messagebox.showerror(
                "Ошибка входа (UI_Ошибка)",
                "Неверный логин или пароль. Используйте agronom / 1234.",
            )


class ЭкранИнцидентов(БазовоеПредставление, ПредставлениеИнцидентов):
    """<<UI>> Модальное окно UI_Инциденты"""

    def __init__(
        self,
        parent: tk.Misc,
        контроллер: КонтроллерРеагирования,
        on_resolved: Callable[[], None],
    ) -> None:
        super().__init__("UI_Инциденты")
        self.parent = parent
        self.контроллер = контроллер
        self.on_resolved = on_resolved

    def показатьАлерт(self, инцидент: object) -> None:
        self.открытьФормуРешения(инцидент)

    def открытьФормуРешения(self, инцидент: object) -> None:
        if not isinstance(инцидент, Инцидент):
            return
        win = tk.Toplevel(self.parent)
        win.title(f"Инцидент {инцидент.идИнцидента}")
        win.geometry("460x320")
        win.configure(bg="white")
        win.grab_set()

        tk.Label(
            win,
            text=инцидент.типИнцидента,
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#B91C1C" if инцидент.уровеньКритичности >= 2 else "#B45309",
        ).pack(anchor="w", padx=20, pady=(16, 4))

        tk.Label(win, text=f"Участок: {инцидент.участок} | Время: {инцидент.время}", bg="white", fg="#475569").pack(
            anchor="w", padx=20
        )
        tk.Label(win, text=f"Текущий статус: {инцидент.статус}", bg="white", fg="#0F172A").pack(
            anchor="w", padx=20, pady=(4, 12)
        )

        tk.Label(
            win,
            text=инцидент.описание,
            wraplength=410,
            justify="left",
            bg="#F8FAFC",
            padx=12,
            pady=12,
        ).pack(fill="x", padx=20, pady=6)

        btn_frame = tk.Frame(win, bg="white")
        btn_frame.pack(fill="x", padx=20, pady=20)

        def принять_решение(текст: str) -> None:
            self.контроллер.зафиксироватьРешение(текст, инцидент.идИнцидента)
            self.on_resolved()
            win.destroy()

        tk.Button(
            btn_frame,
            text="Назначить полив / Обработать",
            bg="#2563EB",
            fg="white",
            relief="flat",
            padx=12,
            pady=6,
            command=lambda: принять_решение("Назначен внеплановый полив"),
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            btn_frame,
            text="Отклонить (ложная тревога)",
            bg="#E2E8F0",
            fg="#0F172A",
            relief="flat",
            padx=12,
            pady=6,
            command=lambda: принять_решение("Ложная тревога"),
        ).pack(side="left")

        tk.Button(btn_frame, text="Закрыть", relief="flat", command=win.destroy).pack(side="right")


class ЭкранМониторинга(БазовоеПредставление, ПредставлениеМониторинга):
    """<<UI>> UI_Мониторинг"""

    def __init__(
        self,
        parent: tk.Misc,
        контроллер: КонтроллерМониторинга,
        контроллерРеагирования: КонтроллерРеагирования,
        представлениеИнцидентов: ЭкранИнцидентов,
    ) -> None:
        super().__init__("UI_Мониторинг")
        self.контроллер = контроллер
        self.контроллерРеагирования = контроллерРеагирования
        self.представлениеИнцидентов = представлениеИнцидентов
        self.frame = tk.Frame(parent, bg="#F8FAFC")
        self.notify_tab = "Активные"
        self._построить_интерфейс()

    def _построить_интерфейс(self) -> None:
        # Левая панель фильтров
        left = tk.Frame(self.frame, bg="white", width=190, bd=1, relief="solid", padx=12, pady=12)
        left.pack(side="left", fill="y", padx=(12, 6), pady=12)
        left.pack_propagate(False)

        tk.Label(left, text="ВИДЫ", font=("Segoe UI", 9, "bold"), fg="#64748B", bg="white").pack(anchor="w")
        for label in ("Текущая ситуация", "Динамика показателей", "Проблемные зоны", "История событий"):
            tk.Label(left, text=f"• {label}", bg="white", fg="#1E293B", pady=4).pack(anchor="w")

        tk.Label(left, text="\nФИЛЬТРЫ", font=("Segoe UI", 9, "bold"), fg="#64748B", bg="white").pack(anchor="w")
        for flt in ("Засуха / Влажность", "Вредители / Болезни"):
            var = tk.BooleanVar(value=True)
            tk.Checkbutton(left, text=flt, variable=var, bg="white").pack(anchor="w")

        # Центральная часть: карта + KPI
        center = tk.Frame(self.frame, bg="#F8FAFC")
        center.pack(side="left", fill="both", expand=True, padx=6, pady=12)

        self.map_canvas = tk.Canvas(center, bg="#1E3A5F", height=320, highlightthickness=0)
        self.map_canvas.pack(fill="both", expand=True)

        kpi_frame = tk.Frame(center, bg="#F8FAFC")
        kpi_frame.pack(fill="x", pady=(10, 0))

        self.kpi_labels = {}
        kpis = [
            ("humidity", "Средняя влажность", "42 %", "#DC2626"),
            ("temp", "Температура грунта", "21 °C", "#16A34A"),
            ("incidents", "Активные инциденты", "2", "#DC2626"),
            ("sensors", "Исправность IoT", "98 %", "#16A34A"),
        ]
        for key, title, val, color in kpis:
            card = tk.Frame(kpi_frame, bg="white", bd=1, relief="solid", padx=12, pady=10)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(card, text=title, font=("Segoe UI", 9), fg="#64748B", bg="white").pack(anchor="w")
            lbl = tk.Label(card, text=val, font=("Segoe UI", 16, "bold"), fg=color, bg="white")
            lbl.pack(anchor="w", pady=(4, 0))
            self.kpi_labels[key] = lbl

        # Правая панель: Системные уведомления
        right = tk.Frame(self.frame, bg="white", width=290, bd=1, relief="solid", padx=12, pady=12)
        right.pack(side="right", fill="y", padx=(6, 12), pady=12)
        right.pack_propagate(False)

        tk.Label(right, text="Системные уведомления", font=("Segoe UI", 11, "bold"), bg="white").pack(anchor="w")

        tabs = tk.Frame(right, bg="white")
        tabs.pack(fill="x", pady=8)
        for t in ("Активные", "Решенные", "История"):
            tk.Button(
                tabs,
                text=t,
                relief="flat",
                bg="#EFF6FF" if t == self.notify_tab else "#F1F5F9",
                command=lambda tab=t: self._сменить_вкладку_уведомлений(tab),
            ).pack(side="left", padx=2)

        self.notify_container = tk.Frame(right, bg="white")
        self.notify_container.pack(fill="both", expand=True)

    def _сменить_вкладку_уведомлений(self, tab: str) -> None:
        self.notify_tab = tab
        self.обновить()

    def отобразить(self, данные: object = None) -> None:
        self.frame.pack(fill="both", expand=True)
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        участки = self.контроллер.получитьСостояниеПолей()
        self.показатьКартуПолей(участки)
        self._отрисовать_уведомления()

    def показатьКартуПолей(self, участки: List[УчастокПоля]) -> None:
        self.map_canvas.delete("all")
        self.map_canvas.create_text(
            20, 22, anchor="w", text="Интерактивная карта полей", fill="white", font=("Segoe UI", 14, "bold")
        )
        self.map_canvas.create_text(
            20, 44, anchor="w", text="Визуализация состояния посевов в реальном времени", fill="#CBD5E1", font=("Segoe UI", 9)
        )
        x = 30
        for u in участки:
            color = "#22C55E" if u.текущаяВлажность > 50 else ("#F59E0B" if u.текущаяВлажность >= 30 else "#EF4444")
            rect = self.map_canvas.create_rectangle(x, 80, x + 170, 230, fill=color, outline="white", width=2)
            self.map_canvas.create_text(
                x + 85, 130, text=u.номерСектора, fill="white", font=("Segoe UI", 10, "bold"), width=150
            )
            self.map_canvas.create_text(
                x + 85, 175, text=f"Влажность: {u.текущаяВлажность:.0f}%\nТемп: {u.текущаяТемпература:.1f}°C",
                fill="white", font=("Segoe UI", 9)
            )
            self.map_canvas.tag_bind(
                rect,
                "<Button-1>",
                lambda _e, sec=u: messagebox.showinfo(
                    sec.номерСектора,
                    f"Культура: {sec.культура.название if sec.культура else '-'}\n"
                    f"Почва: {sec.типПочвы}\nВлажность: {sec.текущаяВлажность}%\nТемпература: {sec.текущаяТемпература}°C",
                ),
            )
            x += 190

        # Легенда
        self.map_canvas.create_rectangle(30, 255, 450, 290, fill="white", outline="")
        self.map_canvas.create_text(45, 272, anchor="w", text="Легенда:  🟢 Норма (>50%)   🟡 Внимание (30-50%)   🔴 Критически (<30%)", font=("Segoe UI", 9))

    def _отрисовать_уведомления(self) -> None:
        for w in self.notify_container.winfo_children():
            w.destroy()

        все = self.контроллерРеагирования.получитьУведомления()
        активные = [i for i in все if i.статус == "Активный"]
        self.kpi_labels["incidents"].config(text=str(len(активные)))

        if self.notify_tab == "Активные":
            показ = активные
        elif self.notify_tab == "Решенные":
            показ = [i for i in все if i.статус != "Активный"]
        else:
            показ = все

        if not показ:
            tk.Label(self.notify_container, text="Событий нет", bg="white", fg="#64748B").pack(pady=20)
            return

        for инц in показ:
            border = "#EF4444" if инц.уровеньКритичности >= 2 else "#F59E0B"
            card = tk.Frame(self.notify_container, bg="#FFFBEB" if инц.уровеньКритичности == 1 else "#FEF2F2", bd=1, relief="solid", padx=8, pady=8)
            card.pack(fill="x", pady=6)
            tk.Label(card, text=f"{инц.типИнцидента} ({инц.время})", font=("Segoe UI", 9, "bold"), fg=border, bg=card["bg"]).pack(anchor="w")
            tk.Label(card, text=инц.участок, font=("Segoe UI", 8, "bold"), bg=card["bg"]).pack(anchor="w")
            tk.Label(card, text=инц.описание, wraplength=245, justify="left", font=("Segoe UI", 8), bg=card["bg"]).pack(anchor="w", pady=(2, 6))
            tk.Button(
                card,
                text="Детали / Форма",
                bg="#2563EB",
                fg="white",
                relief="flat",
                font=("Segoe UI", 8),
                command=lambda item=инц: self.представлениеИнцидентов.открытьФормуРешения(item),
            ).pack(anchor="w")

    def обновитьПоказатели(self, данные: List[object]) -> None:
        self.обновить(данные)


class ЭкранАналитики(БазовоеПредставление, ПредставлениеАналитики):
    """<<UI>> UI_Аналитика (экран, отсутствовавший в PDF из-за дубля)"""

    def __init__(self, parent: tk.Misc, контроллер: КонтроллерАналитики) -> None:
        super().__init__("UI_Аналитика")
        self.контроллер = контроллер
        self.frame = tk.Frame(parent, bg="#F8FAFC")
        self._построить_интерфейс()

    def _построить_интерфейс(self) -> None:
        top = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=16, pady=12)
        top.pack(fill="x", padx=16, pady=(12, 8))

        tk.Label(top, text="Аналитика, динамика показателей и прогнозы", font=("Segoe UI", 13, "bold"), bg="white").pack(side="left")
        tk.Button(
            top,
            text="Сформировать прогноз",
            bg="#2563EB",
            fg="white",
            relief="flat",
            padx=12,
            pady=4,
            command=self._обновить_прогноз,
        ).pack(side="right")

        self.chart_canvas = tk.Canvas(self.frame, bg="white", height=280, bd=1, relief="solid")
        self.chart_canvas.pack(fill="both", expand=True, padx=16, pady=6)

        self.forecast_lbl = tk.Label(
            self.frame,
            text="",
            font=("Segoe UI", 10),
            bg="white",
            fg="#0F172A",
            bd=1,
            relief="solid",
            padx=16,
            pady=14,
            anchor="w",
        )
        self.forecast_lbl.pack(fill="x", padx=16, pady=(6, 12))

    def _обновить_прогноз(self) -> None:
        прогноз = self.контроллер.формироватьПрогноз()
        self.показатьПрогноз(прогноз)

    def отобразить(self, данные: object = None) -> None:
        self.frame.pack(fill="both", expand=True)
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        история = self.контроллер.анализироватьПоказатели()
        self.показатьГрафики(история)
        self.показатьПрогноз(self.контроллер.формироватьПрогноз())

    def показатьГрафики(self, история: List[object]) -> None:
        self.chart_canvas.delete("all")
        self.chart_canvas.create_text(20, 20, anchor="w", text="Динамика влажности почвы (%)", font=("Segoe UI", 11, "bold"))

        values = [getattr(d, "значение", 40.0) for d in история] or [48, 45, 42, 36, 28]
        # Пороговая линия нормы (35%)
        norm_y = 250 - (35 / 100) * 180
        self.chart_canvas.create_line(50, norm_y, 700, norm_y, fill="#EF4444", dash=(4, 4))
        self.chart_canvas.create_text(705, norm_y, anchor="w", text="Мин. норма (35%)", fill="#EF4444", font=("Segoe UI", 8))

        pts = []
        step = 130
        for idx, val in enumerate(values):
            x = 70 + idx * step
            y = 250 - (val / 100) * 180
            pts.extend([x, y])
            self.chart_canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#2563EB", outline="")
            self.chart_canvas.create_text(x, y - 14, text=f"{val:.0f}%", font=("Segoe UI", 9, "bold"))

        if len(pts) >= 4:
            self.chart_canvas.create_line(*pts, fill="#2563EB", width=2)

    def показатьПрогноз(self, прогноз: object) -> None:
        self.forecast_lbl.config(text=f"Аналитический прогноз: {прогноз}")


class ЭкранУгодий(БазовоеПредставление, ПредставлениеУгодий):
    """<<UI>> UI_Угодья"""

    def __init__(self, parent: tk.Misc, контроллер: КонтроллерУгодий) -> None:
        super().__init__("UI_Угодья")
        self.контроллер = контроллер
        self.frame = tk.Frame(parent, bg="#F8FAFC")
        self._построить_интерфейс()

    def _построить_интерфейс(self) -> None:
        # Левая таблица: Реестр участков и полей
        left = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=16, pady=16)
        left.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=12)

        hdr = tk.Frame(left, bg="white")
        hdr.pack(fill="x", pady=(0, 10))
        tk.Label(hdr, text="Реестр участков и полей", font=("Segoe UI", 12, "bold"), bg="white").pack(side="left")
        tk.Button(hdr, text="+ Добавить поле", bg="#EFF6FF", fg="#2563EB", relief="flat", command=self.открытьФормуРегистрации).pack(side="right")

        cols = ("id", "name", "area", "sensors", "status")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", height=12)
        self.tree.heading("id", text="ID участка")
        self.tree.heading("name", text="Название / Культура")
        self.tree.heading("area", text="Площадь")
        self.tree.heading("sensors", text="Сенсоров")
        self.tree.heading("status", text="Статус")
        self.tree.column("id", width=90)
        self.tree.column("name", width=210)
        self.tree.column("area", width=80)
        self.tree.column("sensors", width=80)
        self.tree.column("status", width=100)
        self.tree.pack(fill="both", expand=True)

        # Правая панель конфигурации
        right = tk.Frame(self.frame, bg="white", width=320, bd=1, relief="solid", padx=16, pady=16)
        right.pack(side="right", fill="y", padx=(8, 16), pady=12)
        right.pack_propagate(False)

        tk.Label(right, text="Конфигурация участка", font=("Segoe UI", 12, "bold"), bg="white").pack(anchor="w", pady=(0, 12))

        tk.Label(right, text="Культура:", bg="white").pack(anchor="w")
        self.crop_var = tk.StringVar(value="Пшеница озимая")
        ttk.Combobox(right, textvariable=self.crop_var, values=["Пшеница озимая", "Кукуруза", "Томаты"]).pack(fill="x", pady=(2, 10))

        tk.Label(right, text="Мин. влажность (%):", bg="white").pack(anchor="w")
        self.min_var = tk.StringVar(value="35")
        tk.Entry(right, textvariable=self.min_var).pack(fill="x", pady=(2, 10))

        tk.Label(right, text="Макс. влажность (%):", bg="white").pack(anchor="w")
        self.max_var = tk.StringVar(value="70")
        tk.Entry(right, textvariable=self.max_var).pack(fill="x", pady=(2, 16))

        tk.Button(
            right,
            text="Сохранить конфигурацию",
            bg="#2563EB",
            fg="white",
            relief="flat",
            pady=8,
            command=self.показатьНастройкиНорм,
        ).pack(fill="x")

    def отобразить(self, данные: object = None) -> None:
        self.frame.pack(fill="both", expand=True)
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for u in self.контроллер.репозиторийУгодий.получитьУчастки():
            crop_name = u.культура.название if u.культура else "-"
            status = "Обрыв связи" if any(s.статус != "OK" for s in u.сенсоры) else "Онлайн"
            self.tree.insert("", "end", values=(u.идУчастка, f"{u.номерСектора} ({crop_name})", f"{u.площадь} га", len(u.сенсоры), status))

    def открытьФормуРегистрации(self) -> None:
        self.контроллер.зарегистрироватьПоле("Новое поле", 45.0)
        self.обновить()
        messagebox.showinfo("Успех", "Новое поле зарегистрировано в системе.")

    def показатьНастройкиНорм(self) -> None:
        try:
            мин = float(self.min_var.get())
            макс = float(self.max_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите числовые значения норм.")
            return
        self.контроллер.задатьНормы(self.crop_var.get(), мин, макс)
        messagebox.showinfo("Сохранено", f"Нормы для «{self.crop_var.get()}» обновлены ({мин}% – {макс}%).")


class ГлавноеОкно:
    """UI_ГлавноеМеню и UI_Выход"""

    def __init__(
        self,
        root: tk.Tk,
        экранМониторинга: ЭкранМониторинга,
        экранАналитики: ЭкранАналитики,
        экранУгодий: ЭкранУгодий,
        on_logout: Callable[[], None],
    ) -> None:
        self.root = root
        self.on_logout = on_logout
        self.frame = tk.Frame(root, bg="#F8FAFC")

        self.экраны = {
            "Мониторинг угодий": экранМониторинга,
            "Аналитика и прогнозы": экранАналитики,
            "Управление угодьями": экранУгодий,
        }

        # Верхняя панель
        header = tk.Frame(self.frame, bg="white", height=52, bd=1, relief="solid", padx=16)
        header.pack(fill="x")
        tk.Label(header, text="🌱 Система мониторинга состояния растений", font=("Segoe UI", 12, "bold"), bg="white").pack(side="left", pady=10)

        right_hdr = tk.Frame(header, bg="white")
        right_hdr.pack(side="right", pady=10)
        self.user_lbl = tk.Label(right_hdr, text="", bg="white", fg="#334155")
        self.user_lbl.pack(side="left", padx=(0, 12))
        tk.Button(right_hdr, text="[Выйти]", fg="#DC2626", bg="white", relief="flat", command=self._выход).pack(side="left")

        # Вкладки навигации
        nav = tk.Frame(self.frame, bg="white", padx=16)
        nav.pack(fill="x")
        self.tab_buttons: dict[str, tk.Button] = {}
        for name in self.экраны:
            btn = tk.Button(
                nav,
                text=name,
                bg="white",
                fg="#334155",
                relief="flat",
                padx=14,
                pady=8,
                font=("Segoe UI", 10, "bold"),
                command=lambda n=name: self.переключить_экран(n),
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_buttons[name] = btn

        self.content = tk.Frame(self.frame, bg="#F8FAFC")
        self.content.pack(fill="both", expand=True)

        # Переносим фреймы экранов внутрь self.content
        for scr in self.экраны.values():
            scr.frame = tk.Frame(self.content, bg="#F8FAFC")
            scr._построить_интерфейс()

    def показать(self, user: Пользователь) -> None:
        self.user_lbl.config(text=f"• Подключено | {user.ФИО} ({user.роль})")
        self.frame.pack(fill="both", expand=True)
        self.переключить_экран("Мониторинг угодий")

    def переключить_экран(self, имя: str) -> None:
        for name, scr in self.экраны.items():
            scr.frame.pack_forget()
            self.tab_buttons[name].config(fg="#64748B")
        self.tab_buttons[имя].config(fg="#2563EB")
        self.экраны[имя].отобразить()

    def _выход(self) -> None:
        # UI_Выход
        if messagebox.askyesno("Выход (UI_Выход)", "Завершить сессию авторизации и закрыть приложение?"):
            self.frame.pack_forget()
            self.on_logout()