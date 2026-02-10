# 2-Player Sudoku

A competitive two-player Sudoku implementation with alternating even/odd number constraints.

## Overview

Web-based Sudoku game where two players compete by alternating turns. Players are constrained to entering either even or odd numbers exclusively, adding a strategic layer to traditional Sudoku gameplay.

## Rules

### Core Mechanics
- Standard 9×9 Sudoku grid with traditional constraints (no duplicates in rows, columns, or 3×3 boxes)
- Player 1 enters even numbers only (2, 4, 6, 8)
- Player 2 enters odd numbers only (1, 3, 5, 7, 9)
- Players alternate turns
- Winner determined by fewest moves upon successful completion

### Validation
- Real-time constraint checking (even/odd parity + Sudoku rules)
- Invalid moves rejected with visual feedback
- Automatic win detection on puzzle completion

## Installation

No installation required. Single self-contained HTML file.

```bash
# Clone or download
git clone <repository-url>

# Open in browser
open sudoku_game.html
```

## Usage

1. Open `sudoku_game.html` in a modern browser
2. Click "New Game" to generate a puzzle
3. Players alternate entering numbers in empty cells
4. Click "Check Solution" to verify completion

## Technical Stack

### Core Technologies
- HTML5
- CSS3 (Grid, Flexbox, Animations)
- Vanilla JavaScript (ES6+)

### Architecture

**Puzzle Generation**
```javascript
// Backtracking algorithm for valid Sudoku generation
generateSudoku() → solveSudoku() → createPuzzle()
```

**Validation Pipeline**
```javascript
handleInput() → checkMove() → isValid()
  ├─ Row validation
  ├─ Column validation  
  ├─ 3×3 box validation
  └─ Parity (even/odd) validation
```

**State Management**
- `currentPlayer`: Active player (1 or 2)
- `mustEnterEven`: Boolean flag for number parity
- `puzzle`: 9×9 array (current game state)
- `solution`: 9×9 array (complete solution)

### Algorithms

**Sudoku Solver** - Backtracking with constraint propagation
- Time Complexity: O(9^m) where m = empty cells
- Space Complexity: O(1) (in-place modification)

**Puzzle Generator**
- Pre-fills diagonal 3×3 boxes (independent constraints)
- Solves remaining cells via backtracking
- Removes ~45 cells for medium difficulty

## Features

- Procedurally generated puzzles (unique per game)
- Move tracking and comparison
- Color-coded player moves
- Responsive design (mobile/desktop)
- Zero dependencies
- Client-side only (no server required)

## Browser Support

| Browser | Minimum Version |
|---------|----------------|
| Chrome  | 80+            |
| Firefox | 75+            |
| Safari  | 13+            |
| Edge    | 80+            |

## Configuration

Difficulty can be adjusted by modifying cell removal count:

```javascript
// In createPuzzle() function
let cellsToRemove = 45;  // Medium (40-50)
// Easy: 30-40
// Hard: 50-60
// Expert: 60+
```

## Performance

- Puzzle generation: ~50-200ms (varies by complexity)
- Validation: <1ms per move
- Memory footprint: ~2MB

## Known Issues

- No undo mechanism (by design for competitive integrity)
- Single difficulty level
- No persistent state across sessions

## Roadmap

- [ ] Difficulty level selector
- [ ] Game timer
- [ ] Move history/replay
- [ ] Hint system
- [ ] LocalStorage persistence
- [ ] Accessibility improvements (ARIA labels, keyboard navigation)

## Contributing

Contributions welcome. Please follow standard pull request workflow:

1. Fork repository
2. Create feature branch (`git checkout -b feature/enhancement`)
3. Commit changes (`git commit -am 'Add feature'`)
4. Push to branch (`git push origin feature/enhancement`)
5. Open Pull Request

## License

MIT License - see LICENSE file for details

## Contact

For bugs or feature requests, please open an issue in the repository.
