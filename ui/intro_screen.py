from ASCIIelements import INTRO
from utilities import ScrollingTextWidget
import curses
import time

class Intro:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = self.stdscr.getmaxyx()
        self.start_time = time.time()

        # Создание под-окна и виджета
        win_height = self.height - 8
        win_width = self.width - 4
        win_y = (self.height - win_height) // 2
        win_x = (self.width - win_width) // 2
        self.win = curses.newwin(win_height, win_width, win_y, win_x)

        self.scrollutil = ScrollingTextWidget(
            window=self.win,
            max_buffer_lines=500,
            max_visible_lines=win_height - 2
        )
        self._load_intro_text()

    def _load_intro_text(self):
        for line in INTRO:
            if isinstance(line, str):
                self.scrollutil.add_line(line.strip())
        # Явно переходим к началу текста
        self.scrollutil.offset = 0

    def draw(self):
        """Только отрисовывает себя (без обработки ввода)"""
        self.win.clear()
        self.win.box()

        self.scrollutil.draw()

        # Рисуем подсказку (как раньше)
        elapsed = time.time() - self.start_time
        if elapsed >= 10.0:
            hint = "Нажмите Enter, чтобы продолжить"
            y = self.win.getmaxyx()[0] - 1
            x = (self.win.getmaxyx()[1] - len(hint)) // 2
            self.win.addstr(y, x, hint, curses.A_REVERSE)
        else:
            timer_str = f"Нажмите Enter, чтобы продолжить"
            y = self.win.getmaxyx()[0] - 1
            x = (self.win.getmaxyx()[1] - len(timer_str)) // 2
            self.win.addstr(y, x, timer_str, curses.A_DIM)


        self.win.refresh()
