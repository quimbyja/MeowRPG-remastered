import curses

class UtilitieUI:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = self.stdscr.getmaxyx()

    def lstdrw(self, arr, window=None, shadow=False,
               indent=1, position=None,
               y=None, x=None, selected_idx=None,
               default_attr=curses.A_NORMAL,
               
               ):
        """
        Docstring для lstdrw
        Параметры:
        - arr: список строк для отрисовки
        - window: окно curses (если None — рисуем в stdscr)
        - shadow: отрисовка тени изображения с отступом +1 по x y
        - indent: вертикальный отступ между строками
        - position: "midscr" (по центру экрана) или "custom" (используем y/x)
        - y, x: начальные координаты (если position=="custom")
        - selected_idx: индекс строки, которую нужно выделить (A_REVERSE)
        - default_attr: базовый атрибут для всех строк (по умолчанию A_NORMAL)
        """
        # Выбираем окно для отрисовки
        target = window if window else self.stdscr
        if target is window:
            position = "miditms"
            win_height, win_width = window.getmaxyx()


        # Вычисляем начальные координаты
        if position == "midscr":
            max_len_line = max(len(line) for line in arr)
            start_x = (self.width - 2 - max_len_line) // 2 if x is None else x
            start_y = (self.height - len(arr)) // 2 if y is None else y
        elif position == "custom":
            start_x = x if x is not None else 0
            start_y = y if y is not None else 0
        elif position == "miditms":
            start_y = y if y is not None else 0
            start_x = None
        else:
            raise ValueError("Wrong value!")
        
        # Отрисовка строк
        for idx, line in enumerate(arr):
            y_pos = start_y + idx * indent
            if position == "miditms":
                x_pos = (self.width - len(line)) // 2
                if target is window:
                    x_pos = (win_width - len(line)) // 2
                if x is not None:
                    x_pos += x
            
            else:
                x_pos = start_x

            # Проверка границ
            if y_pos >= self.height - 1 or x_pos >= self.width - 1:
                continue

            # Определяем атрибут для строки
            attr = default_attr
            if selected_idx is not None and idx == selected_idx:
                attr = curses.A_REVERSE

            # Отрисовка
            try:
                if isinstance(arr, str):
                    self.stdscr.addstr(y, x, arr)
                else:
                    target.addstr(y_pos, x_pos, line, attr)
                    if shadow:
                        target.addstr(y_pos + 1, x_pos + 2, line, curses.A_DIM)
            except curses.error:
                pass  # Игнорируем ошибки выхода за границы

        return start_y, start_x
