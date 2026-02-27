import tkinter as tk
from tkinter import messagebox
import random
import copy

# ---------------------------- Game Logic ----------------------------
class ConnectFourLogic:
    def __init__(self, rows=6, cols=7):
        self.rows = rows
        self.cols = cols
        self.board = [[' ' for _ in range(cols)] for _ in range(rows)]

    def drop_disc(self, col, player):
        """Drop disc in column, return row index or -1 if full."""
        for row in range(self.rows-1, -1, -1):
            if self.board[row][col] == ' ':
                self.board[row][col] = player
                return row
        return -1

    def check_winner(self, row, col, player):
        """Check if player has won after placing at (row, col)."""
        # Check horizontal
        count = 0
        for c in range(max(0, col-3), min(self.cols, col+4)):
            if self.board[row][c] == player:
                count += 1
                if count >= 4:
                    return True
            else:
                count = 0

        # Check vertical
        count = 0
        for r in range(max(0, row-3), min(self.rows, row+4)):
            if self.board[r][col] == player:
                count += 1
                if count >= 4:
                    return True
            else:
                count = 0

        # Check diagonal (top-left to bottom-right)
        count = 0
        for d in range(-3, 4):
            r = row + d
            c = col + d
            if 0 <= r < self.rows and 0 <= c < self.cols:
                if self.board[r][c] == player:
                    count += 1
                    if count >= 4:
                        return True
                else:
                    count = 0

        # Check anti-diagonal (top-right to bottom-left)
        count = 0
        for d in range(-3, 4):
            r = row + d
            c = col - d
            if 0 <= r < self.rows and 0 <= c < self.cols:
                if self.board[r][c] == player:
                    count += 1
                    if count >= 4:
                        return True
                else:
                    count = 0

        return False

    def is_full(self):
        return all(self.board[0][c] != ' ' for c in range(self.cols))

    def get_valid_moves(self):
        return [c for c in range(self.cols) if self.board[0][c] == ' ']

# ---------------------------- Bot AI ----------------------------
def bot_move_easy(board_logic, player):
    valid = board_logic.get_valid_moves()
    return random.choice(valid) if valid else None

def bot_move_medium(board_logic, player):
    opponent = 'X' if player == 'O' else 'O'
    valid = board_logic.get_valid_moves()
    # Try to win
    for col in valid:
        # Simulate drop
        row = board_logic.drop_disc(col, player)
        if row != -1:
            if board_logic.check_winner(row, col, player):
                # Undo
                board_logic.board[row][col] = ' '
                return col
            # Undo
            board_logic.board[row][col] = ' '
    # Block opponent win
    for col in valid:
        row = board_logic.drop_disc(col, opponent)
        if row != -1:
            if board_logic.check_winner(row, col, opponent):
                board_logic.board[row][col] = ' '
                return col
            board_logic.board[row][col] = ' '
    # Random
    return random.choice(valid)

def minimax(board_logic, depth, alpha, beta, maximizing, ai_player, human_player):
    """Minimax with alpha-beta pruning for Connect Four."""
    # Check terminal states
    winner = None
    # We need to check if game ended; but we don't have last move info, so we'll check all possibilities
    # This is inefficient but okay for depth-limited search.
    # For simplicity, we'll just check if board is full or if someone won (we'll use a quick check)
    # Actually, to know winner we'd need to check entire board; we'll implement a quick check function.
    def check_board_winner(board):
        # Simplified: check all positions
        for r in range(board.rows):
            for c in range(board.cols):
                if board.board[r][c] != ' ':
                    if board.check_winner(r, c, board.board[r][c]):
                        return board.board[r][c]
        return None

    winner = check_board_winner(board_logic)
    if winner == ai_player:
        return 100 - depth
    elif winner == human_player:
        return depth - 100
    elif board_logic.is_full():
        return 0

    if depth >= 4:  # Limit depth for performance
        return 0

    if maximizing:
        max_eval = -float('inf')
        for col in board_logic.get_valid_moves():
            row = board_logic.drop_disc(col, ai_player)
            if row != -1:
                eval = minimax(board_logic, depth+1, alpha, beta, False, ai_player, human_player)
                board_logic.board[row][col] = ' '
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
        return max_eval
    else:
        min_eval = float('inf')
        for col in board_logic.get_valid_moves():
            row = board_logic.drop_disc(col, human_player)
            if row != -1:
                eval = minimax(board_logic, depth+1, alpha, beta, True, ai_player, human_player)
                board_logic.board[row][col] = ' '
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
        return min_eval

def bot_move_hard(board_logic, player):
    opponent = 'X' if player == 'O' else 'O'
    best_score = -float('inf')
    best_col = random.choice(board_logic.get_valid_moves())
    for col in board_logic.get_valid_moves():
        row = board_logic.drop_disc(col, player)
        if row != -1:
            score = minimax(board_logic, 0, -float('inf'), float('inf'), False, player, opponent)
            board_logic.board[row][col] = ' '
            if score > best_score:
                best_score = score
                best_col = col
    return best_col

# ---------------------------- GUI Class ----------------------------
class ConnectFourGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Connect Four - Advanced")
        self.root.geometry("600x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#2C3E50")

        # Game variables
        self.mode = None
        self.difficulty = None
        self.game = None
        self.current_player = 'X'   # X is Red, O is Yellow
        self.game_over = False
        self.score_x = 0
        self.score_o = 0
        self.bot_delay = 500  # ms

        # Colors
        self.bg_color = "#2C3E50"
        self.fg_color = "#ECF0F1"
        self.x_color = "#E74C3C"   # Red
        self.o_color = "#F1C40F"   # Yellow
        self.grid_color = "#34495E"

        self.create_menu()

        self.root.mainloop()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_beautiful_button(self, parent, text, command, width=15):
        return tk.Button(parent, text=text, font=("Helvetica", 12, "bold"),
                         bg="#3498DB", fg="white", activebackground="#2980B9",
                         activeforeground="white", bd=0, padx=10, pady=5,
                         width=width, command=command)

    def create_menu(self):
        self.clear_window()
        self.root.configure(bg=self.bg_color)

        tk.Label(self.root, text="Connect Four", font=("Helvetica", 28, "bold"),
                 bg=self.bg_color, fg=self.fg_color).pack(pady=30)

        btn_frame = tk.Frame(self.root, bg=self.bg_color)
        btn_frame.pack(pady=20)

        self.create_beautiful_button(btn_frame, "Two Players", self.start_2player, width=20).pack(pady=10)
        self.create_beautiful_button(btn_frame, "Vs Computer", self.show_difficulty_menu, width=20).pack(pady=10)
        self.create_beautiful_button(btn_frame, "Exit", self.root.quit, width=20).pack(pady=10)

    def show_difficulty_menu(self):
        self.clear_window()
        self.root.configure(bg=self.bg_color)

        tk.Label(self.root, text="Select Difficulty", font=("Helvetica", 22, "bold"),
                 bg=self.bg_color, fg=self.fg_color).pack(pady=30)

        btn_frame = tk.Frame(self.root, bg=self.bg_color)
        btn_frame.pack(pady=20)

        self.create_beautiful_button(btn_frame, "Easy", lambda: self.start_bot('easy'), width=20).pack(pady=10)
        self.create_beautiful_button(btn_frame, "Medium", lambda: self.start_bot('medium'), width=20).pack(pady=10)
        self.create_beautiful_button(btn_frame, "Hard", lambda: self.start_bot('hard'), width=20).pack(pady=10)
        self.create_beautiful_button(btn_frame, "Back", self.create_menu, width=20).pack(pady=10)

    def start_2player(self):
        self.mode = '2player'
        self.reset_game()
        self.create_game_board()

    def start_bot(self, difficulty):
        self.mode = 'bot'
        self.difficulty = difficulty
        self.reset_game()
        self.create_game_board()

    def reset_game(self):
        self.game = ConnectFourLogic()
        self.current_player = 'X'
        self.game_over = False

    def create_game_board(self):
        self.clear_window()
        self.root.configure(bg=self.bg_color)

        # Top bar with scores and mode
        top_frame = tk.Frame(self.root, bg=self.bg_color)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        self.score_x_label = tk.Label(top_frame, text=f"Red : {self.score_x}", font=("Helvetica", 14, "bold"),
                                      bg=self.bg_color, fg=self.x_color)
        self.score_x_label.pack(side=tk.LEFT, padx=20)

        mode_text = "Two Players" if self.mode == '2player' else f"Vs Computer ({self.difficulty.capitalize()})"
        mode_label = tk.Label(top_frame, text=mode_text, font=("Helvetica", 14, "bold"),
                              bg=self.bg_color, fg=self.fg_color)
        mode_label.pack(side=tk.LEFT, expand=True)

        self.score_o_label = tk.Label(top_frame, text=f"Yellow : {self.score_o}", font=("Helvetica", 14, "bold"),
                                      bg=self.bg_color, fg=self.o_color)
        self.score_o_label.pack(side=tk.RIGHT, padx=20)

        # Turn indicator
        self.turn_label = tk.Label(self.root, text="Red's turn (X)", font=("Helvetica", 16, "bold"),
                                   bg=self.bg_color, fg=self.fg_color)
        self.turn_label.pack(pady=5)

        # Canvas for board
        self.rows = 6
        self.cols = 7
        self.cell_size = 70
        self.canvas_width = self.cols * self.cell_size
        self.canvas_height = self.rows * self.cell_size
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height,
                                bg="#ECF0F1", highlightthickness=0)
        self.canvas.pack(pady=10)

        # Draw grid and slots
        self.draw_board()

        # Bind mouse click
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Control buttons
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(pady=10)

        self.create_beautiful_button(control_frame, "Restart", self.restart_game, width=15).pack(side=tk.LEFT, padx=5)
        self.create_beautiful_button(control_frame, "Menu", self.create_menu, width=15).pack(side=tk.LEFT, padx=5)

    def draw_board(self):
        self.canvas.delete("all")
        # Draw empty circles for slots
        for r in range(self.rows):
            for c in range(self.cols):
                x0 = c * self.cell_size + 5
                y0 = r * self.cell_size + 5
                x1 = (c+1) * self.cell_size - 5
                y1 = (r+1) * self.cell_size - 5
                # Background color based on occupied
                if self.game.board[r][c] == 'X':
                    fill = self.x_color
                elif self.game.board[r][c] == 'O':
                    fill = self.o_color
                else:
                    fill = "white"
                self.canvas.create_oval(x0, y0, x1, y1, fill=fill, outline=self.grid_color, width=2)

    def on_canvas_click(self, event):
        if self.game_over:
            return
        col = event.x // self.cell_size
        if col >= self.cols:
            return
        if col not in self.game.get_valid_moves():
            return

        # Human move
        self.make_move(col, self.current_player)

    def make_move(self, col, player):
        if self.game_over:
            return
        row = self.game.drop_disc(col, player)
        if row == -1:
            return  # column full

        self.draw_board()  # update display

        # Check win
        if self.game.check_winner(row, col, player):
            self.game_over = True
            self.turn_label.config(text=f"{'Red' if player=='X' else 'Yellow'} wins!")
            # Highlight winning discs? Could be added.
            # Update score
            if player == 'X':
                self.score_x += 1
                self.score_x_label.config(text=f"Red : {self.score_x}")
            else:
                self.score_o += 1
                self.score_o_label.config(text=f"Yellow : {self.score_o}")
            return

        if self.game.is_full():
            self.game_over = True
            self.turn_label.config(text="It's a draw!")
            return

        # Switch player
        self.current_player = 'O' if player == 'X' else 'X'
        self.turn_label.config(text=f"{'Red' if self.current_player=='X' else 'Yellow'}'s turn")

        # If bot mode and now bot's turn (O if human is X), schedule bot move
        if self.mode == 'bot' and self.current_player == 'O' and not self.game_over:
            self.root.after(self.bot_delay, self.bot_move)

    def bot_move(self):
        if self.game_over or self.current_player != 'O':
            return

        if self.difficulty == 'easy':
            move = bot_move_easy(self.game, 'O')
        elif self.difficulty == 'medium':
            move = bot_move_medium(self.game, 'O')
        else:
            move = bot_move_hard(self.game, 'O')

        if move is not None:
            self.make_move(move, 'O')

    def restart_game(self):
        self.game = ConnectFourLogic()
        self.current_player = 'X'
        self.game_over = False
        self.draw_board()
        self.turn_label.config(text="Red's turn (X)")

# ---------------------------- Main ----------------------------
if __name__ == "__main__":
    game = ConnectFourGUI()