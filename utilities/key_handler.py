import curses

class KeyHandler:
    def keyact(self, key: int, actions: list) -> bool:
        """
        Обрабатывает нажатие клавиши по списку правил.

        Параметры:
        - key: код нажатой клавиши (int, например, curses.KEY_UP)
        - actions: список кортежей [(клавиша, функция, *аргументы), ...]

        Возвращает:
        - True, если действие найдено и выполнено
        - False, если клавиша не обработана
        """
        for key_code, func, *args in actions:
            if key == key_code:
                func(*args)
                return True
        return False

    def get_menu_actions(self, on_select, on_confirm, on_cancel, current_idx: int, max_idx: int):
        """
        Возвращает список действий для меню.

        Параметры:
        - on_select: функция(idx) — вызов при изменении выделения
        - on_confirm: функция() — вызов при подтверждении (Enter)
        - on_cancel: функция() — вызов при отмене (Esc)
        - current_idx: текущий выделенный пункт (0..N)
        - max_idx: максимальный индекс пункта (N)

        Возвращает: список кортежей (клавиша, функция, аргументы)
        """
        return [
            (curses.KEY_UP,    lambda: on_select(max(0, current_idx - 1))),
            (curses.KEY_DOWN,  lambda: on_select(min(max_idx, current_idx + 1))),
            (10,             on_confirm),  # Enter
            (27,             on_cancel),  # Esc
            (ord('q'),       on_cancel),
            (ord('Q'),       on_cancel),
        ]