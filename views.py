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
from model import Агроном, ДанныеСенсора, Инцидент, Пользователь, УчастокПоля
from patterns import СтратегияПрогнозированияУрожая, СтратегияСравненияСНормами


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
            text="Система мониторинга состояния растений",
            font=("Segoe UI", 18, "bold"),
            fg="white",
            bg="#1E3A5F",
        ).pack(pady=(200, 12))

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
        self.frame.after(750, self._завершить)

    def _завершить(self) -> None:
        self.progress.stop()
        self.frame.pack_forget()
        self.on_complete()


class ЭкранАвторизации:
    """UI_Авторизация и UI_Ошибка"""

    def __init__(self, root: tk.Tk, on_success: Callable[[Пользователь], None]) -> None:
        self.root = root
        self.on_success = on_success
        self.frame = tk.Frame(root, bg="#F1F5F9")

        card = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=36, pady=32)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="Авторизация в системе", font=("Segoe UI", 16, "bold"), bg="white", fg="#0F172A").pack(pady=(0, 6))
        tk.Label(card, text="Демо-вход: логин agronom, пароль 1234", font=("Segoe UI", 9), bg="white", fg="#64748B").pack(pady=(0, 16))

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
            messagebox.showerror("Ошибка входа (UI_Ошибка)", "Неверный логин или пароль. Используйте agronom / 1234.")


class ЭкранИнцидентов(БазовоеПредставление, ПредставлениеИнцидентов):
    """<<UI>> Модальное окно UI_Инциденты"""

    def __init__(self, parent: tk.Misc, контроллер: КонтроллерРеагирования, on_resolved: Callable[[], None]) -> None:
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
        win.geometry("480x310")
        win.configure(bg="white")
        win.grab_set()

        tk.Label(
            win,
            text=инцидент.типИнцидента,
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#B91C1C" if инцидент.уровеньКритичности >= 2 else "#B45309",
        ).pack(anchor="w", padx=20, pady=(16, 4))

        tk.Label(win, text=f"Участок: {инцидент.участок} | Время: {инцидент.время}", bg="white", fg="#475569").pack(anchor="w", padx=20)
        tk.Label(win, text=f"Текущий статус: {инцидент.статус}", bg="white", fg="#0F172A").pack(anchor="w", padx=20, pady=(4, 12))

        tk.Label(win, text=инцидент.описание, wraplength=430, justify="left", bg="#F8FAFC", padx=12, pady=12).pack(fill="x", padx=20, pady=6)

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
        self.on_navigate_tab: Optional[Callable[[str], None]] = None
        self.frame: Optional[tk.Frame] = None

        self.notify_tab = "Активные"
        self.view_mode = "Текущая ситуация"

        # Переменные фильтров храним в self, чтобы Tkinter не сбрасывал галочки
        self.crit_filter_var = tk.StringVar(value="Все события")
        self.filter_drought_var = tk.BooleanVar(value=True)
        self.filter_pests_var = tk.BooleanVar(value=True)

    def построить_интерфейс(self, parent: tk.Misc) -> None:
        self.frame = tk.Frame(parent, bg="#F8FAFC")

        # Левая панель: ВИДЫ и ФИЛЬТРЫ
        left = tk.Frame(self.frame, bg="white", width=200, bd=1, relief="solid", padx=12, pady=12)
        left.pack(side="left", fill="y", padx=(12, 6), pady=12)
        left.pack_propagate(False)

        tk.Label(left, text="ВИДЫ (Режимы карты)", font=("Segoe UI", 9, "bold"), fg="#64748B", bg="white").pack(anchor="w", pady=(0, 6))
        self.view_buttons: dict[str, tk.Button] = {}
        for label in ("Текущая ситуация", "Проблемные зоны", "Динамика показателей", "История событий"):
            btn = tk.Button(
                left,
                text=label,
                anchor="w",
                relief="flat",
                padx=8,
                pady=6,
                font=("Segoe UI", 9),
                command=lambda m=label: self._выбрать_вид(m),
            )
            btn.pack(fill="x", pady=2)
            self.view_buttons[label] = btn

        tk.Label(left, text="\nФИЛЬТРЫ УВЕДОМЛЕНИЙ", font=("Segoe UI", 9, "bold"), fg="#64748B", bg="white").pack(anchor="w", pady=(8, 4))
        tk.Label(left, text="Уровень критичности:", font=("Segoe UI", 8), fg="#475569", bg="white").pack(anchor="w")
        crit_cb = ttk.Combobox(
            left,
            textvariable=self.crit_filter_var,
            values=["Все события", "Критически", "Внимание"],
            state="readonly",
        )
        crit_cb.pack(fill="x", pady=(2, 10))
        crit_cb.bind("<<ComboboxSelected>>", lambda _e: self._отрисовать_уведомления())

        tk.Checkbutton(
            left,
            text="Засуха / Влажность",
            variable=self.filter_drought_var,
            bg="white",
            command=self._отрисовать_уведомления,
        ).pack(anchor="w")
        tk.Checkbutton(
            left,
            text="Вредители / Болезни",
            variable=self.filter_pests_var,
            bg="white",
            command=self._отрисовать_уведомления,
        ).pack(anchor="w")

        # Центральная часть: Интерактивная карта + KPI
        center = tk.Frame(self.frame, bg="#F8FAFC")
        center.pack(side="left", fill="both", expand=True, padx=6, pady=12)

        self.map_canvas = tk.Canvas(center, bg="#1E3A5F", height=360, highlightthickness=0)
        self.map_canvas.pack(fill="both", expand=True)

        kpi_frame = tk.Frame(center, bg="#F8FAFC")
        kpi_frame.pack(fill="x", pady=(10, 0))

        self.kpi_labels = {}
        kpis = [
            ("humidity", "Средняя влажность", "—", "#DC2626"),
            ("temp", "Температура грунта", "—", "#16A34A"),
            ("incidents", "Активные инциденты", "—", "#DC2626"),
            ("sensors", "Исправность IoT", "—", "#16A34A"),
        ]
        for key, title, val, color in kpis:
            card = tk.Frame(kpi_frame, bg="white", bd=1, relief="solid", padx=10, pady=10)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(card, text=title, font=("Segoe UI", 9), fg="#64748B", bg="white").pack(anchor="w")
            lbl = tk.Label(card, text=val, font=("Segoe UI", 16, "bold"), fg=color, bg="white")
            lbl.pack(anchor="w", pady=(4, 0))
            self.kpi_labels[key] = lbl

        # Правая панель: Системные уведомления
        right = tk.Frame(self.frame, bg="white", width=300, bd=1, relief="solid", padx=12, pady=12)
        right.pack(side="right", fill="y", padx=(6, 12), pady=12)
        right.pack_propagate(False)

        tk.Label(right, text="Системные уведомления", font=("Segoe UI", 11, "bold"), bg="white").pack(anchor="w")

        tabs = tk.Frame(right, bg="white")
        tabs.pack(fill="x", pady=8)
        self.notify_tab_buttons: dict[str, tk.Button] = {}
        for t in ("Активные", "Решенные", "История"):
            b = tk.Button(
                tabs,
                text=t,
                relief="flat",
                padx=8,
                command=lambda tab=t: self._сменить_вкладку_уведомлений(tab),
            )
            b.pack(side="left", padx=2)
            self.notify_tab_buttons[t] = b

        self.notify_container = tk.Frame(right, bg="white")
        self.notify_container.pack(fill="both", expand=True)

    def _выбрать_вид(self, режим: str) -> None:
        if режим == "Динамика показателей" and self.on_navigate_tab:
            self.on_navigate_tab("Аналитика и прогнозы")
            return
        if режим == "История событий":
            self.notify_tab = "История"
        self.view_mode = режим
        self.обновить()

    def _сменить_вкладку_уведомлений(self, tab: str) -> None:
        self.notify_tab = tab
        self._отрисовать_уведомления()

    def отобразить(self, данные: object = None) -> None:
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        for m, btn in self.view_buttons.items():
            if m == self.view_mode:
                btn.config(bg="#2563EB", fg="white", font=("Segoe UI", 9, "bold"))
            else:
                btn.config(bg="#F8FAFC", fg="#1E293B", font=("Segoe UI", 9))

        участки = self.контроллер.получитьСостояниеПолей()
        self._обновить_kpi(участки)

        показать_участки = участки
        if self.view_mode == "Проблемные зоны":
            показать_участки = [u for u in участки if u.текущаяВлажность <= 50.0]

        self.показатьКартуПолей(показать_участки)
        self._отрисовать_уведомления()

    def _обновить_kpi(self, участки: List[УчастокПоля]) -> None:
        if участки:
            avg_h = sum(u.текущаяВлажность for u in участки) / len(участки)
            avg_t = sum(u.текущаяТемпература for u in участки) / len(участки)
            self.kpi_labels["humidity"].config(
                text=f"{avg_h:.0f} %",
                fg="#16A34A" if avg_h > 50 else ("#D97706" if avg_h >= 30 else "#DC2626"),
            )
            self.kpi_labels["temp"].config(text=f"{avg_t:.1f} °C")

            все_сенсоры = [s for u in участки for s in u.сенсоры]
            if все_сенсоры:
                ok_cnt = sum(1 for s in все_сенсоры if s.статус == "OK")
                pct = ok_cnt * 100 / len(все_сенсоры)
                self.kpi_labels["sensors"].config(text=f"{pct:.0f} %")

    def показатьКартуПолей(self, участки: List[УчастокПоля]) -> None:
        self.map_canvas.delete("all")
        подзаголовок = "Показаны только проблемные сектора (влажность ≤ 50%)" if self.view_mode == "Проблемные зоны" else "Нажмите на участок для просмотра параметров"
        self.map_canvas.create_text(20, 22, anchor="w", text="Интерактивная карта полей", fill="white", font=("Segoe UI", 14, "bold"))
        self.map_canvas.create_text(20, 44, anchor="w", text=подзаголовок, fill="#CBD5E1", font=("Segoe UI", 9))

        if not участки:
            self.map_canvas.create_text(300, 160, text="Нет участков, подходящих под выбранный вид", fill="#CBD5E1", font=("Segoe UI", 11))

        cols = 3
        card_w, card_h, gap_x, gap_y = 185, 115, 20, 16
        for idx, u in enumerate(участки[:6]):
            col = idx % cols
            row = idx // cols
            x0 = 24 + col * (card_w + gap_x)
            y0 = 72 + row * (card_h + gap_y)

            color = "#22C55E" if u.текущаяВлажность > 50 else ("#F59E0B" if u.текущаяВлажность >= 30 else "#EF4444")
            rect = self.map_canvas.create_rectangle(x0, y0, x0 + card_w, y0 + card_h, fill=color, outline="white", width=2)
            t1 = self.map_canvas.create_text(
                x0 + card_w / 2, y0 + 36, text=u.номерСектора, fill="white", font=("Segoe UI", 10, "bold"), width=card_w - 16
            )
            t2 = self.map_canvas.create_text(
                x0 + card_w / 2, y0 + 80,
                text=f"Влажность: {u.текущаяВлажность:.0f}%\nТемп: {u.текущаяТемпература:.1f}°C",
                fill="white", font=("Segoe UI", 9),
            )
            for item_id in (rect, t1, t2):
                self.map_canvas.tag_bind(
                    item_id,
                    "<Button-1>",
                    lambda _e, sec=u: messagebox.showinfo(
                        sec.номерСектора,
                        f"ID: {sec.идУчастка}\nКультура: {sec.культура.название if sec.культура else '-'}\n"
                        f"Почва: {sec.типПочвы} | Площадь: {sec.площадь} га\n"
                        f"Влажность: {sec.текущаяВлажность:.1f}%\nТемпература: {sec.текущаяТемпература:.1f}°C",
                    ),
                )

        # Аккуратная цветная легенда (без чёрно-белых эмодзи)
        leg_y = 328
        self.map_canvas.create_rectangle(24, leg_y, 565, leg_y + 34, fill="white", outline="#CBD5E1")
        self.map_canvas.create_text(38, leg_y + 17, anchor="w", text="Легенда:", font=("Segoe UI", 9, "bold"), fill="#0F172A")

        items = [
            (108, "#22C55E", "Норма (> 50%)"),
            (238, "#F59E0B", "Внимание (30–50%)"),
            (395, "#EF4444", "Критически (< 30%)"),
        ]
        for ix, col, lbl in items:
            self.map_canvas.create_oval(ix, leg_y + 10, ix + 14, leg_y + 24, fill=col, outline="")
            self.map_canvas.create_text(ix + 20, leg_y + 17, anchor="w", text=lbl, font=("Segoe UI", 9), fill="#1E293B")

    def _отрисовать_уведомления(self) -> None:
        for t, btn in self.notify_tab_buttons.items():
            btn.config(bg="#2563EB" if t == self.notify_tab else "#F1F5F9", fg="white" if t == self.notify_tab else "#0F172A")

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

        # Применяем фильтры из левой панели
        crit_mode = self.crit_filter_var.get()
        отфильтровано = []
        for инц in показ:
            if crit_mode == "Критически" and инц.уровеньКритичности < 2:
                continue
            if crit_mode == "Внимание" and инц.уровеньКритичности != 1:
                continue
            is_drought = "влажн" in инц.типИнцидента.lower() or "засух" in инц.типИнцидента.lower()
            is_pest = "вредит" in инц.типИнцидента.lower() or "болез" in инц.типИнцидента.lower()
            if is_drought and not self.filter_drought_var.get():
                continue
            if is_pest and not self.filter_pests_var.get():
                continue
            отфильтровано.append(инц)

        if not отфильтровано:
            tk.Label(self.notify_container, text="Нет событий по выбранным фильтрам", bg="white", fg="#64748B", wraplength=240).pack(pady=24)
            return

        for инц in отфильтровано:
            border = "#EF4444" if инц.уровеньКритичности >= 2 else "#F59E0B"
            bg_col = "#FEF2F2" if инц.уровеньКритичности >= 2 else "#FFFBEB"
            card = tk.Frame(self.notify_container, bg=bg_col, bd=1, relief="solid", padx=8, pady=8)
            card.pack(fill="x", pady=6)
            tk.Label(card, text=f"{инц.типИнцидента} ({инц.время})", font=("Segoe UI", 9, "bold"), fg=border, bg=bg_col).pack(anchor="w")
            tk.Label(card, text=f"{инц.участок} • {инц.статус}", font=("Segoe UI", 8, "bold"), bg=bg_col).pack(anchor="w")
            tk.Label(card, text=инц.описание, wraplength=255, justify="left", font=("Segoe UI", 8), bg=bg_col).pack(anchor="w", pady=(2, 6))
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
    """<<UI>> UI_Аналитика"""

    def __init__(self, parent: tk.Misc, контроллер: КонтроллерАналитики, контроллерМониторинга: КонтроллерМониторинга) -> None:
        super().__init__("UI_Аналитика")
        self.контроллер = контроллер
        self.контроллерМониторинга = контроллерМониторинга
        self.frame: Optional[tk.Frame] = None
        self.sector_var = tk.StringVar()
        self.strategy_var = tk.StringVar(value="Прогноз динамики влажности")
        self.forecast_points: List[float] = []
        self._сектора_map: dict[str, УчастокПоля] = {}

    def построить_интерфейс(self, parent: tk.Misc) -> None:
        self.frame = tk.Frame(parent, bg="#F8FAFC")

        top = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=16, pady=12)
        top.pack(fill="x", padx=16, pady=(12, 8))

        tk.Label(top, text="Аналитика и прогнозирование", font=("Segoe UI", 13, "bold"), bg="white").pack(side="left")

        controls = tk.Frame(top, bg="white")
        controls.pack(side="right")

        tk.Label(controls, text="Участок:", bg="white").pack(side="left", padx=(0, 4))
        self.sector_cb = ttk.Combobox(controls, textvariable=self.sector_var, state="readonly", width=26)
        self.sector_cb.pack(side="left", padx=(0, 12))
        self.sector_cb.bind("<<ComboboxSelected>>", lambda _e: self._при_выборе_участка())

        tk.Label(controls, text="Метод:", bg="white").pack(side="left", padx=(0, 4))
        self.strategy_cb = ttk.Combobox(
            controls,
            textvariable=self.strategy_var,
            values=["Прогноз динамики влажности", "Сравнение с нормами"],
            state="readonly",
            width=26,
        )
        self.strategy_cb.pack(side="left", padx=(0, 12))

        tk.Button(
            controls,
            text="Сформировать прогноз",
            bg="#2563EB",
            fg="white",
            relief="flat",
            padx=14,
            pady=5,
            command=self._сформировать_прогноз,
        ).pack(side="left")

        self.chart_canvas = tk.Canvas(self.frame, bg="white", height=360, bd=1, relief="solid")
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
            justify="left",
        )
        self.forecast_lbl.pack(fill="x", padx=16, pady=(6, 12))

    def _при_выборе_участка(self) -> None:
        self.forecast_points = []
        self.обновить()

    def _текущий_ряд(self) -> tuple[List[ДанныеСенсора], float, float]:
        участок = self._сектора_map.get(self.sector_var.get())
        if участок is None:
            return self.контроллер.анализироватьПоказатели(), 35.0, 70.0

        культура = участок.культура.название if участок.культура else "Пшеница озимая"
        нормы = self.контроллер.репозиторийНорм.получитьНормы(культура)
        мин_н = нормы[0].минЗначение if нормы else 35.0
        макс_н = нормы[0].максЗначение if нормы else 70.0

        текущая = участок.текущаяВлажность
        база = [текущая + 12, текущая + 9, текущая + 6, текущая + 3, текущая]
        данные = [ДанныеСенсора(f"P-{i}", i, round(max(5.0, min(95.0, v)), 1)) for i, v in enumerate(база)]
        return данные, мин_н, макс_н

    def _сформировать_прогноз(self) -> None:
        данные, мин_н, макс_н = self._текущий_ряд()
        if self.strategy_var.get() == "Сравнение с нормами":
            страт = СтратегияСравненияСНормами(мин_н, макс_н)
            self.контроллер.стратегия = страт
            self.forecast_points = []
        else:
            страт = СтратегияПрогнозированияУрожая(мин_н)
            self.контроллер.стратегия = страт
            self.forecast_points = страт.прогнозировать_значения(данные, шаги=2)

        текст = self.контроллер.формироватьПрогноз(данные)
        self.показатьГрафики(данные)
        self.показатьПрогноз(текст)

    def отобразить(self, данные: object = None) -> None:
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        участки = self.контроллерМониторинга.получитьСостояниеПолей()
        self._сектора_map = {f"{u.идУчастка}: {u.номерСектора}": u for u in участки}
        keys = list(self._сектора_map.keys())
        self.sector_cb["values"] = keys
        if keys and self.sector_var.get() not in self._сектора_map:
            self.sector_var.set(keys[0])
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        ряд, мин_н, _ = self._текущий_ряд()
        self.контроллер.стратегия = СтратегияСравненияСНормами(мин_н)
        self.показатьГрафики(ряд)
        self.показатьПрогноз(self.контроллер.формироватьПрогноз(ряд) + "\nНажмите «Сформировать прогноз» для расчёта тренда на +24ч и +48ч.")

    def показатьГрафики(self, история: List[object]) -> None:
        self.chart_canvas.delete("all")
        _, мин_н, макс_н = self._текущий_ряд()

        self.chart_canvas.create_text(
            24, 20, anchor="w",
            text=f"Динамика влажности почвы (%) — {self.sector_var.get()}",
            font=("Segoe UI", 11, "bold"), fill="#0F172A",
        )

        x_left, x_right = 70, 920
        y_top, y_bottom = 55, 300
        h = y_bottom - y_top

        def val_to_y(v: float) -> float:
            return y_bottom - (max(0.0, min(100.0, v)) / 100.0) * h

        # Зелёный коридор агрономической нормы
        y_max_n = val_to_y(макс_н)
        y_min_n = val_to_y(мин_н)
        self.chart_canvas.create_rectangle(x_left, y_max_n, x_right, y_min_n, fill="#DCFCE7", outline="")
        self.chart_canvas.create_text(x_right + 10, (y_max_n + y_min_n) / 2, anchor="w", text=f"Коридор нормы\n({мин_н:.0f}%–{макс_н:.0f}%)", fill="#15803D", font=("Segoe UI", 8))

        # Сетка и ось Y
        for pct in (0, 25, 50, 75, 100):
            yy = val_to_y(pct)
            self.chart_canvas.create_line(x_left, yy, x_right, yy, fill="#E2E8F0")
            self.chart_canvas.create_text(x_left - 10, yy, anchor="e", text=f"{pct}%", fill="#64748B", font=("Segoe UI", 8))

        self.chart_canvas.create_line(x_left, y_top, x_left, y_bottom, fill="#64748B")
        self.chart_canvas.create_line(x_left, y_bottom, x_right, y_bottom, fill="#64748B")

        values = [float(getattr(d, "значение", 40.0)) for d in история]
        labels = ["День -4", "День -3", "День -2", "Вчера", "Сегодня", "+24ч (прогноз)", "+48ч (прогноз)"]
        step = 120

        pts = []
        for idx, val in enumerate(values):
            x = x_left + 40 + idx * step
            y = val_to_y(val)
            pts.extend([x, y])
            self.chart_canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#2563EB", outline="white", width=1)
            self.chart_canvas.create_text(x, y - 14, text=f"{val:.0f}%", font=("Segoe UI", 9, "bold"), fill="#1E3A8A")
            self.chart_canvas.create_text(x, y_bottom + 16, text=labels[idx], font=("Segoe UI", 8), fill="#475569")

        if len(pts) >= 4:
            self.chart_canvas.create_line(*pts, fill="#2563EB", width=2.5)

        # Линия прогноза
        if self.forecast_points and pts:
            f_pts = [pts[-2], pts[-1]]
            for f_idx, val in enumerate(self.forecast_points):
                idx = len(values) + f_idx
                x = x_left + 40 + idx * step
                y = val_to_y(val)
                f_pts.extend([x, y])
                self.chart_canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#9333EA", outline="white", width=1)
                self.chart_canvas.create_text(x, y - 14, text=f"{val:.0f}%", font=("Segoe UI", 9, "bold"), fill="#7E22CE")
                self.chart_canvas.create_text(x, y_bottom + 16, text=labels[idx], font=("Segoe UI", 8, "bold"), fill="#7E22CE")
            self.chart_canvas.create_line(*f_pts, fill="#9333EA", width=2.5, dash=(6, 4))

    def показатьПрогноз(self, прогноз: object) -> None:
        self.forecast_lbl.config(text=str(прогноз))


class ЭкранУгодий(БазовоеПредставление, ПредставлениеУгодий):
    """<<UI>> UI_Угодья"""

    def __init__(self, parent: tk.Misc, контроллер: КонтроллерУгодий) -> None:
        super().__init__("UI_Угодья")
        self.контроллер = контроллер
        self.frame: Optional[tk.Frame] = None
        self.selected_sector: Optional[УчастокПоля] = None
        self._row_to_sector: dict[str, УчастокПоля] = {}

        self.name_var = tk.StringVar()
        self.crop_var = tk.StringVar(value="Пшеница озимая")
        self.soil_var = tk.StringVar(value="Чернозем")
        self.area_var = tk.StringVar()
        self.min_var = tk.StringVar(value="35")
        self.max_var = tk.StringVar(value="70")

    def построить_интерфейс(self, parent: tk.Misc) -> None:
        self.frame = tk.Frame(parent, bg="#F8FAFC")

        # Левая таблица
        left = tk.Frame(self.frame, bg="white", bd=1, relief="solid", padx=16, pady=16)
        left.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=12)

        hdr = tk.Frame(left, bg="white")
        hdr.pack(fill="x", pady=(0, 10))
        tk.Label(hdr, text="Реестр участков и полей (выберите строку для настройки)", font=("Segoe UI", 11, "bold"), bg="white").pack(side="left")
        tk.Button(hdr, text="+ Добавить поле", bg="#EFF6FF", fg="#2563EB", relief="flat", padx=10, pady=4, command=self.открытьФормуРегистрации).pack(side="right")

        cols = ("id", "name", "crop", "area", "sensors", "status")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", height=14)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Название участка")
        self.tree.heading("crop", text="Культура")
        self.tree.heading("area", text="Площадь")
        self.tree.heading("sensors", text="Датчиков")
        self.tree.heading("status", text="Статус сети")
        self.tree.column("id", width=75)
        self.tree.column("name", width=185)
        self.tree.column("crop", width=130)
        self.tree.column("area", width=75)
        self.tree.column("sensors", width=75)
        self.tree.column("status", width=95)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._при_выборе_строки)

        # Правая панель конфигурации
        right = tk.Frame(self.frame, bg="white", width=350, bd=1, relief="solid", padx=16, pady=14)
        right.pack(side="right", fill="y", padx=(8, 16), pady=12)
        right.pack_propagate(False)

        self.cfg_title = tk.Label(right, text="Конфигурация участка", font=("Segoe UI", 12, "bold"), bg="white")
        self.cfg_title.pack(anchor="w", pady=(0, 10))

        tk.Label(right, text="Название участка:", bg="white").pack(anchor="w")
        tk.Entry(right, textvariable=self.name_var).pack(fill="x", pady=(2, 8))

        row1 = tk.Frame(right, bg="white")
        row1.pack(fill="x", pady=(0, 8))
        col_a = tk.Frame(row1, bg="white")
        col_a.pack(side="left", fill="x", expand=True, padx=(0, 4))
        tk.Label(col_a, text="Культура:", bg="white").pack(anchor="w")
        ttk.Combobox(col_a, textvariable=self.crop_var, values=["Пшеница озимая", "Кукуруза", "Томаты"], state="readonly").pack(fill="x")

        col_b = tk.Frame(row1, bg="white")
        col_b.pack(side="left", fill="x", expand=True, padx=(4, 0))
        tk.Label(col_b, text="Тип почвы:", bg="white").pack(anchor="w")
        ttk.Combobox(col_b, textvariable=self.soil_var, values=["Чернозем", "Суглинок", "Грунт тепличный", "Песчаный"], state="readonly").pack(fill="x")

        tk.Label(right, text="Площадь (га):", bg="white").pack(anchor="w")
        tk.Entry(right, textvariable=self.area_var).pack(fill="x", pady=(2, 10))

        tk.Label(right, text="Агрономические нормы (триггеры тревог)", font=("Segoe UI", 9, "bold"), fg="#475569", bg="white").pack(anchor="w", pady=(2, 4))
        row2 = tk.Frame(right, bg="white")
        row2.pack(fill="x", pady=(0, 10))
        c1 = tk.Frame(row2, bg="white")
        c1.pack(side="left", fill="x", expand=True, padx=(0, 4))
        tk.Label(c1, text="Мин. влажность (%):", bg="white").pack(anchor="w")
        tk.Entry(c1, textvariable=self.min_var).pack(fill="x")
        c2 = tk.Frame(row2, bg="white")
        c2.pack(side="left", fill="x", expand=True, padx=(4, 0))
        tk.Label(c2, text="Макс. влажность (%):", bg="white").pack(anchor="w")
        tk.Entry(c2, textvariable=self.max_var).pack(fill="x")

        tk.Label(right, text="Привязанное оборудование (IoT):", font=("Segoe UI", 9, "bold"), fg="#475569", bg="white").pack(anchor="w", pady=(4, 4))
        self.sensors_box = tk.Listbox(right, height=4, bg="#F8FAFC", relief="solid", bd=1)
        self.sensors_box.pack(fill="x", pady=(0, 6))

        tk.Button(right, text="+ Зарегистрировать новый датчик", bg="#EFF6FF", fg="#2563EB", relief="flat", command=self._добавить_датчик_диалог).pack(fill="x", pady=(0, 10))
        tk.Button(right, text="Сохранить конфигурацию", bg="#2563EB", fg="white", relief="flat", pady=8, command=self.показатьНастройкиНорм).pack(fill="x")

    def _при_выборе_строки(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        участок = self._row_to_sector.get(sel[0])
        if участок:
            self._загрузить_в_форму(участок)

    def _загрузить_в_форму(self, участок: УчастокПоля) -> None:
        self.selected_sector = участок
        self.cfg_title.config(text=f"Конфигурация участка {участок.идУчастка}")
        self.name_var.set(участок.номерСектора)
        crop = участок.культура.название if участок.культура else "Пшеница озимая"
        self.crop_var.set(crop)
        self.soil_var.set(участок.типПочвы)
        self.area_var.set(str(участок.площадь))

        нормы = self.контроллер.репозиторийНорм.получитьНормы(crop)
        if нормы:
            self.min_var.set(str(int(нормы[0].минЗначение)))
            self.max_var.set(str(int(нормы[0].максЗначение)))

        self.sensors_box.delete(0, "end")
        for s in участок.сенсоры:
            self.sensors_box.insert("end", f"{s.идСенсора} ({s.типСенсора}) — {s.статус}")

    def отобразить(self, данные: object = None) -> None:
        if self.frame:
            self.frame.pack(fill="both", expand=True)
        self.обновить()

    def обновить(self, данные: object = None) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._row_to_sector.clear()

        участки = self.контроллер.репозиторийУгодий.получитьУчастки()
        selected_row = None
        for u in участки:
            crop_name = u.культура.название if u.культура else "-"
            status = "Обрыв связи" if any(s.статус != "OK" for s in u.сенсоры) else "Онлайн"
            row_id = self.tree.insert("", "end", values=(u.идУчастка, u.номерСектора, crop_name, f"{u.площадь} га", len(u.сенсоры), status))
            self._row_to_sector[row_id] = u
            if self.selected_sector and self.selected_sector.идУчастка == u.идУчастка:
                selected_row = row_id

        if not selected_row and участки:
            first_row = self.tree.get_children()[0]
            self.tree.selection_set(first_row)
            self._загрузить_в_форму(участки[0])
        elif selected_row:
            self.tree.selection_set(selected_row)
            if self.selected_sector:
                self._загрузить_в_форму(self.selected_sector)

    def открытьФормуРегистрации(self) -> None:
        win = tk.Toplevel(self.frame)
        win.title("Добавить новое поле")
        win.geometry("360x320")
        win.configure(bg="white")
        win.grab_set()

        n_var = tk.StringVar(value=f"Восточный участок {len(self.контроллер.репозиторийУгодий.получитьУчастки()) + 1}")
        c_var = tk.StringVar(value="Пшеница озимая")
        s_var = tk.StringVar(value="Чернозем")
        a_var = tk.StringVar(value="60")
        h_var = tk.StringVar(value="58")

        for lbl, var in [("Название поля/сектора:", n_var), ("Площадь (га):", a_var), ("Начальная влажность (%):", h_var)]:
            tk.Label(win, text=lbl, bg="white").pack(anchor="w", padx=18, pady=(8, 0))
            tk.Entry(win, textvariable=var).pack(fill="x", padx=18)

        tk.Label(win, text="Культура:", bg="white").pack(anchor="w", padx=18, pady=(8, 0))
        ttk.Combobox(win, textvariable=c_var, values=["Пшеница озимая", "Кукуруза", "Томаты"], state="readonly").pack(fill="x", padx=18)

        tk.Label(win, text="Тип почвы:", bg="white").pack(anchor="w", padx=18, pady=(8, 0))
        ttk.Combobox(win, textvariable=s_var, values=["Чернозем", "Суглинок", "Грунт тепличный"], state="readonly").pack(fill="x", padx=18)

        def создать() -> None:
            try:
                area = float(a_var.get())
                hum = float(h_var.get())
            except ValueError:
                messagebox.showerror("Ошибка", "Площадь и влажность должны быть числами.")
                return
            поле = self.контроллер.зарегистрироватьПоле(n_var.get().strip(), area, c_var.get(), s_var.get(), hum)
            self.selected_sector = поле.участки[0]
            self.обновить()
            win.destroy()

        tk.Button(win, text="Создать поле", bg="#2563EB", fg="white", relief="flat", pady=7, command=создать).pack(fill="x", padx=18, pady=16)

    def _добавить_датчик_диалог(self) -> None:
        if not self.selected_sector:
            return
        win = tk.Toplevel(self.frame)
        win.title("Регистрация IoT-датчика")
        win.geometry("320x200")
        win.configure(bg="white")
        win.grab_set()

        t_var = tk.StringVar(value="Влажность")
        sn_var = tk.StringVar(value="SN-2099")

        tk.Label(win, text="Тип датчика:", bg="white").pack(anchor="w", padx=18, pady=(14, 2))
        ttk.Combobox(win, textvariable=t_var, values=["Влажность", "Температура", "Кислотность"], state="readonly").pack(fill="x", padx=18)

        tk.Label(win, text="Серийный номер:", bg="white").pack(anchor="w", padx=18, pady=(10, 2))
        tk.Entry(win, textvariable=sn_var).pack(fill="x", padx=18)

        def добавить() -> None:
            assert self.selected_sector is not None
            self.контроллер.добавитьДатчик(self.selected_sector, t_var.get(), sn_var.get().strip())
            self.обновить()
            win.destroy()

        tk.Button(win, text="Привязать к участку", bg="#2563EB", fg="white", relief="flat", pady=6, command=добавить).pack(fill="x", padx=18, pady=18)

    def показатьНастройкиНорм(self) -> None:
        if not self.selected_sector:
            return
        try:
            area = float(self.area_var.get())
            мин = float(self.min_var.get())
            макс = float(self.max_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Площадь и нормы должны быть числами.")
            return

        self.контроллер.обновитьУчасток(
            self.selected_sector,
            self.name_var.get().strip(),
            self.crop_var.get(),
            self.soil_var.get(),
            area,
        )
        self.контроллер.задатьНормы(self.crop_var.get(), мин, макс)
        self.обновить()
        messagebox.showinfo("Сохранено", f"Конфигурация участка {self.selected_sector.идУчастка} и нормы для «{self.crop_var.get()}» сохранены.")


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
        экранМониторинга.on_navigate_tab = self.переключить_экран

        # Верхняя панель
        header = tk.Frame(self.frame, bg="white", height=52, bd=1, relief="solid", padx=16)
        header.pack(fill="x")
        tk.Label(header, text="Система мониторинга состояния растений", font=("Segoe UI", 12, "bold"), bg="white").pack(side="left", pady=10)

        right_hdr = tk.Frame(header, bg="white")
        right_hdr.pack(side="right", pady=10)
        self.user_lbl = tk.Label(right_hdr, text="", bg="white", fg="#334155")
        self.user_lbl.pack(side="left", padx=(0, 12))
        tk.Button(right_hdr, text="[Выйти]", fg="#DC2626", bg="white", relief="flat", cursor="hand2", command=self._выход).pack(side="left")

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
                cursor="hand2",
                command=lambda n=name: self.переключить_экран(n),
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_buttons[name] = btn

        self.content = tk.Frame(self.frame, bg="#F8FAFC")
        self.content.pack(fill="both", expand=True)

        for scr in self.экраны.values():
            scr.построить_интерфейс(self.content)

    def показать(self, user: Пользователь) -> None:
        self.user_lbl.config(text=f"• Подключено | {user.ФИО} ({user.роль})")
        self.frame.pack(fill="both", expand=True)
        self.переключить_экран("Мониторинг угодий")

    def переключить_экран(self, имя: str) -> None:
        for name, scr in self.экраны.items():
            if scr.frame:
                scr.frame.pack_forget()
            self.tab_buttons[name].config(fg="#64748B")
        self.tab_buttons[имя].config(fg="#2563EB")
        self.экраны[имя].отобразить()

    def _выход(self) -> None:
        if messagebox.askyesno("Выход (UI_Выход)", "Завершить сессию авторизации и закрыть приложение?"):
            self.frame.pack_forget()
            self.on_logout()