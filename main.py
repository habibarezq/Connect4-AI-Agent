"""Launch the Human vs. Computer game."""

import tkinter as tk

from core.board import Board
from core.game_state import GameState
from gui.game_screen import GameScreen
from gui.start_screen import StartScreen


def main():
    root = tk.Tk()
    root.title("Connect Four")
    root.geometry("920x680")
    root.minsize(600, 480)
    screen = None

    def show(factory, *args):
        nonlocal screen
        if screen is not None:
            screen.destroy()
        screen = factory(root, *args)
        screen.pack(fill="both", expand=True)

    def settings():
        show(StartScreen, game)

    def game(state, color):
        def play_again():
            fresh = GameState(
                algorithm=state.algorithm, k=state.k, rows=state.rows, cols=state.cols,
                board=Board(state.rows, state.cols),
            )
            game(fresh, color)

        show(GameScreen, state, color, settings, play_again)

    settings()
    root.mainloop()


if __name__ == "__main__":
    main()
