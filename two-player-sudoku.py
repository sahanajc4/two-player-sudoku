#!/usr/bin/env python3
"""
2-Player Sudoku Battle - FULLY RESPONSIVE VERSION
✅ All Features + Fully Expandable UI (Horizontal & Vertical)

Run: python sudoku_responsive.py
"""

import tkinter as tk
from tkinter import messagebox, font as tkfont
import random
import re
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from copy import deepcopy

# Constants
GRID_SIZE = 9
BOX_SIZE = 3
MAX_HINTS_PER_PLAYER = 3

# Difficulty settings
DIFFICULTY_SETTINGS = {
    'Easy': {'cells_to_remove': 35, 'color': '#4CAF50'},
    'Medium': {'cells_to_remove': 45, 'color': '#FF9800'},
    'Hard': {'cells_to_remove': 55, 'color': '#F44336'}
}

# Colors
COLOR_PLAYER1 = "#3498db"
COLOR_PLAYER2 = "#e74c3c"
COLOR_BG_PLAYER1 = "#e3f2fd"
COLOR_BG_PLAYER2 = "#ffebee"
COLOR_HINT = "#fff9c4"
COLOR_HIGHLIGHT = "#e1f5fe"
COLOR_ERROR = "#ffebee"
COLOR_PREFILLED = "#e8e8e8"
COLOR_GRID_BG = "#333333"


@dataclass
class Move:
    """Represents a single move in the game"""
    row: int
    col: int
    value: int
    player: int
    previous_value: int
    was_hint: bool = False


class InputSanitizer:
    """✅ FEATURE 1: Input validation and sanitization"""
    
    @staticmethod
    def is_valid_sudoku_input(input_str: str) -> bool:
        return bool(re.match(r'^[1-9]$', input_str))
    
    @staticmethod
    def sanitize(input_str: str) -> Optional[int]:
        if not input_str:
            return None
        
        input_str = input_str.strip()
        input_str = re.sub(r'\D', '', input_str)
        
        if len(input_str) > 0:
            input_str = input_str[0]
        else:
            return None
        
        if not InputSanitizer.is_valid_sudoku_input(input_str):
            return None
        
        return int(input_str)
    
    @staticmethod
    def prevent_injection(input_str: str) -> bool:
        dangerous_patterns = [
            r'<script', r'javascript:', r'on\w+=', r'eval\(', r'expression\('
        ]
        
        input_lower = str(input_str).lower()
        for pattern in dangerous_patterns:
            if re.search(pattern, input_lower, re.IGNORECASE):
                return False
        return True


class MoveHistory:
    """✅ FEATURE 2 & 3: Undo/Redo functionality"""
    
    def __init__(self):
        self.history: List[Move] = []
        self.current_index = -1
    
    def add_move(self, move: Move):
        self.history = self.history[:self.current_index + 1]
        self.history.append(move)
        self.current_index += 1
    
    def can_undo(self) -> bool:
        return self.current_index >= 0
    
    def can_redo(self) -> bool:
        return self.current_index < len(self.history) - 1
    
    def undo(self) -> Optional[Move]:
        if self.can_undo():
            move = self.history[self.current_index]
            self.current_index -= 1
            return move
        return None
    
    def redo(self) -> Optional[Move]:
        if self.can_redo():
            self.current_index += 1
            return self.history[self.current_index]
        return None
    
    def clear(self):
        self.history = []
        self.current_index = -1


class SudokuGame:
    """Main Sudoku game logic"""
    
    def __init__(self):
        self.solution: List[List[int]] = []
        self.puzzle: List[List[int]] = []
        self.initial_puzzle: List[List[int]] = []
        
        self.current_player = 1
        self.must_enter_even = True
        
        self.player1_moves = 0
        self.player2_moves = 0
        
        self.player1_hints = MAX_HINTS_PER_PLAYER
        self.player2_hints = MAX_HINTS_PER_PLAYER
        
        self.move_history = MoveHistory()
        self.current_difficulty = 'Medium'
    
    @staticmethod
    def fisher_yates_shuffle(arr: List[int]) -> List[int]:
        result = arr.copy()
        for i in range(len(result) - 1, 0, -1):
            j = random.randint(0, i)
            result[i], result[j] = result[j], result[i]
        return result
    
    def is_valid(self, board: List[List[int]], row: int, col: int, num: int) -> bool:
        for x in range(GRID_SIZE):
            if board[row][x] == num:
                return False
        
        for x in range(GRID_SIZE):
            if board[x][col] == num:
                return False
        
        start_row = (row // BOX_SIZE) * BOX_SIZE
        start_col = (col // BOX_SIZE) * BOX_SIZE
        
        for i in range(BOX_SIZE):
            for j in range(BOX_SIZE):
                if board[start_row + i][start_col + j] == num:
                    return False
        
        return True
    
    def solve_sudoku(self, board: List[List[int]]) -> bool:
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if board[row][col] == 0:
                    for num in range(1, 10):
                        if self.is_valid(board, row, col, num):
                            board[row][col] = num
                            if self.solve_sudoku(board):
                                return True
                            board[row][col] = 0
                    return False
        return True
    
    def generate_sudoku(self) -> List[List[int]]:
        board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        
        for box in range(0, GRID_SIZE, BOX_SIZE):
            nums = self.fisher_yates_shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9])
            
            idx = 0
            for i in range(BOX_SIZE):
                for j in range(BOX_SIZE):
                    board[box + i][box + j] = nums[idx]
                    idx += 1
        
        self.solve_sudoku(board)
        return board
    
    def create_puzzle(self, board: List[List[int]], difficulty: str) -> List[List[int]]:
        puzzle = deepcopy(board)
        cells_to_remove = DIFFICULTY_SETTINGS[difficulty]['cells_to_remove']
        
        removed = 0
        while removed < cells_to_remove:
            row = random.randint(0, GRID_SIZE - 1)
            col = random.randint(0, GRID_SIZE - 1)
            
            if puzzle[row][col] != 0:
                puzzle[row][col] = 0
                removed += 1
        
        return puzzle
    
    def new_game(self, difficulty: str = 'Medium'):
        self.current_difficulty = difficulty
        self.solution = self.generate_sudoku()
        self.puzzle = self.create_puzzle(self.solution, difficulty)
        self.initial_puzzle = deepcopy(self.puzzle)
        
        self.current_player = 1
        self.must_enter_even = True
        
        self.player1_moves = 0
        self.player2_moves = 0
        
        self.player1_hints = MAX_HINTS_PER_PLAYER
        self.player2_hints = MAX_HINTS_PER_PLAYER
        
        self.move_history.clear()
    
    def check_move(self, row: int, col: int, num: int) -> bool:
        temp = self.puzzle[row][col]
        self.puzzle[row][col] = 0
        valid = self.is_valid(self.puzzle, row, col, num)
        self.puzzle[row][col] = temp
        return valid
    
    def is_puzzle_complete(self) -> bool:
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if self.puzzle[i][j] == 0:
                    return False
        return True
    
    def check_solution(self) -> Tuple[bool, Optional[int]]:
        if not self.is_puzzle_complete():
            return False, None
        
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if self.puzzle[i][j] != self.solution[i][j]:
                    return False, None
        
        if self.player1_moves < self.player2_moves:
            winner = 1
        elif self.player2_moves < self.player1_moves:
            winner = 2
        else:
            winner = 0
        
        return True, winner


class SudokuGUI:
    """✅ FULLY RESPONSIVE Tkinter GUI"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🎮 2-Player Sudoku Battle - Fully Responsive")
        
        # Make fully resizable
        self.root.resizable(True, True)
        self.root.minsize(700, 750)
        
        # Configure root window to expand
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.game = SudokuGame()
        self.cells: Dict[Tuple[int, int], tk.Entry] = {}
        
        # Dynamic fonts that scale
        self.title_font = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.cell_font = tkfont.Font(family="Helvetica", size=14, weight="bold")
        self.button_font = tkfont.Font(family="Helvetica", size=10, weight="bold")
        self.info_font = tkfont.Font(family="Helvetica", size=11)
        
        self.setup_ui()
        self.game.new_game('Medium')
        self.render_grid()
        self.update_ui()
    
    def setup_ui(self):
        """Setup fully responsive UI with grid layout"""
        # Main container using grid for better control
        main_frame = tk.Frame(self.root, bg="white", padx=15, pady=15)
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure main_frame to expand
        main_frame.grid_rowconfigure(4, weight=1)  # Grid row expands
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Row 0: Title
        title_label = tk.Label(
            main_frame,
            text="🎮 2-Player Sudoku Battle",
            font=self.title_font,
            bg="white",
            fg="#333"
        )
        title_label.grid(row=0, column=0, pady=(0, 5), sticky="ew")
        
        # Row 1: Difficulty selector
        diff_frame = tk.Frame(main_frame, bg="#f5f7fa", relief=tk.RIDGE, bd=2)
        diff_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        tk.Label(
            diff_frame,
            text="Difficulty:",
            font=self.button_font,
            bg="#f5f7fa"
        ).pack(side=tk.LEFT, padx=10, pady=8)
        
        self.difficulty_var = tk.StringVar(value='Medium')
        
        for diff in ['Easy', 'Medium', 'Hard']:
            color = DIFFICULTY_SETTINGS[diff]['color']
            rb = tk.Radiobutton(
                diff_frame,
                text=diff,
                variable=self.difficulty_var,
                value=diff,
                font=self.button_font,
                bg="#f5f7fa",
                fg=color,
                selectcolor="white",
                command=self.change_difficulty
            )
            rb.pack(side=tk.LEFT, padx=5, pady=8)
        
        self.difficulty_label = tk.Label(
            diff_frame,
            text="Medium (45 cells)",
            font=self.info_font,
            bg="#f5f7fa",
            fg="#666"
        )
        self.difficulty_label.pack(side=tk.RIGHT, padx=10, pady=8)
        
        # Row 2: Game info
        info_frame = tk.Frame(main_frame, bg="#f5f7fa", relief=tk.RIDGE, bd=2)
        info_frame.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        
        self.player_label = tk.Label(
            info_frame,
            text="Player 1's Turn",
            font=self.title_font,
            bg="#f5f7fa",
            fg=COLOR_PLAYER1
        )
        self.player_label.pack(pady=5)
        
        self.number_label = tk.Label(
            info_frame,
            text="Enter EVEN numbers (2, 4, 6, 8)",
            font=self.info_font,
            bg="#f5f7fa"
        )
        self.number_label.pack(pady=5)
        
        # Row 3: Message
        self.message_label = tk.Label(
            main_frame,
            text="Players alternate between even and odd numbers!",
            font=self.info_font,
            bg="#e3f2fd",
            fg="#1565c0",
            relief=tk.RIDGE,
            bd=2,
            padx=10,
            pady=10,
            wraplength=650
        )
        self.message_label.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        
        # Row 4: Grid (expandable)
        grid_frame = tk.Frame(main_frame, bg=COLOR_GRID_BG, relief=tk.RIDGE, bd=3)
        grid_frame.grid(row=4, column=0, sticky="nsew", pady=(0, 10))
        
        # Configure grid to expand proportionally
        for i in range(GRID_SIZE):
            grid_frame.grid_rowconfigure(i, weight=1)
            grid_frame.grid_columnconfigure(i, weight=1)
        
        self.grid_frame = grid_frame
        self.create_grid(grid_frame)
        
        # Row 5: Stats
        stats_frame = tk.Frame(main_frame, bg="#f5f7fa", relief=tk.RIDGE, bd=2)
        stats_frame.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        
        # Player 1 stats
        p1_frame = tk.Frame(stats_frame, bg="white", relief=tk.RIDGE, bd=1)
        p1_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        self.p1_moves_label = tk.Label(
            p1_frame,
            text="0",
            font=self.title_font,
            fg=COLOR_PLAYER1,
            bg="white"
        )
        self.p1_moves_label.pack(pady=5)
        
        tk.Label(p1_frame, text="Player 1 Moves", font=self.info_font, bg="white").pack()
        
        # Player 2 stats
        p2_frame = tk.Frame(stats_frame, bg="white", relief=tk.RIDGE, bd=1)
        p2_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        self.p2_moves_label = tk.Label(
            p2_frame,
            text="0",
            font=self.title_font,
            fg=COLOR_PLAYER2,
            bg="white"
        )
        self.p2_moves_label.pack(pady=5)
        
        tk.Label(p2_frame, text="Player 2 Moves", font=self.info_font, bg="white").pack()
        
        # Row 6: Hints
        hints_frame = tk.Frame(main_frame, bg="white", relief=tk.RIDGE, bd=2)
        hints_frame.grid(row=6, column=0, sticky="ew", pady=(0, 10))
        hints_frame.grid_columnconfigure(0, weight=1)
        hints_frame.grid_columnconfigure(1, weight=1)
        
        # Player 1 hints
        p1_hint_frame = tk.Frame(hints_frame, bg="white")
        p1_hint_frame.grid(row=0, column=0, sticky="w", padx=10, pady=8)
        
        tk.Label(p1_hint_frame, text="P1 Hints:", font=self.button_font, fg=COLOR_PLAYER1, bg="white").pack(side=tk.LEFT, padx=5)
        
        self.p1_hint_dots = []
        for i in range(MAX_HINTS_PER_PLAYER):
            canvas = tk.Canvas(p1_hint_frame, width=14, height=14, bg="white", highlightthickness=0)
            canvas.pack(side=tk.LEFT, padx=2)
            dot = canvas.create_oval(2, 2, 14, 14, fill="#4CAF50", outline="")
            self.p1_hint_dots.append((canvas, dot))
        
        # Player 2 hints
        p2_hint_frame = tk.Frame(hints_frame, bg="white")
        p2_hint_frame.grid(row=0, column=1, sticky="e", padx=10, pady=8)
        
        tk.Label(p2_hint_frame, text="P2 Hints:", font=self.button_font, fg=COLOR_PLAYER2, bg="white").pack(side=tk.LEFT, padx=5)
        
        self.p2_hint_dots = []
        for i in range(MAX_HINTS_PER_PLAYER):
            canvas = tk.Canvas(p2_hint_frame, width=14, height=14, bg="white", highlightthickness=0)
            canvas.pack(side=tk.LEFT, padx=2)
            dot = canvas.create_oval(2, 2, 14, 14, fill="#4CAF50", outline="")
            self.p2_hint_dots.append((canvas, dot))
        
        # Row 7: Control buttons
        control_frame = tk.Frame(main_frame, bg="white")
        control_frame.grid(row=7, column=0, sticky="ew", pady=(0, 5))
        control_frame.grid_columnconfigure(0, weight=1)
        control_frame.grid_columnconfigure(1, weight=1)
        
        tk.Button(
            control_frame,
            text="🎲 New Game",
            font=self.button_font,
            bg="#4CAF50",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            command=self.new_game
        ).grid(row=0, column=0, sticky="ew", padx=(0, 3), pady=2)
        
        tk.Button(
            control_frame,
            text="✓ Check",
            font=self.button_font,
            bg="#2196F3",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            command=self.check_solution
        ).grid(row=0, column=1, sticky="ew", padx=(3, 0), pady=2)
        
        # Row 8: Action buttons (UNDO/REDO/HINT)
        action_frame = tk.Frame(main_frame, bg="white")
        action_frame.grid(row=8, column=0, sticky="ew")
        action_frame.grid_columnconfigure(0, weight=1)
        action_frame.grid_columnconfigure(1, weight=1)
        action_frame.grid_columnconfigure(2, weight=1)
        
        self.undo_btn = tk.Button(
            action_frame,
            text="↶ UNDO",
            font=self.button_font,
            bg="#ff9800",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            command=self.undo,
            state=tk.DISABLED
        )
        self.undo_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3), pady=2)
        
        self.redo_btn = tk.Button(
            action_frame,
            text="↷ REDO",
            font=self.button_font,
            bg="#9c27b0",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            command=self.redo,
            state=tk.DISABLED
        )
        self.redo_btn.grid(row=0, column=1, sticky="ew", padx=3, pady=2)
        
        self.hint_btn = tk.Button(
            action_frame,
            text="💡 HINT (3)",
            font=self.button_font,
            bg="#ffc107",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            command=self.use_hint
        )
        self.hint_btn.grid(row=0, column=2, sticky="ew", padx=(3, 0), pady=2)
    
    def create_grid(self, parent: tk.Frame):
        """Create responsive Sudoku grid"""
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                border_top = 3 if i % 3 == 0 else 1
                border_left = 3 if j % 3 == 0 else 1
                border_right = 3 if j == 8 else 1
                border_bottom = 3 if i == 8 else 1
                
                cell_frame = tk.Frame(parent, bg=COLOR_GRID_BG)
                cell_frame.grid(row=i, column=j, sticky="nsew")
                
                cell = tk.Entry(
                    cell_frame,
                    font=self.cell_font,
                    justify=tk.CENTER,
                    relief=tk.FLAT,
                    bg="white",
                    fg="black",
                    disabledbackground=COLOR_PREFILLED,
                    disabledforeground="#333",
                    bd=0
                )
                cell.pack(
                    expand=True,
                    fill=tk.BOTH,
                    padx=(border_left, border_right),
                    pady=(border_top, border_bottom)
                )
                
                cell.bind('<KeyRelease>', lambda e, r=i, c=j: self.on_key_release(e, r, c))
                cell.bind('<FocusIn>', lambda e, r=i, c=j: self.on_cell_focus(r, c))
                cell.bind('<FocusOut>', lambda e: self.on_cell_blur())
                
                self.cells[(i, j)] = cell
    
    def change_difficulty(self):
        selected = self.difficulty_var.get()
        cells = DIFFICULTY_SETTINGS[selected]['cells_to_remove']
        self.difficulty_label.config(text=f"{selected} ({cells} cells)")
        self.show_message(f"Difficulty: {selected}. Click 'New Game' to apply.", "info")
    
    def render_grid(self):
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                cell = self.cells[(i, j)]
                
                if self.game.initial_puzzle[i][j] != 0:
                    cell.delete(0, tk.END)
                    cell.insert(0, str(self.game.initial_puzzle[i][j]))
                    cell.config(state=tk.DISABLED)
                else:
                    cell.delete(0, tk.END)
                    cell.config(state=tk.NORMAL, bg="white")
    
    def on_key_release(self, event: tk.Event, row: int, col: int):
        cell = self.cells[(row, col)]
        raw_input = cell.get()
        
        if not raw_input:
            return
        
        if not InputSanitizer.prevent_injection(raw_input):
            cell.delete(0, tk.END)
            self.show_message("⚠️  Invalid input!", "error")
            return
        
        value = InputSanitizer.sanitize(raw_input)
        
        if value is None:
            cell.delete(0, tk.END)
            return
        
        is_even = value % 2 == 0
        
        if (self.game.must_enter_even and not is_even) or (not self.game.must_enter_even and is_even):
            cell.delete(0, tk.END)
            cell.config(bg=COLOR_ERROR)
            self.show_message(f"Player {self.game.current_player}: {'EVEN' if self.game.must_enter_even else 'ODD'} only!", "error")
            self.root.after(500, lambda: cell.config(bg="white") if cell['state'] == tk.NORMAL else None)
            return
        
        if not self.game.check_move(row, col, value):
            cell.delete(0, tk.END)
            cell.config(bg=COLOR_ERROR)
            self.show_message("❌ Breaks Sudoku rules!", "error")
            self.root.after(500, lambda: cell.config(bg="white") if cell['state'] == tk.NORMAL else None)
            return
        
        self.apply_move(row, col, value, False)
    
    def apply_move(self, row: int, col: int, value: int, is_hint: bool):
        cell = self.cells[(row, col)]
        
        move = Move(row, col, value, self.game.current_player, self.game.puzzle[row][col], is_hint)
        self.game.move_history.add_move(move)
        
        self.game.puzzle[row][col] = value
        cell.delete(0, tk.END)
        cell.insert(0, str(value))
        
        bg_color = COLOR_HINT if is_hint else (COLOR_BG_PLAYER1 if self.game.current_player == 1 else COLOR_BG_PLAYER2)
        
        cell.config(state=tk.DISABLED, disabledbackground=bg_color, 
                   disabledforeground=COLOR_PLAYER1 if self.game.current_player == 1 else COLOR_PLAYER2)
        
        if self.game.current_player == 1:
            self.game.player1_moves += 1
            self.p1_moves_label.config(text=str(self.game.player1_moves))
        else:
            self.game.player2_moves += 1
            self.p2_moves_label.config(text=str(self.game.player2_moves))
        
        self.game.current_player = 2 if self.game.current_player == 1 else 1
        self.game.must_enter_even = not self.game.must_enter_even
        
        self.update_ui()
        
        if self.game.is_puzzle_complete():
            self.root.after(500, self.check_solution)
    
    def undo(self):
        move = self.game.move_history.undo()
        if not move:
            return
        
        self.game.puzzle[move.row][move.col] = move.previous_value
        cell = self.cells[(move.row, move.col)]
        cell.config(state=tk.NORMAL, bg="white")
        cell.delete(0, tk.END)
        
        if move.player == 1:
            self.game.player1_moves = max(0, self.game.player1_moves - 1)
            self.p1_moves_label.config(text=str(self.game.player1_moves))
        else:
            self.game.player2_moves = max(0, self.game.player2_moves - 1)
            self.p2_moves_label.config(text=str(self.game.player2_moves))
        
        if move.was_hint:
            if move.player == 1:
                self.game.player1_hints += 1
            else:
                self.game.player2_hints += 1
            self.update_hint_display()
        
        self.game.current_player = 2 if self.game.current_player == 1 else 1
        self.game.must_enter_even = not self.game.must_enter_even
        
        self.update_ui()
        self.show_message("↶ Undone", "info")
    
    def redo(self):
        move = self.game.move_history.redo()
        if not move:
            return
        
        self.game.puzzle[move.row][move.col] = move.value
        cell = self.cells[(move.row, move.col)]
        cell.delete(0, tk.END)
        cell.insert(0, str(move.value))
        
        bg_color = COLOR_HINT if move.was_hint else (COLOR_BG_PLAYER1 if move.player == 1 else COLOR_BG_PLAYER2)
        cell.config(state=tk.DISABLED, disabledbackground=bg_color,
                   disabledforeground=COLOR_PLAYER1 if move.player == 1 else COLOR_PLAYER2)
        
        if move.player == 1:
            self.game.player1_moves += 1
            self.p1_moves_label.config(text=str(self.game.player1_moves))
        else:
            self.game.player2_moves += 1
            self.p2_moves_label.config(text=str(self.game.player2_moves))
        
        if move.was_hint:
            if move.player == 1:
                self.game.player1_hints -= 1
            else:
                self.game.player2_hints -= 1
            self.update_hint_display()
        
        self.game.current_player = 2 if self.game.current_player == 1 else 1
        self.game.must_enter_even = not self.game.must_enter_even
        
        self.update_ui()
        self.show_message("↷ Redone", "info")
    
    def use_hint(self):
        current_hints = self.game.player1_hints if self.game.current_player == 1 else self.game.player2_hints
        
        if current_hints <= 0:
            self.show_message(f"No hints left!", "warning")
            return
        
        empty_cells = []
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                if self.game.puzzle[i][j] == 0:
                    correct_value = self.game.solution[i][j]
                    is_even = correct_value % 2 == 0
                    
                    if (self.game.must_enter_even and is_even) or (not self.game.must_enter_even and not is_even):
                        empty_cells.append((i, j, correct_value))
        
        if not empty_cells:
            self.show_message("No hints available!", "warning")
            return
        
        row, col, value = random.choice(empty_cells)
        
        if self.game.current_player == 1:
            self.game.player1_hints -= 1
        else:
            self.game.player2_hints -= 1
        
        self.update_hint_display()
        self.apply_move(row, col, value, True)
        self.show_message(f"💡 Hint: {value} at ({row+1},{col+1})", "success")
    
    def update_hint_display(self):
        for i, (canvas, dot) in enumerate(self.p1_hint_dots):
            color = "#4CAF50" if i < self.game.player1_hints else "#e0e0e0"
            canvas.itemconfig(dot, fill=color)
        
        for i, (canvas, dot) in enumerate(self.p2_hint_dots):
            color = "#4CAF50" if i < self.game.player2_hints else "#e0e0e0"
            canvas.itemconfig(dot, fill=color)
        
        current_hints = self.game.player1_hints if self.game.current_player == 1 else self.game.player2_hints
        self.hint_btn.config(text=f"💡 HINT ({current_hints})", 
                            state=tk.NORMAL if current_hints > 0 else tk.DISABLED)
    
    def on_cell_focus(self, row: int, col: int):
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                cell = self.cells[(i, j)]
                if cell['state'] == tk.NORMAL:
                    if i == row or j == col:
                        cell.config(bg=COLOR_HIGHLIGHT)
    
    def on_cell_blur(self):
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                cell = self.cells[(i, j)]
                if cell['state'] == tk.NORMAL and cell.get() == "":
                    cell.config(bg="white")
    
    def update_ui(self):
        self.player_label.config(
            text=f"Player {self.game.current_player}'s Turn",
            fg=COLOR_PLAYER1 if self.game.current_player == 1 else COLOR_PLAYER2
        )
        
        numbers = "EVEN (2,4,6,8)" if self.game.must_enter_even else "ODD (1,3,5,7,9)"
        self.number_label.config(text=f"Enter {numbers}")
        
        self.undo_btn.config(state=tk.NORMAL if self.game.move_history.can_undo() else tk.DISABLED)
        self.redo_btn.config(state=tk.NORMAL if self.game.move_history.can_redo() else tk.DISABLED)
        
        self.update_hint_display()
    
    def show_message(self, text: str, msg_type: str):
        colors = {
            "info": ("#e3f2fd", "#1565c0"),
            "success": ("#e8f5e9", "#2e7d32"),
            "error": ("#ffebee", "#c62828"),
            "warning": ("#fff9c4", "#f57c00")
        }
        
        bg, fg = colors.get(msg_type, colors["info"])
        self.message_label.config(text=text, bg=bg, fg=fg)
    
    def check_solution(self):
        correct, winner = self.game.check_solution()
        
        if not self.game.is_puzzle_complete():
            self.show_message("Not complete yet!", "info")
            return
        
        if correct:
            if winner == 0:
                msg = "🎉 TIE! Both players: same moves!"
            else:
                moves = self.game.player1_moves if winner == 1 else self.game.player2_moves
                msg = f"🎉 Player {winner} WINS! ({moves} moves)"
            
            self.show_message(msg, "success")
            messagebox.showinfo("Complete!", msg)
        else:
            self.show_message("❌ Incorrect!", "error")
    
    def new_game(self):
        difficulty = self.difficulty_var.get()
        self.game.new_game(difficulty)
        self.render_grid()
        self.update_ui()
        
        cells = DIFFICULTY_SETTINGS[difficulty]['cells_to_remove']
        self.show_message(f"New {difficulty} game! ({cells} cells)", "info")
        self.p1_moves_label.config(text="0")
        self.p2_moves_label.config(text="0")


def main():
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
