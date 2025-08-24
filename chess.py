ROW = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
COL = ['1', '2', '3', '4', '5', '6', '7', '8']
LETTER_DICT = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'h': 7}
board = [
    ["r", "n", "b", "q", "k", "b", "n", "r"],
    ["p", "p", "p", "p", "p", "p", "p", "p"],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    ["P", "P", "P", "P", "P", "P", "P", "P"],
    ["R", "N", "B", "Q", "K", "B", "N", "R"]
]
side_white = True

def rock_bishop_move(x, y, moves, piece, directions):
    for dx, dy in directions:
        for i in range(1, 8):
            nx, ny = x + dx * i, y + dy * i
            if not (0 <= nx < 8 and 0 <= ny < 8):
                break
            if board[nx][ny] == '.':
                moves.append((nx, ny))
            else:
                if (board[nx][ny].islower() and piece.isupper()) or \
                   (board[nx][ny].isupper() and piece.islower()):
                    moves.append((nx, ny))
                break
    return moves

def quin_move(x, y, moves, piece, direction_forward, direction_diagonal):
    rock_bishop_move(x, y, moves, piece, direction_forward)
    rock_bishop_move(x, y, moves, piece, direction_diagonal)

def pawns_move(x , y, direction, moves, attack_direction, piece):

    if 0 <= x + direction[0] < 8:
        if board[x + direction[0]][y] == '.':
            moves.append((x + direction[0] , y))

        for ax, ay in attack_direction:
            nx, ny = x + ax, y + ay
            if 0 <= nx < 8 and 0 <= ny < 8:
                if (board[nx][ny].islower() and piece.isupper()) or \
                   (board[nx][ny].isupper() and piece.islower()):
                    moves.append((nx, ny))

    if (piece == "P" and x == 6) or (piece == "p" and x == 1):
        if board[x + direction[0]][y] == '.' and board[x + 2*direction[0]][y] == '.':
            moves.append((x + 2 * direction[0], y))

def king_night_move(x, y, moves, piece, directions):
    for dx, dy in directions:
        nx, ny = x + dx, y + dy
        if 0 <= nx < 8 and 0 <= ny < 8:
            if board[nx][ny] == '.' or \
               (board[nx][ny].islower() and piece.isupper()) or \
               (board[nx][ny].isupper() and piece.islower()):
                moves.append((nx, ny))

def get_moves(board, x, letter):

    direction_forward = [(1, 0), (0, -1), (-1, 0), (0, 1)]
    direction_diagonal = [(1, 1), (-1, -1), (-1, 1), (1, -1)]
    direction_knight = [(1, 2), (-1, 2), (1, -2), (-1, -2), (2, -1), (2, 1), (-2, 1), (-2, -1)]

    if isinstance(letter, int):
        y = letter
    else:
        y = change_letter(letter)

    moves = []
    piece = board[x][y]
    if piece == ".": 
        return moves

    if piece == "P":
        pawns_move(x, y, (-1, 0), moves, [(-1, -1), (-1, 1)], piece)
    elif piece == "p":
        pawns_move(x, y, (1, 0), moves, [(1, -1), (1, 1)], piece)
    elif piece in ("r", "R"):
        rock_bishop_move(x, y, moves, piece, direction_forward)
    elif piece in ("b", "B"):
        rock_bishop_move(x, y, moves, piece, direction_diagonal)
    elif piece in ("q", "Q"):
        quin_move(x, y, moves, piece, direction_forward, direction_diagonal)
    elif piece in ("n", "N"):
        king_night_move(x, y, moves, piece, direction_knight)
    elif piece in ("k", "K"):
        king_night_move(x, y, moves, piece, direction_forward + direction_diagonal)
    return moves

def filter_legal_moves(moves, current, side_white_flag):

    legal = []
    piece = board[current[0]][current[1]]
    for move in moves:
        captured = board[move[0]][move[1]]
        board[current[0]][current[1]] = "."
        board[move[0]][move[1]] = piece

        if not is_check(side_white_flag):
            legal.append(move)

        board[current[0]][current[1]] = piece
        board[move[0]][move[1]] = captured
    return legal

def enemy_attacks(side_white_flag):

    attacks = set()
    dir_forward = [(1, 0), (0, -1), (-1, 0), (0, 1)]
    dir_diag = [(1, 1), (-1, -1), (-1, 1), (1, -1)]
    dir_knight = [(1, 2), (-1, 2), (1, -2), (-1, -2), (2, -1), (2, 1), (-2, 1), (-2, -1)]

    for x in range(8):
        for y in range(8):
            p = board[x][y]
            if p == ".": 
                continue
            is_enemy = (side_white_flag and p.islower()) or ((not side_white_flag) and p.isupper())
            if not is_enemy: 
                continue

            tmp = []
            if p == "p":
                for ax, ay in [(1, -1), (1, 1)]:
                    nx, ny = x + ax, y + ay
                    if 0 <= nx < 8 and 0 <= ny < 8:
                        attacks.add((nx, ny))
                continue
            if p == "P":
                for ax, ay in [(-1, -1), (-1, 1)]:
                    nx, ny = x + ax, y + ay
                    if 0 <= nx < 8 and 0 <= ny < 8:
                        attacks.add((nx, ny))
                continue

            if p in ("r", "R"):
                rock_bishop_move(x, y, tmp, p, dir_forward)
            elif p in ("b", "B"):
                rock_bishop_move(x, y, tmp, p, dir_diag)
            elif p in ("q", "Q"):
                quin_move(x, y, tmp, p, dir_forward, dir_diag)
            elif p in ("n", "N"):
                king_night_move(x, y, tmp, p, dir_knight)
            elif p in ("k", "K"):
                king_night_move(x, y, tmp, p, dir_forward + dir_diag)

            for cell in tmp:
                attacks.add(cell)
    return attacks

def checkmate(side_white):
    all_moves = []
    for x in range(8):
        for y in range(8):
            if board[x][y] == ".":
                continue
            if side_white and board[x][y].isupper():
                moves = get_moves(board, x, y)
                moves = filter_legal_moves(moves, (x, y), side_white)
                all_moves.extend(moves)
            elif not side_white and board[x][y].islower():
                moves = get_moves(board, x, y)
                moves = filter_legal_moves(moves, (x, y), side_white)
                all_moves.extend(moves)
    return len(all_moves) == 0


def is_check(side_white_flag=True):

    king = "K" if side_white_flag else "k"

    king_pos = None
    for x in range(8):
        for y in range(8):
            if board[x][y] == king:
                king_pos = (x, y)
                break
        if king_pos: break
    if not king_pos:
        return False

    return king_pos in enemy_attacks(side_white_flag)

def print_board(board):
    for row in range(len(board)):
        for col in range(len(board[row])):
            if col == 0:
                print(COL[row], end="  ")
            print(board[row][col], end=" ")
        print()
    print()
    print(f"   {' '.join(ROW)}")
    print()

def change_letter(char):
    if str(char).isdigit():
        for key, val in LETTER_DICT.items():
            if val == int(char):
                return key
    else:
        return LETTER_DICT[char]

def print_moves(moves):
    res = []
    print(moves)
    for move in moves:
        res.append((change_letter(move[1]), move[0] + 1))
    print(res)

def update_board(moves, step, current):
    global board
    piece = board[current[0]][current[1]]
    if step in moves:
        board[current[0]][current[1]] = "."
        board[step[0]][step[1]] = piece
        return True
    return False

def start_game():
    global side_white
    print_board(board)
    while True:
        if side_white:
            print("White")
        else:
            print("Black")
        pos = list(input("Choose your piece: "))
        x = int(pos[1]) - 1
        y = change_letter(pos[0])
        current = (x, y)
        if (board[x][y].isupper() and not side_white) or (board[x][y].islower() and side_white):
            print("You cant move enemy piece!")
        else:
            moves = get_moves(board, x, pos[0])
            moves = filter_legal_moves(moves, current, side_white)

            print_moves(moves)
            if not moves:
                print("No legal moves for this piece.")
                continue

            step = list(input("Your move: "))
            step_cor = (int(step[1]) - 1, change_letter(step[0]))

            if update_board(moves, step_cor, current):
                side_white = not side_white
                if is_check(side_white):
                    if checkmate(side_white):
                        print("Checkmate!")
                        break
                    print("Check!")
                else:
                    if checkmate(side_white):
                        print("Stalemate!")
            else:
                print("invalid move")

            print_board(board)

start_game()
