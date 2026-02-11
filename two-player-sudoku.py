import tkinter as tk
from tkinter import messagebox
import random
import copy


class SudokuGame:
    def __init__(self, root):
        self.root = root
        self.root.title("2-Player Sudoku Battle")
        self.root.configure(bg="#667eea")
        
        # Game state
        self.current_player = 1
        self.must_enter_even = True
        self.player1_moves = 0
        self.player2_moves = 0
        self.solution = []
        self.puzzle = []
        self.cells = []
        self.difficulty = tk.StringVar(value="medium")
        
        # Create UI
        self.create_ui()
        
        # Start new game
        self.new_game()
    
    def create_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg="white", padx=30, pady=30)
        main_frame.pack(padx=20, pady=20)
        
        # Title
        title = tk.Label(main_frame, text="🎮 2-Player Sudoku Battle 🎮", 
                        font=("Arial", 24, "bold"), bg="white", fg="#333")
        title.pack(pady=(0, 10))
        
        # Game info frame
        info_frame = tk.Frame(main_frame, bg="#f0f0f0", padx=15, pady=15)
        info_frame.pack(pady=(0, 20), fill="x")
        
        self.player_label = tk.Label(info_frame, text="Player 1's Turn", 
                                     font=("Arial", 16, "bold"), bg="#f0f0f0", fg="#3498db")
        self.player_label.pack()
        
        self.number_type_label = tk.Label(info_frame, text="Enter EVEN numbers (2, 4, 6, 8)", 
                                         font=("Arial", 12), bg="#f0f0f0", fg="#555")
        self.number_type_label.pack()
        
        # Message label
        self.message_label = tk.Label(main_frame, 
                                     text="Fill the grid following Sudoku rules. Players alternate between even and odd numbers!", 
                                     font=("Arial", 10), bg="#e3f2fd", fg="#1565c0", 
                                     wraplength=500, padx=10, pady=10)
        self.message_label.pack(pady=(0, 10), fill="x")
        
        # Difficulty selection frame
        difficulty_frame = tk.Frame(main_frame, bg="#f9f9f9", padx=15, pady=10)
        difficulty_frame.pack(pady=(0, 20), fill="x")
        
        tk.Label(difficulty_frame, text="Difficulty Level:", 
                font=("Arial", 11, "bold"), bg="#f9f9f9", fg="#333").pack(side="left", padx=(0, 15))
        
        difficulties = [
            ("Easy", "easy"),
            ("Medium", "medium"),
            ("Hard", "hard"),
            ("Difficult", "difficult")
        ]
        
        for text, value in difficulties:
            rb = tk.Radiobutton(difficulty_frame, text=text, variable=self.difficulty, 
                               value=value, font=("Arial", 10), bg="#f9f9f9", 
                               activebackground="#f9f9f9", cursor="hand2",
                               command=self.on_difficulty_change)
            rb.pack(side="left", padx=5)
        
        # Sudoku grid frame
        grid_frame = tk.Frame(main_frame, bg="#333", padx=3, pady=3)
        grid_frame.pack()
        
        # Create 9x9 grid
        self.cells = []
        for i in range(9):
            row_cells = []
            for j in range(9):
                # Determine border width for 3x3 boxes
                padx_right = 3 if (j + 1) % 3 == 0 and j < 8 else 1
                pady_bottom = 3 if (i + 1) % 3 == 0 and i < 8 else 1
                
                cell = tk.Entry(grid_frame, width=3, font=("Arial", 20, "bold"), 
                               justify="center", bg="white", fg="#333",
                               disabledbackground="#e8e8e8", disabledforeground="#333",
                               relief="solid", borderwidth=1)
                cell.grid(row=i, column=j, padx=(0, padx_right), pady=(0, pady_bottom))
                cell.bind("<KeyRelease>", lambda e, r=i, c=j: self.on_key_release(e, r, c))
                
                row_cells.append(cell)
            self.cells.append(row_cells)
        
        # Stats frame
        stats_frame = tk.Frame(main_frame, bg="#f9f9f9", padx=15, pady=15)
        stats_frame.pack(pady=(20, 0), fill="x")
        
        stats_container = tk.Frame(stats_frame, bg="#f9f9f9")
        stats_container.pack()
        
        # Player 1 stats
        p1_frame = tk.Frame(stats_container, bg="#f9f9f9")
        p1_frame.pack(side="left", padx=30)
        
        self.p1_moves_label = tk.Label(p1_frame, text="0", 
                                       font=("Arial", 24, "bold"), bg="#f9f9f9", fg="#3498db")
        self.p1_moves_label.pack()
        
        tk.Label(p1_frame, text="Player 1 Moves", 
                font=("Arial", 10), bg="#f9f9f9", fg="#666").pack()
        
        # Player 2 stats
        p2_frame = tk.Frame(stats_container, bg="#f9f9f9")
        p2_frame.pack(side="left", padx=30)
        
        self.p2_moves_label = tk.Label(p2_frame, text="0", 
                                       font=("Arial", 24, "bold"), bg="#f9f9f9", fg="#e74c3c")
        self.p2_moves_label.pack()
        
        tk.Label(p2_frame, text="Player 2 Moves", 
                font=("Arial", 10), bg="#f9f9f9", fg="#666").pack()
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=(20, 0))
        
        new_game_btn = tk.Button(button_frame, text="New Game", 
                                font=("Arial", 12, "bold"), bg="#4CAF50", fg="white",
                                padx=20, pady=10, command=self.new_game, cursor="hand2",
                                relief="flat", borderwidth=0)
        new_game_btn.pack(side="left", padx=5)
        
        check_btn = tk.Button(button_frame, text="Check Solution", 
                             font=("Arial", 12, "bold"), bg="#2196F3", fg="white",
                             padx=20, pady=10, command=self.check_solution, cursor="hand2",
                             relief="flat", borderwidth=0)
        check_btn.pack(side="left", padx=5)
    
    def is_valid(self, board, row, col, num):
        """Check if number is valid in the given position"""
        # Check row
        for x in range(9):
            if board[row][x] == num:
                return False
        
        # Check column
        for x in range(9):
            if board[x][col] == num:
                return False
        
        # Check 3x3 box
        start_row = row - row % 3
        start_col = col - col % 3
        for i in range(3):
            for j in range(3):
                if board[i + start_row][j + start_col] == num:
                    return False
        
        return True
    
    def solve_sudoku(self, board):
        """Solve Sudoku using backtracking"""
        for row in range(9):
            for col in range(9):
                if board[row][col] == 0:
                    for num in range(1, 10):
                        if self.is_valid(board, row, col, num):
                            board[row][col] = num
                            if self.solve_sudoku(board):
                                return True
                            board[row][col] = 0
                    return False
        return True
    
    def generate_sudoku(self):
        """Generate a complete valid Sudoku board"""
        board = [[0 for _ in range(9)] for _ in range(9)]
        
        # Fill diagonal 3x3 boxes
        for box in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            
            idx = 0
            for i in range(3):
                for j in range(3):
                    board[box + i][box + j] = nums[idx]
                    idx += 1
        
        # Solve the rest
        self.solve_sudoku(board)
        return board
    
    def create_puzzle(self, board, difficulty='medium'):
        """
        ✅ FIXED: Create puzzle by removing numbers from complete board.
        Ensures equal distribution of odd and even numbers for balanced gameplay.
        """
        puzzle = copy.deepcopy(board)
        
        # Different difficulty levels
        difficulty_settings = {
            'easy': 35,      # Remove 35 numbers
            'medium': 45,    # Remove 45 numbers
            'hard': 52,      # Remove 52 numbers
            'difficult': 58  # Remove 58 numbers
        }
        
        cells_to_remove = difficulty_settings.get(difficulty, 45)
        
        # ✅ FIX: Separate cells by odd and even values
        odd_cells = []
        even_cells = []
        
        for i in range(9):
            for j in range(9):
                value = puzzle[i][j]
                if value % 2 == 0:
                    even_cells.append((i, j))
                else:
                    odd_cells.append((i, j))
        
        # Shuffle to randomize selection
        random.shuffle(odd_cells)
        random.shuffle(even_cells)
        
        # ✅ FIX: Calculate how many odd and even to remove (split evenly)
        odd_to_remove = cells_to_remove // 2
        even_to_remove = cells_to_remove - odd_to_remove
        
        # Ensure we don't try to remove more than available
        odd_to_remove = min(odd_to_remove, len(odd_cells))
        even_to_remove = min(even_to_remove, len(even_cells))
        
        # If we can't remove enough from one type, compensate with the other
        if odd_to_remove < cells_to_remove // 2:
            even_to_remove = min(cells_to_remove - odd_to_remove, len(even_cells))
        elif even_to_remove < cells_to_remove // 2:
            odd_to_remove = min(cells_to_remove - even_to_remove, len(odd_cells))
        
        # ✅ FIX: Remove equal numbers of odd and even cells
        for i in range(odd_to_remove):
            row, col = odd_cells[i]
            puzzle[row][col] = 0
        
        for i in range(even_to_remove):
            row, col = even_cells[i]
            puzzle[row][col] = 0
        
        return puzzle
    
    def new_game(self):
        """Start a new game"""
        # Generate new puzzle with selected difficulty
        self.solution = self.generate_sudoku()
        self.puzzle = self.create_puzzle(self.solution, self.difficulty.get())
        
        # Reset game state
        self.current_player = 1
        self.must_enter_even = True
        self.player1_moves = 0
        self.player2_moves = 0
        
        self.p1_moves_label.config(text="0")
        self.p2_moves_label.config(text="0")
        
        self.update_player_display()
        self.render_grid()
        
        difficulty_text = self.difficulty.get().capitalize()
        self.show_message(f"New {difficulty_text} puzzle started! Fill the grid following Sudoku rules. Players alternate between even and odd numbers!", 
                         "#e3f2fd", "#1565c0")
    
    def render_grid(self):
        """Render the Sudoku grid"""
        for i in range(9):
            for j in range(9):
                cell = self.cells[i][j]
                cell.delete(0, tk.END)
                
                if self.puzzle[i][j] != 0:
                    cell.insert(0, str(self.puzzle[i][j]))
                    cell.config(state="disabled", bg="#e8e8e8")
                else:
                    cell.config(state="normal", bg="white", fg="#333")
    
    def on_key_release(self, event, row, col):
        """Handle key release in a cell"""
        cell = self.cells[row][col]
        value = cell.get()
        
        # Only allow single digit 1-9
        if len(value) > 1:
            cell.delete(1, tk.END)
            value = cell.get()
        
        if not value:
            self.puzzle[row][col] = 0
            return
        
        if not value.isdigit() or value == '0':
            cell.delete(0, tk.END)
            self.puzzle[row][col] = 0
            return
        
        num = int(value)
        if num < 1 or num > 9:
            cell.delete(0, tk.END)
            self.puzzle[row][col] = 0
            return
        
        # Check if number is even or odd
        is_even = num % 2 == 0
        
        # Validate even/odd constraint
        if (self.must_enter_even and not is_even) or (not self.must_enter_even and is_even):
            cell.config(bg="#ffebee")
            self.show_message(f"Player {self.current_player} must enter {'EVEN' if self.must_enter_even else 'ODD'} numbers!", 
                            "#ffebee", "#c62828")
            self.root.after(1000, lambda: self.clear_cell(row, col))
            return
        
        # Check Sudoku validity
        if not self.check_move(row, col, num):
            cell.config(bg="#ffebee")
            self.show_message("Invalid move! Breaks Sudoku rules.", "#ffebee", "#c62828")
            self.root.after(1000, lambda: self.clear_cell(row, col))
            return
        
        # Valid move
        self.puzzle[row][col] = num
        cell.config(state="disabled", 
                   fg="#3498db" if self.current_player == 1 else "#e74c3c",
                   bg="#e8e8e8")
        
        # Update stats
        if self.current_player == 1:
            self.player1_moves += 1
            self.p1_moves_label.config(text=str(self.player1_moves))
        else:
            self.player2_moves += 1
            self.p2_moves_label.config(text=str(self.player2_moves))
        
        # Switch player
        self.current_player = 2 if self.current_player == 1 else 1
        self.must_enter_even = not self.must_enter_even
        self.update_player_display()
        
        # Check if puzzle is complete
        if self.is_puzzle_complete():
            self.check_solution()
    
    def clear_cell(self, row, col):
        """Clear a cell and reset its background"""
        cell = self.cells[row][col]
        cell.delete(0, tk.END)
        cell.config(bg="white")
        self.puzzle[row][col] = 0
    
    def check_move(self, row, col, num):
        """Check if move is valid according to Sudoku rules"""
        temp = self.puzzle[row][col]
        self.puzzle[row][col] = 0
        
        valid = self.is_valid(self.puzzle, row, col, num)
        
        self.puzzle[row][col] = temp
        return valid
    
    def is_puzzle_complete(self):
        """Check if all cells are filled"""
        for i in range(9):
            for j in range(9):
                if self.puzzle[i][j] == 0:
                    return False
        return True
    
    def check_solution(self):
        """Check if the current solution is correct"""
        if not self.is_puzzle_complete():
            self.show_message("Puzzle is not complete yet!", "#e3f2fd", "#1565c0")
            return
        
        # Check if current puzzle matches solution
        correct = True
        for i in range(9):
            for j in range(9):
                if self.puzzle[i][j] != self.solution[i][j]:
                    correct = False
                    break
            if not correct:
                break
        
        if correct:
            if self.player1_moves < self.player2_moves:
                winner = 1
                msg = f"🎉 Congratulations! Player 1 WINS with {self.player1_moves} moves!"
            elif self.player2_moves < self.player1_moves:
                winner = 2
                msg = f"🎉 Congratulations! Player 2 WINS with {self.player2_moves} moves!"
            else:
                msg = "🎉 Perfect! It's a TIE! Both players made the same number of moves!"
            
            self.show_message(msg, "#e8f5e9", "#2e7d32")
            messagebox.showinfo("Game Over", msg)
        else:
            self.show_message("❌ Incorrect solution. Keep trying!", "#ffebee", "#c62828")
    
    def update_player_display(self):
        """Update the player turn display"""
        self.player_label.config(
            text=f"Player {self.current_player}'s Turn",
            fg="#3498db" if self.current_player == 1 else "#e74c3c"
        )
        
        numbers = "EVEN numbers (2, 4, 6, 8)" if self.must_enter_even else "ODD numbers (1, 3, 5, 7, 9)"
        self.number_type_label.config(text=f"Enter {numbers}")
    
    def show_message(self, text, bg_color, fg_color):
        """Display a message to the user"""
        self.message_label.config(text=text, bg=bg_color, fg=fg_color)
    
    def on_difficulty_change(self):
        """Handle difficulty level change"""
        # Ask user if they want to start a new game with new difficulty
        if any(cell.get() for row in self.cells for cell in row if cell.cget('state') == 'normal'):
            response = messagebox.askyesno("Change Difficulty", 
                                          "Changing difficulty will start a new game. Continue?")
            if response:
                self.new_game()
        else:
            self.new_game()


def main():
    root = tk.Tk()
    root.resizable(False, False)
    game = SudokuGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
