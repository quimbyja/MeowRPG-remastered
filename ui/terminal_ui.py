from ASCIIelements import (PAUSE_ART,
                           PAUSE_ITEMS,
                           LAUNCH_ART,
                           MENU_ART,
                           MENU_ITEMS,)
from ui.menu_screen import MenuScreen
from ui.game_screen import GameScreen
from ui.intro_screen import Intro
from utilities import UtilitieUI
import curses

class TerminalUI:
    def __init__(self, stdscr, game_state):
        self.stdscr = stdscr
        self.game_state = game_state
        self.launch_screen = LaunchScreen(stdscr)
        self.menu_screen = MenuScreen(stdscr, MENU_ITEMS, MENU_ART)
        self.intro = Intro(stdscr)
        self.game_screen = GameScreen(stdscr)
        self.pause_window = MenuScreen(stdscr, PAUSE_ITEMS, PAUSE_ART)
        self.confirmation_window = ConfirmationWindow(stdscr)
        self.stdscr.keypad(True)

    def draw(self):
        current_state = self.game_state.state
        if current_state == "launch":
            self.launch_screen.draw()
        elif current_state == "menu":
            self.menu_screen.draw()
        elif current_state == "intro":
            self.intro.draw()
        elif current_state == "game":
            self.game_screen.draw()
        elif current_state == "pause":
            self.pause_window.draw()
        else:
            self.stdscr.clear()
            self.stdscr.addstr(0, 0, "Неизвестное состояние")
        self.stdscr.refresh()


class LaunchScreen:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.utility = UtilitieUI(stdscr)

    def draw(self):
        self.stdscr.clear()
        self.stdscr.border()

        # Рисуем экран заставки
        self.utility.lstdrw(
            LAUNCH_ART,
            window=None,
            position="midscr",
            shadow=True,
            indent=1
        )

        self.stdscr.refresh()


class ConfirmationWindow:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.utility = UtilitieUI(stdscr)

    def show(self, question="Вы уверены?",
             height=6, width=40):
        start_y = (self.utility.height - height) // 2
        start_x = (self.utility.width - width) // 2
        confirmation_window = curses.newwin(
            height, width,
            start_y, start_x,
        )

        confirmation_window.box()

        self.utility.lstdrw(
            [question, "[Y/N]"],
            window=confirmation_window,
            y=1,
            indent=2
        )
        confirmation_window.refresh()
        return confirmation_window
    
    def handle_input(self, window):
        """Обрабатывает ввод. Возвращает True/False."""
        while True:
            key = self.stdscr.getch()
            if key in [ord('y'), ord('Y'), 10]:  # Enter
                window.clear()
                window.refresh()
                return True
            elif key in [ord('n'), ord('N'), 27]:  # Esc
                window.clear()
                window.refresh()
                return False
