import curses

class ScrollingTextWidget:
    """
    Виджет для отображения прокручиваемого текста в окне curses.
    Позволяет:
    - добавлять строки;
    - скроллить вверх/вниз;
    - ограничивать буфер;
    - задавать размер окна отображения.
    """

    def __init__(self, window, max_buffer_lines=200, max_visible_lines=None):
        """
        :param window: объект окна curses (например, stdscr или под-окно)
        :param max_buffer_lines: макс. число строк в буфере (старая удаляется при переполнении)
        :param max_visible_lines: макс. строк, видимых сразу (если None — по высоте окна)
        """
        self.window = window
        self.max_buffer_lines = max_buffer_lines
        self.max_visible_lines = max_visible_lines

        self.lines = []      # Все строки текста
        self.offset = 0      # Смещение для скролла (индекс первой видимой строки)

        # Обновляем размеры
        self._update_dimensions()

    def _update_dimensions(self):
        """Обновляет размеры окна и видимой области"""
        h, w = self.window.getmaxyx()
        self.height = h
        self.width = w

        if self.max_visible_lines is None:
            self.visible_height = h - 2  # -2: граница сверху и снизу
        else:
            self.visible_height = min(self.max_visible_lines, h - 2)

    def add_line(self, text):
        """Добавляет строку. Обрезает по ширине окна."""
        trimmed = text[:self.width - 4]  # -4: запас на границы и отступы
        self.lines.append(trimmed)

        # Если буфер переполнен — удаляем самую старую строку
        if len(self.lines) > self.max_buffer_lines:
            self.lines.pop(0)
            # Корректируем offset, если он указывал на удалённую строку
            if self.offset > 0:
                self.offset -= 1

    def scroll_up(self):
        """Скроллить вверх на одну строку"""
        if self.offset > 0:
            self.offset -= 1

    def scroll_down(self):
        """Скроллить вниз на одну строку"""
        max_offset = len(self.lines) - self.visible_height
        if self.offset < max_offset:
            self.offset += 1

    def draw(self):
        """Отрисовывает видимую часть текста в окне"""
        self._update_dimensions()
        self.window.clear()

        # Рисуем рамку
        self.window.box()

        # Определяем видимые строки
        visible_lines = self.lines[self.offset:self.offset + self.visible_height]

        for i, line in enumerate(visible_lines):
            y = i + 1  # +1: отступ от верхней границы
            x = 2        # +2: отступ от левой границы
            try:
                self.window.addstr(y, x, line)
            except curses.error:
                # Игнорируем выход за границы окна
                pass

        self.window.refresh()