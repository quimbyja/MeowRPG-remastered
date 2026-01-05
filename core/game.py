from .game_state import GameState
from ui.terminal_ui import TerminalUI
from utilities import KeyHandler
from gameplay.dialogues import DIALOGUES, COMPLETED_DIALOGUES
import curses
import time



class Game:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.statemng = GameState()
        self.ui = TerminalUI(stdscr, self.statemng)
        self.stdscr.keypad(True)
        self.dialogue_active = False
        # Явная инициализация индекса выбора
        if hasattr(self.ui.game_screen, 'selected_option_idx'):
            self.ui.game_screen.selected_option_idx = 0
        self.input_buffer = ""

    def run(self):
        curses.curs_set(0)

        # Старт игры
        self.statemng.set_state("launch")
        self.ui.draw()
        time.sleep(2.5)
        self.statemng.set_state("menu")

        while True:
            self.ui.draw()
            key = self.stdscr.getch()
            current_state = self.statemng.state

            # Обработка меню
            if current_state == "menu":
                handler = KeyHandler()

                def on_select(new_idx):
                    self.ui.menu_screen.selected_idx = new_idx
                    self.ui.draw()

                def on_confirm():
                    self._confirm_menu_selection()

                def on_cancel():
                    pass

                actions = handler.get_menu_actions(
                    on_select=on_select,
                    on_confirm=on_confirm,
                    on_cancel=on_cancel,
                    current_idx=self.ui.menu_screen.selected_idx,
                    max_idx=len(self.ui.menu_screen.items) - 1
                )
                handler.keyact(key, actions)

            # Обработка паузы
            elif current_state == "pause":
                handler = KeyHandler()

                def on_select(new_idx):
                    self.ui.pause_window.selected_idx = new_idx
                    self.ui.draw()

                def on_confirm():
                    self._confirm_menu_selection()

                def on_cancel():
                    self.statemng.set_state("game")
                    self.ui.draw()

                actions = handler.get_menu_actions(
                    on_select=on_select,
                    on_confirm=on_confirm,
                    on_cancel=on_cancel,
                    current_idx=self.ui.pause_window.selected_idx,
                    max_idx=len(self.ui.pause_window.items) - 1
                )
                handler.keyact(key, actions)

            # Обработка интро
            elif current_state == "intro":
                elapsed = time.time() - self.ui.intro.start_time
                if key == curses.KEY_UP:
                    self.ui.intro.scrollutil.scroll_up()
                elif key == curses.KEY_DOWN:
                    self.ui.intro.scrollutil.scroll_down()
                elif (key in (10, 13, curses.KEY_ENTER)) and elapsed >= 10.0:
                    self.statemng.set_state("game")
                    self.ui.draw()

            # Игровой режим
            elif current_state == "game":
                if hasattr(self.ui, 'game_screen') and self.ui.game_screen:
                    # Пауза по ESC
                    if key == 27:  # ESC
                        self.statemng.set_state("pause")
                        self.ui.draw()
                        continue

                    # Запуск начального диалога
                    if not self.dialogue_active:
                        self._reset_selection_index()  # Сброс индекса при старте
                        self._start_dialogue("queen_greeting")
                        continue

                    elif self.ui.game_screen.current_dialogue == "queen_name_request":
                        dialogue = DIALOGUES["queen_name_request"]
                        breeds = dialogue["breeds"]
                        
                        if key == curses.KEY_BACKSPACE:
                            self.ui.game_screen.input_buffer = self.ui.game_screen.input_buffer[:-1]
                            self.ui.draw()  # Полная перерисовка после удаления символа

                        elif key == curses.KEY_UP:
                            dialogue["selected_breed_idx"] = max(0, dialogue["selected_breed_idx"] - 1)
                            self._reset_selection_index()  # ← синхронизируем selected_option_idx
                            self.ui.draw()  # ← перерисовываем экран


                        elif key == curses.KEY_DOWN:
                            dialogue["selected_breed_idx"] = min(len(breeds) - 1, dialogue["selected_breed_idx"] + 1)
                            self._reset_selection_index()  # ← синхронизируем selected_option_idx
                            self.ui.draw()  # ← перерисовываем экран

                        elif key in [10, 13, curses.KEY_ENTER]:  # Enter
                            # Сохраняем имя (с дефолтом)
                            if not self.ui.game_screen.input_buffer:
                                self.ui.game_screen.player["name"] = "Мявка"
                            else:
                                self.ui.game_screen.player["name"] = self.ui.game_screen.input_buffer

                            # Сохраняем породу по текущему индексу
                            self.ui.game_screen.player["breed"] = breeds[dialogue["selected_breed_idx"]]
                            
                            # Отмечаем диалог как завершённый
                            COMPLETED_DIALOGUES.add("queen_name_request")
                            
                            # Переходим к следующему диалогу
                            self._reset_selection_index()
                            self._start_dialogue("queen_farewell")
                            self.ui.draw()

                        elif 32 <= key <= 126:
                            if len(self.ui.game_screen.input_buffer) < 12:
                                self.ui.game_screen.input_buffer += chr(key)
                                # Отладка: смотрим, что добавилось
                                print(f"[DEBUG] Введён символ: '{chr(key)}', буфер: '{self.ui.game_screen.input_buffer}'")
                                self.ui.draw()

                        else:
                            # Для любых других клавиш — просто перерисовываем экран
                            self.ui.draw()


                    # Выбор вариантов диалога стрелками
                    elif (self.ui.game_screen.current_dialogue
                          and "options" in DIALOGUES.get(self.ui.game_screen.current_dialogue, {})):
                        options = DIALOGUES[self.ui.game_screen.current_dialogue]["options"]

                        if key == curses.KEY_UP:
                            self.ui.game_screen.selected_option_idx = max(0, self.ui.game_screen.selected_option_idx - 1)


                        elif key == curses.KEY_DOWN:
                            self.ui.game_screen.selected_option_idx = min(len(options) - 1, self.ui.game_screen.selected_option_idx + 1)


                        elif key in [10, 13, curses.KEY_ENTER]:  # Enter — подтверждение
                            selected_option = options[self.ui.game_screen.selected_option_idx]


                            # 1. Если выбран "Да, моя королева" в первом диалоге
                            if (self.ui.game_screen.current_dialogue == "queen_greeting"
                                    and selected_option.get("flag") == "queen_answered_yes"):
                                COMPLETED_DIALOGUES.add("queen_greeting")  # ← отметка
                                self._reset_selection_index()  # Сброс перед переходом
                                self._start_dialogue("queen_reassure")
                                self.ui.draw()

                            # 2. Если выбран "Я ещё не уверен" в первом диалоге
                            elif (self.ui.game_screen.current_dialogue == "queen_greeting"
                                  and selected_option.get("flag") is None):
                                COMPLETED_DIALOGUES.add("queen_greeting")  # ← отметка
                                self._reset_selection_index()  # Сброс перед переходом
                                self._start_dialogue("queen_reassure_doubt")
                                self.ui.draw()


                            # 3. Если в queen_reassure или queen_reassure_doubt выбран "Да"
                            elif (self.ui.game_screen.current_dialogue in ["queen_reassure", "queen_reassure_doubt"]
                                  and selected_option.get("flag") == "queen_answered_yes"):
                                COMPLETED_DIALOGUES.add(self.ui.game_screen.current_dialogue)
                                self._reset_selection_index()  # Сброс перед переходом
                                self._start_dialogue("queen_name_request")
                                self.ui.draw()

                    # Финальный диалог (queen_farewell)
                    elif self.ui.game_screen.current_dialogue == "queen_farewell":
                        breed = self.ui.game_screen.player.get("breed", "мейнкун")
                        try:
                            text = (
                                DIALOGUES["queen_farewell"]["by_breed"][breed].format(
                                    name=self.ui.game_screen.player["name"]
                                ) +
                                "\n\n" +
                                DIALOGUES["queen_farewell"]["closing"]
                            )
                        except KeyError as e:
                            print(f"Ошибка в данных диалога: {e}")
                            text = "Ошибка: не удалось сформировать текст диалога."

                        lines = self.ui.game_screen._wrap_text(text, self.ui.game_screen.width - 4)
                        for i, line in enumerate(lines):
                            if i < self.ui.game_screen.height - 2:
                                self.ui.game_screen.stdscr.addstr(i + 1, 2, line)

                        self.ui.game_screen.stdscr.refresh()
                        time.sleep(5)

                        # ОТМЕТКА О ЗАВЕРШЕНИИ
                        COMPLETED_DIALOGUES.add("queen_farewell")

                        self.statemng.set_state("game")
                        self.ui.draw()

    def _reset_selection_index(self):
        if (self.ui.game_screen.current_dialogue == "queen_name_request" and
                "selected_breed_idx" in DIALOGUES["queen_name_request"]):
            self.ui.game_screen.selected_option_idx = DIALOGUES["queen_name_request"]["selected_breed_idx"]
        else:
            self.ui.game_screen.selected_option_idx = 0

    def _start_dialogue(self, dialogue_id):
        """Запускает диалог с указанным ID."""
        if dialogue_id in DIALOGUES:
            self.ui.game_screen.current_dialogue = dialogue_id
            self.dialogue_active = True
            DIALOGUES[dialogue_id]["already_shown"] = True
            self.ui.draw()
        else:
            print(f"Диалог {dialogue_id} не найден!")

    def _confirm_menu_selection(self):
        if self.statemng.state == "pause":
            selected = self.ui.pause_window.items[
                self.ui.pause_window.selected_idx]
            active_screen = self.ui.pause_window
        else:
            selected = self.ui.menu_screen.items[
                self.ui.menu_screen.selected_idx]
            active_screen = self.ui.menu_screen
        if selected in ["Продолжить", "Возобновить"]:
            self.statemng.set_state("game")
            self.ui.draw()
        elif selected == "Новая игра":
            confirm_window = self.ui.confirmation_window.show(
                "Начать новую игру?",
                height=5, width=31)
            if self.ui.confirmation_window.handle_input(confirm_window):
                self.stdscr.clear()
                self.statemng.set_state("intro")
                self.ui.draw()
        elif selected == "Выйти в меню":
            confirm_window = self.ui.confirmation_window.show(
                "Выйти в главное меню?",
                height=5, width=31)
            if self.ui.confirmation_window.handle_input(confirm_window):
                self.stdscr.clear()
                self.statemng.set_state("menu")
                self.ui.draw()
        elif selected == "Выйти из игры.":
            # ЗДЕСЬ нужно показать окно подтверждения
            confirm_window = self.ui.confirmation_window.show(
                "Выйти из игры?",
                height=5, width=21)
            if self.ui.confirmation_window.handle_input(confirm_window):
                exit()
            else:
                self.ui.draw()
        elif selected == "Звук Вкл//Выкл":
            active_screen.music = not active_screen.music
            self.ui.draw()
