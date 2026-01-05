from utilities import UtilitieUI
import curses

class MenuScreen:
    def __init__(self,
                 stdscr,
                 items,
                 art=None,
                 ):
        self.stdscr = stdscr
        self.utility = UtilitieUI(stdscr)
        self.items = items
        self.art = art
        self.selected_idx = 0
        self.music = True

    def draw(self):
        self.stdscr.clear()
        self.stdscr.border()

        # 1. Рисуем в главном меню арт
        self.utility.lstdrw(
            self.art,
            position="midscr",
            y=3,
            shadow=True,
            )
        
        # 2. Рисуем элементы меню
        self.utility.lstdrw(
            self.items,
            position="miditms",
            indent=2,
            y=4+len(self.art)+2,
            selected_idx=self.selected_idx,
        )

        status = [
            "Фоновая музыка: ВКЛЮЧЕНА",
            "Фоновая музыка: ВЫКЛЮЧЕНА"
            ]
        music_status = status[0] if self.music else status[1]
        self.utility.lstdrw(
            music_status,
            position="custom",
            y=0,
            x=(self.utility.width - len(music_status)) // 2
            )
        self.stdscr.refresh()
