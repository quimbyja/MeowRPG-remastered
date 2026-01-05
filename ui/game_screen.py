from ASCIIelements import CHARACTER_ICON
from utilities import UtilitieUI
from gameplay.dialogues import DIALOGUES
import curses


class GameScreen:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.utility = UtilitieUI(stdscr)
        
        # Состояние игрока (только для отображения)
        self.player = {
            "name": None,
            "breed": None,
            "class": None
        }
        
        # Текущий диалог (устанавливается извне)
        self.current_dialogue = None
        
        # Буфер ввода имени
        self.input_buffer = ""
        
        # Индекс выбранного варианта диалога
        self.selected_option_idx = 0
        
        # Размеры экрана
        self.width = 0
        self.height = 0

    def _wrap_text(self, text, width):
        """Переносит текст по словам в заданную ширину."""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line + " " + word) <= width:
                current_line += " " + word if current_line else word
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        return lines

    def draw(self):
        self.stdscr.clear()
        h, w = self.stdscr.getmaxyx()

        # Сохраняем актуальные размеры
        self.height = h
        self.width = w

        # 1. Позиции элементов
        icon_y = h - len(CHARACTER_ICON) - 1
        icon_x = 2

        text_y = 1
        text_x = 2
        text_width = w - 4

        line_y = icon_y - 1
        options_y = line_y + 2
        options_x = icon_x + len(CHARACTER_ICON[0]) + 4
        options_width = w - options_x - 2
        input_y = options_y + 6
        input_x = text_x

        # 2. Текст диалога (сверху)
        if (self.current_dialogue and
                DIALOGUES.get(self.current_dialogue) and
                "text" in DIALOGUES[self.current_dialogue]):
            text = DIALOGUES[self.current_dialogue]["text"]
            lines = self._wrap_text(text, text_width)
            for i, line in enumerate(lines):
                if text_y + i < h - 1:
                    self.stdscr.addstr(text_y + i, text_x, line)


        # 3. Горизонтальная линия над иконкой
        if line_y >= 0:
            line = "_" * (w - 2)
            self.stdscr.addstr(line_y, 1, line)


        # 4. Иконка персонажа
        self.utility.lstdrw(
            CHARACTER_ICON,
            position="custom",
            y=icon_y,
            x=icon_x,
        )

        # 5. Варианты ответов (если есть)
        if (self.current_dialogue and
                DIALOGUES.get(self.current_dialogue) and
                "options" in DIALOGUES[self.current_dialogue]):
            options = DIALOGUES[self.current_dialogue]["options"]
            for idx, opt in enumerate(options):
                line = f"{idx + 1}. {opt['text']}"
                wrapped = self._wrap_text(line, options_width)
                for j, part in enumerate(wrapped):
                    y = options_y + idx * 1 + j
                    if y < h - 1:
                        # Выделяем выбранный вариант жирным
                        if idx == self.selected_option_idx:
                            self.stdscr.addstr(y, options_x, part, curses.A_REVERSE)
                        else:
                            self.stdscr.addstr(y, options_x, part)


        # 6. Поле ввода имени (только для queen_name_request)
        if self.current_dialogue == "queen_name_request":
            input_y = line_y - 2
            input_x = text_x
            prompt = "Я «"
            input_line = prompt + self.input_buffer + "_"
            max_input_width = text_width

            if len(input_line) > max_input_width:
                input_line = input_line[:max_input_width]

            if input_y >= 1:
                self.stdscr.addstr(input_y, input_x, input_line.ljust(max_input_width))
                self.stdscr.refresh()  # ← ОБЯЗАТЕЛЬНО добавить!
            else:
                print(f"Ошибка: input_y={input_y} (слишком мало)")

        # 7. Обновление экрана
        self.stdscr.refresh()