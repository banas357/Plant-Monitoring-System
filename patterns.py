from abc import ABC, abstractmethod
from typing import List


class IКоманда(ABC):
    @abstractmethod
    def выполнить(self) -> None:
        pass

    @abstractmethod
    def отменить(self) -> None:
        pass


class КомандаНазначенияПолива(IКоманда):
    def __init__(self, идУчастка: str = "") -> None:
        self.идУчастка = идУчастка
        self.выполнена = False

    def выполнить(self) -> None:
        self.выполнена = True

    def отменить(self) -> None:
        self.выполнена = False


class КомандаРегистрацииИнцидента(IКоманда):
    def __init__(self, описание: str = "") -> None:
        self.описание = описание
        self.зарегистрирован = False

    def выполнить(self) -> None:
        self.зарегистрирован = True

    def отменить(self) -> None:
        self.зарегистрирован = False


class КомандаСбораТелеметрии(IКоманда):
    def __init__(self) -> None:
        self.последнийОпрос = False

    def выполнить(self) -> None:
        self.последнийОпрос = True

    def отменить(self) -> None:
        self.последнийОпрос = False


class IСтратегияАнализа(ABC):
    @abstractmethod
    def анализировать(self, данные: List[object]) -> str:
        pass


class СтратегияСравненияСНормами(IСтратегияАнализа):
    def анализировать(self, данные: List[object]) -> str:
        return "Показатели проанализированы методом сравнения с агрономическими нормами."


class СтратегияПрогнозированияУрожая(IСтратегияАнализа):
    def анализировать(self, данные: List[object]) -> str:
        return "Сформирован аналитический прогноз динамики показателей."