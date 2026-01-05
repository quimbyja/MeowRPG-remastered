class GameState:
    def __init__(self):
        self.state = None

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        self._state = value

    def set_state(self, new_state: str):
        valid_states = [
            "launch",
            "menu",
            "intro",
            "game",
            "pause",
            ]
        if new_state not in valid_states:
            raise ValueError(
                f"Недопустимое состояние: {new_state}.\n"
                f"Допустимые: {valid_states}"
                )
        self._state = new_state
