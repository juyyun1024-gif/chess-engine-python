EMPTY = '.'
import copy
import random

def square_index(file_idx, rank_idx):
    return file_idx + rank_idx * 8

def index_to_file_rank(idx):
    return (idx % 8, idx // 8)

def chess_board():
    board = [[EMPTY]*8 for i in range(8)]
    board[7] = list("rnbqkbnr") # black pieces
    board[6] = ["p"] * 8
    board[0] = list("RNBQKBNR") # white pieces
    board[1] = ["P"] * 8
    return board

def print_board(board):
    for rank in range(7, -1, -1):
        row = ' '.join(board[rank])
        print(f"{rank + 1} {row}")
    print("  a b c d e f g h")

def algebraic_to_coords(sq):
    return ("abcdefgh".index(sq[0]), int(sq[1]) - 1)

def coords_to_algebraic(file_idx, rank_idx):
    FILES = "abcdefgh"
    return FILES[file_idx] + str(rank_idx + 1)

def print_board_coords():
    for rank in range(7, -1, -1):
        for file in range(8):
            sq = coords_to_algebraic(file, rank)
            print(sq, end=' ')
        print()

def move_piece(board, start, dest):
    sfile, srank = algebraic_to_coords(start)
    dfile, drank = algebraic_to_coords(dest)
    board[drank][dfile] = board[srank][sfile]
    board[srank][sfile] = EMPTY
    return board

def isin_bounds(file_idx, rank_idx):
    return 0 <= file_idx <= 7 and 0 <= rank_idx <= 7

def is_white(piece):
    return piece.isupper() and piece != EMPTY

def is_black(piece):
    return piece.islower() and piece != EMPTY

def side_of(piece):
    if is_white(piece):
        return "w"
    elif is_black(piece):
        return "b"
    else:
        return None
    
def opponent(side):
    if side == "w":
        return "b"
    elif side == "b":
        return "w"
    else:
        return None

def gen_pawn(board, f, r, side):
    moves = []
    dir = +1 if side == 'w' else -1
    start_rank = 1 if side == 'w' else 6
    target_r = r + dir
    starget_r = r + dir + dir
    if isin_bounds(f, target_r) and board[target_r][f] == EMPTY:
        if is_promotion_rank(side, target_r):
            moves.append(((f, r), (f, target_r), 'promote'))
        else:
            moves.append(((f, r), (f, target_r)))
    if isin_bounds(f, starget_r) and (r == start_rank) and board[target_r][f] == EMPTY and board[starget_r][f] == EMPTY:
        moves.append(((f, r), (f, starget_r)))
    for df in (-1, +1):
        tf = f + df
        tr = r + dir
        if isin_bounds(tf, tr):
            dest = board[tr][tf]
            if dest != EMPTY and side_of(dest) == opponent(side):
                if is_promotion_rank(side, tr):
                    moves.append(((f, r), (tf, tr), 'promote'))
                else:
                    moves.append(((f,r),(tf,tr)))
    return moves

def gen_knight(board, f, r, side):
    moves = []
    knight_steps = [
        (1, 2), (2, 1),
        (2, -1), (1, -2),
        (-1, -2), (-2, -1),
        (-2, 1), (-1, 2)
    ]

    for df, dr in knight_steps:
        tf = f + df
        tr = r + dr
        if isin_bounds(tf, tr):
            dest = board[tr][tf]
            if dest == EMPTY or side_of(dest) == opponent(side):
                moves.append(((f, r), (tf, tr)))
    return moves

def gen_bishop(board, f, r, side):
    moves = []
    bishop_steps = [
        (1, 1), (1, -1), 
        (-1, 1), (-1, -1)
    ]
    
    for df, dr in bishop_steps:
        tf = f + df
        tr = r + dr
        while isin_bounds(tf, tr):
            dest = board[tr][tf]
            if dest == EMPTY:
                moves.append(((f, r), (tf, tr)))
                tf += df
                tr += dr
                continue
            if side_of(dest) == opponent(side):
                moves.append(((f, r), (tf, tr)))
            break
    return moves

def gen_rook(board, f, r, side):
    moves = []
    rook_steps = [
        (1, 0), (-1, 0), 
        (0, 1), (0, -1)
    ]
    
    for df, dr in rook_steps:
        tf = f + df
        tr = r + dr
        while isin_bounds(tf, tr):
            dest = board[tr][tf]
            if dest == EMPTY:
                moves.append(((f, r), (tf, tr)))
                tf += df
                tr += dr
                continue
            if side_of(dest) == opponent(side):
                moves.append(((f, r), (tf, tr)))
            break
    return moves

def gen_queen(board, f, r, side):
    moves = []
    moves += gen_bishop(board, f, r, side)
    moves += gen_rook(board, f, r, side)
    return moves

def gen_king(board, f, r, side):
    moves = []
    king_steps = [
        (+1,  0), (-1,  0), 
        (0,  +1), (0,  -1),
        (+1, +1), (+1, -1),
        (-1, +1), (-1, -1)
    ]

    for df, dr in king_steps:
        tf = f + df
        tr = r + dr
        if isin_bounds(tf, tr):
            dest = board[tr][tf]
            if dest == EMPTY or side_of(dest) == opponent(side):
                moves.append(((f, r), (tf, tr)))
    return moves

def is_promotion_rank(side, rank_idx):
    if (side == "w" and rank_idx == 7) or (side == "b" and rank_idx == 0):
        return True
    else:
        return False

def gen_moves_for_square(board, f, r):
    moves = []
    piece = board[r][f]
    side = side_of(piece)
    lower_case = piece.lower()
    if lower_case == "p":
        moves = gen_pawn(board, f, r, side)
    elif lower_case == "n":
        moves = gen_knight(board, f, r, side)
    elif lower_case == "b":
        moves = gen_bishop(board, f, r, side)
    elif lower_case == "r":
        moves = gen_rook(board, f, r, side)
    elif lower_case == "q":
        moves = gen_queen(board, f, r, side)
    elif lower_case == "k":
        moves = gen_king(board, f, r, side)
    return moves

def gen_all_moves(board, side):
    moves = []
    for r in range(8):
        for f in range(8):
            piece = board[r][f]
            if side_of(piece) == side:
                moves.extend(gen_moves_for_square(board, f, r))
    return moves

def apply_move(board, move):
    new_board = copy.deepcopy(board)
    start = move[0]
    end = move[1]
    f, r = start
    tf, tr = end
    piece = new_board[r][f]

    if len(move) == 3 and move[2] == 'promote':
        if piece == 'P':
            piece = 'Q'
        elif piece == 'p':
            piece = 'q'
    new_board[tr][tf] = piece
    new_board[r][f] = EMPTY
    return new_board

def square_attacked(board, f, r, by_side):
    # Pawns
    # --- Pawns (look one rank behind the target) ---
    if by_side == 'w':
        # A white pawn on (f±1, r-1) attacks (f, r)
        for tf, tr in [(f-1, r-1), (f+1, r-1)]:
            if isin_bounds(tf, tr) and board[tr][tf] == 'P':
                return True
    else:
        # A black pawn on (f±1, r+1) attacks (f, r)
        for tf, tr in [(f-1, r+1), (f+1, r+1)]:
            if isin_bounds(tf, tr) and board[tr][tf] == 'p':
                return True

    # Knights
    knight_steps = [(1, 2), (2, 1), (2, -1), (1, -2),
                    (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
    knight_char = 'N' if by_side == 'w' else 'n'
    for df, dr in knight_steps:
        tf, tr = f + df, r + dr
        if isin_bounds(tf, tr) and board[tr][tf] == knight_char:
            return True

    # Kings (adjacent)
    king_steps = [(1, 0), (-1, 0), (0, 1), (0, -1),
                  (1, 1), (1, -1), (-1, 1), (-1, -1)]
    king_char = 'K' if by_side == 'w' else 'k'
    for df, dr in king_steps:
        tf, tr = f + df, r + dr
        if isin_bounds(tf, tr) and board[tr][tf] == king_char:
            return True

    # Diagonals: bishops/queens
    diag_dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    bishop_char = 'B' if by_side == 'w' else 'b'
    queen_char = 'Q' if by_side == 'w' else 'q'
    for df, dr in diag_dirs:
        tf, tr = f + df, r + dr
        while isin_bounds(tf, tr):
            piece = board[tr][tf]
            if piece != EMPTY:
                if piece == bishop_char or piece == queen_char:
                    return True
                break
            tf += df
            tr += dr

    # Orthogonals: rooks/queens
    ortho_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    rook_char = 'R' if by_side == 'w' else 'r'
    queen_char = 'Q' if by_side == 'w' else 'q'
    for df, dr in ortho_dirs:
        tf, tr = f + df, r + dr
        while isin_bounds(tf, tr):
            piece = board[tr][tf]
            if piece != EMPTY:
                if piece == rook_char or piece == queen_char:
                    return True
                break
            tf += df
            tr += dr

    return False

def in_check(board, side):
    king_char = 'K' if side == 'w' else 'k'
    kf = kr = None
    for r in range(8):
        for f in range(8):
            if board[r][f] == king_char:
                kf, kr = f, r
                break
        if kf is not None:
            break

    if kf is None:
        return False
    return square_attacked(board, kf, kr, opponent(side))

def move_is_legal(board, move, side):
    """Return True iff applying `move` for `side` does not leave `side` in check."""
    new_board = apply_move(board, move)
    return not in_check(new_board, side)

def gen_legal_moves(board, side):
    """All pseudo-legal moves filtered to only those that keep own king safe."""
    legal = []
    for mv in gen_all_moves(board, side):
        if move_is_legal(board, mv, side):
            legal.append(mv)
    return legal

def has_legal_move(board, side):
    return len(gen_legal_moves(board, side)) > 0

def is_checkmate(board, side):
    return in_check(board, side) and not has_legal_move(board, side)

def is_stalemate(board, side):
    return (not in_check(board, side)) and not has_legal_move(board, side)

# --- FEN helpers ---

def fen_to_board(fen):
    """
    Parse a FEN string and return:
      board: 8x8 list of lists ('.' for empty),
      side_to_move: 'w' or 'b',
      castling_rights: 'KQkq' or '-',
      ep_target: (file, rank) or None,
      halfmove_clock: int,
      fullmove_number: int
    """
    fields = fen.strip().split()
    if len(fields) != 6:
        raise ValueError("FEN must have 6 fields")

    placement, side_to_move, castling_rights, ep_square, halfmove, fullmove = fields

    board = [[EMPTY]*8 for _ in range(8)]
    ranks = placement.split('/')
    if len(ranks) != 8:
        raise ValueError("FEN placement must have 8 ranks")

    for fen_rank_idx, rank_str in enumerate(ranks):
        r = 7 - fen_rank_idx  # FEN rank 8 -> r=7 down to rank 1 -> r=0
        f = 0
        for ch in rank_str:
            if ch.isdigit():
                f += int(ch)
            else:
                if not (0 <= f < 8):
                    raise ValueError("FEN file overflow in rank")
                board[r][f] = ch
                f += 1
        if f != 8:
            raise ValueError("FEN rank does not fill 8 files")

    ep_target = None if ep_square == '-' else algebraic_to_coords(ep_square)

    return (board,
            side_to_move,
            castling_rights,
            ep_target,
            int(halfmove),
            int(fullmove))

def board_to_fen(board, side_to_move='w', castling_rights='-', ep_target=None,
                 halfmove_clock=0, fullmove_number=1):
    """Serialize board + basic fields into a FEN string."""
    ranks_out = []
    for r in range(7, -1, -1):
        empties = 0
        parts = []
        for f in range(8):
            piece = board[r][f]
            if piece == EMPTY:
                empties += 1
            else:
                if empties:
                    parts.append(str(empties))
                    empties = 0
                parts.append(piece)
        if empties:
            parts.append(str(empties))
        ranks_out.append(''.join(parts))

    placement = '/'.join(ranks_out)
    ep_str = '-' if ep_target is None else coords_to_algebraic(*ep_target)
    return f"{placement} {side_to_move} {castling_rights} {ep_str} {halfmove_clock} {fullmove_number}"

# --- Castling helpers ---

def squares_between(a_f, a_r, b_f, b_r):
    """Exclusive squares between two same-rank or same-file squares."""
    squares = []
    df = 0 if a_f == b_f else (1 if b_f > a_f else -1)
    dr = 0 if a_r == b_r else (1 if b_r > a_r else -1)
    f, r = a_f + df, a_r + dr
    while (f, r) != (b_f, b_r):
        squares.append((f, r))
        f += df; r += dr
    return squares

def path_empty(board, squares):
    return all(board[r][f] == EMPTY for f, r in squares)

def path_safe(board, side, squares):
    opp = opponent(side)
    return all(not square_attacked(board, f, r, opp) for f, r in squares)

def king_start(side):
    return (4, 0) if side == 'w' else (4, 7)

def rook_starts(side):
    return ((7, 0), (0, 0)) if side == 'w' else ((7, 7), (0, 7))

def gen_castling_moves(board, side, castling_rights):
    """
    Return castle moves: ((kf,kr),(tf,tr),'castle')
    tf,tr = g-file for kingside, c-file for queenside.
    """
    if not castling_rights or castling_rights == '-':
        return []
    moves = []
    kf, kr = king_start(side)
    king_char = 'K' if side == 'w' else 'k'
    if board[kr][kf] != king_char:
        return []
    if in_check(board, side):
        return []

    ks_rook, qs_rook = rook_starts(side)

    # Kingside
    ks_flag = 'K' if side == 'w' else 'k'
    if ks_flag in castling_rights:
        rf, rr = ks_rook
        if board[rr][rf] in ('R' if side == 'w' else 'r'):
            empty_sqs = squares_between(kf, kr, rf, rr)
            king_swing = [(kf+1, kr), (kf+2, kr)]
            if path_empty(board, empty_sqs) and path_safe(board, side, king_swing):
                moves.append(((kf, kr), (kf+2, kr), 'castle'))

    # Queenside
    qs_flag = 'Q' if side == 'w' else 'q'
    if qs_flag in castling_rights:
        rf, rr = qs_rook
        if board[rr][rf] in ('R' if side == 'w' else 'r'):
            empty_sqs = squares_between(rf, rr, kf, kr)
            king_swing = [(kf-1, kr), (kf-2, kr)]
            if path_empty(board, empty_sqs) and path_safe(board, side, king_swing):
                moves.append(((kf, kr), (kf-2, kr), 'castle'))

    return moves

def gen_en_passant_moves(board, side, ep_target):
    """
    Generate en passant capture moves, tagged with 'ep'.

    Returns a list of moves of the form:
      ((f, r), (tf, tr), 'ep')
    """
    if ep_target is None:
        return []

    ef, er = ep_target
    moves = []

    if side == 'w':
        # White pawn moves up: start square is one rank below ep_target
        start_rank = er - 1
        for df in (-1, +1):
            sf = ef + df
            sr = start_rank
            if not isin_bounds(sf, sr):
                continue
            if board[sr][sf] == 'P':
                # Captured pawn is just "behind" ep square (toward black's side)
                cap_f, cap_r = ef, er - 1
                if isin_bounds(cap_f, cap_r) and board[cap_r][cap_f] == 'p':
                    moves.append(((sf, sr), (ef, er), 'ep'))
    else:  # side == 'b'
        # Black pawn moves down: start square is one rank above ep_target
        start_rank = er + 1
        for df in (-1, +1):
            sf = ef + df
            sr = start_rank
            if not isin_bounds(sf, sr):
                continue
            if board[sr][sf] == 'p':
                # Captured pawn is just "behind" ep square (toward white's side)
                cap_f, cap_r = ef, er + 1
                if isin_bounds(cap_f, cap_r) and board[cap_r][cap_f] == 'P':
                    moves.append(((sf, sr), (ef, er), 'ep'))

    return moves

def gen_legal_moves_with_state(board, side,
                               castling_rights='-',
                               ep_target=None,
                               halfmove_clock=0,
                               fullmove_number=1):
    """
    Legal moves including:
      - normal piece moves (with king-safety)
      - castling
      - en passant captures

    Uses full state for correctness.
    """
    legal = []

    # 1) Normal pseudo-legal moves (no ep, no castle)
    for mv in gen_all_moves(board, side):
        if move_is_legal_with_state(board, mv, side,
                                    castling_rights=castling_rights,
                                    ep_target=ep_target,
                                    halfmove_clock=halfmove_clock,
                                    fullmove_number=fullmove_number):
            legal.append(mv)

    # 2) En passant captures
    for mv in gen_en_passant_moves(board, side, ep_target):
        if move_is_legal_with_state(board, mv, side,
                                    castling_rights=castling_rights,
                                    ep_target=ep_target,
                                    halfmove_clock=halfmove_clock,
                                    fullmove_number=fullmove_number):
            legal.append(mv)

    # 3) Castling
    for mv in gen_castling_moves(board, side, castling_rights):
        if move_is_legal_with_state(board, mv, side,
                                    castling_rights=castling_rights,
                                    ep_target=ep_target,
                                    halfmove_clock=halfmove_clock,
                                    fullmove_number=fullmove_number):
            legal.append(mv)

    return legal

def apply_move_with_state(board, move, side,
                          castling_rights='KQkq',
                          ep_target=None,
                          halfmove_clock=0,
                          fullmove_number=1):
    """
    Apply a move and also update:
      - castling rook movement
      - castling rights (when king/rook moves or rook captured)
      - en passant target (set on a double pawn push; capture included)
      - side to move
      - halfmove clock (for 50-move rule)
      - fullmove number (increments after Black's move)

    Returns:
      (new_board,
       new_side_to_move,
       new_castling_rights,
       new_ep_target,
       new_halfmove_clock,
       new_fullmove_number)
    """
    new_board = copy.deepcopy(board)
    (f, r), (tf, tr), *tags = move
    piece = new_board[r][f]
    captured = new_board[tr][tf]  # piece on destination before move (for rights)

    # --- promotion tag ---
    promote = (len(tags) == 1 and tags[0] == 'promote')
    if promote:
        if piece == 'P':
            moving_piece = 'Q'
        elif piece == 'p':
            moving_piece = 'q'
        else:
            moving_piece = piece
    else:
        moving_piece = piece

    # clear source
    new_board[r][f] = EMPTY

    # convenience helper for castling-rights string
    def strip(cr, flags):
        for fl in flags:
            cr = cr.replace(fl, '')
        return cr

    # --- handle castling rook slide if tagged ---
    if len(tags) == 1 and tags[0] == 'castle':
        # Place king
        new_board[tr][tf] = moving_piece  # king to c/g file

        # Figure side and rook movement from king target file
        if side == 'w' and tr == 0:
            if tf == 6:     # white O-O: rook h1 -> f1
                new_board[0][5] = 'R'
                new_board[0][7] = EMPTY
            elif tf == 2:   # white O-O-O: rook a1 -> d1
                new_board[0][3] = 'R'
                new_board[0][0] = EMPTY
        elif side == 'b' and tr == 7:
            if tf == 6:     # black O-O: rook h8 -> f8
                new_board[7][5] = 'r'
                new_board[7][7] = EMPTY
            elif tf == 2:   # black O-O-O: rook a8 -> d8
                new_board[7][3] = 'r'
                new_board[7][0] = EMPTY

        # King has moved → remove both rights for that side
        if side == 'w':
            castling_rights = strip(castling_rights, 'KQ')
        else:
            castling_rights = strip(castling_rights, 'kq')

        if castling_rights == '':
            castling_rights = '-'

        # state updates
        new_halfmove = halfmove_clock + 1        # castling: non-pawn, non-capture
        new_fullmove = fullmove_number + (1 if side == 'b' else 0)
        new_side = opponent(side)

        # Castling never creates an EP target
        return new_board, new_side, castling_rights, None, new_halfmove, new_fullmove

    # --- handle en passant capture tag (if any) ---
    ep_capture = (len(tags) == 1 and tags[0] == 'ep')
    if ep_capture:
        # Destination (tf,tr) is the ep_target square.
        # Captured pawn is behind that square.
        if side == 'w':
            cap_f, cap_r = tf, tr - 1
        else:  # side == 'b'
            cap_f, cap_r = tf, tr + 1
        captured_piece = new_board[cap_r][cap_f]
        new_board[cap_r][cap_f] = EMPTY
        captured = captured_piece  # treat as capture for halfmove logic

    # --- normal move (incl. promotions and ep after captured removal) ---
    new_board[tr][tf] = moving_piece

    # --- update castling rights due to king/rook movement or rook capture ---

    # If a king moves, that side loses both rights
    if piece == 'K':
        castling_rights = strip(castling_rights, 'KQ')
    elif piece == 'k':
        castling_rights = strip(castling_rights, 'kq')

    # If a rook moves from its original square, remove that right
    if piece == 'R':
        if (f, r) == (7, 0): castling_rights = strip(castling_rights, 'K')
        if (f, r) == (0, 0): castling_rights = strip(castling_rights, 'Q')
    elif piece == 'r':
        if (f, r) == (7, 7): castling_rights = strip(castling_rights, 'k')
        if (f, r) == (0, 7): castling_rights = strip(castling_rights, 'q')

    # If a rook is captured on its original square, remove that right for the captured side
    if captured == 'R':
        if (tf, tr) == (7, 0): castling_rights = strip(castling_rights, 'K')
        if (tf, tr) == (0, 0): castling_rights = strip(castling_rights, 'Q')
    elif captured == 'r':
        if (tf, tr) == (7, 7): castling_rights = strip(castling_rights, 'k')
        if (tf, tr) == (0, 7): castling_rights = strip(castling_rights, 'q')

    if castling_rights == '':
        castling_rights = '-'

    # --- set en passant target square if a pawn double-pushes ---
    new_ep = None
    if piece == 'P' and r == 1 and tr == 3 and f == tf:
        new_ep = (f, 2)
    elif piece == 'p' and r == 6 and tr == 4 and f == tf:
        new_ep = (f, 5)

    # --- halfmove clock ---
    # reset if pawn move or any capture (incl. ep), else +1
    if piece.lower() == 'p' or captured != EMPTY:
        new_halfmove = 0
    else:
        new_halfmove = halfmove_clock + 1

    # --- fullmove number ---
    new_fullmove = fullmove_number + (1 if side == 'b' else 0)

    # --- side to move ---
    new_side = opponent(side)

    return new_board, new_side, castling_rights, new_ep, new_halfmove, new_fullmove

def random_ai_move(board, side,
                   castling_rights='-',
                   ep_target=None,
                   halfmove_clock=0,
                   fullmove_number=1,
                   rng=None):
    """
    Pick a random legal move for `side` given full state.
    Returns a move tuple or None if there are no legal moves.
    """
    moves = gen_legal_moves_with_state(
        board, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number
    )
    if not moves:
        return None
    if rng is None:
        return random.choice(moves)
    else:
        return rng.choice(moves)

def apply_random_ai_move(board, side,
                         castling_rights='-',
                         ep_target=None,
                         halfmove_clock=0,
                         fullmove_number=1,
                         rng=None):
    """
    Have the AI choose a random legal move and apply it with state updates.
    Returns:
      (move, new_board, new_side, new_castling_rights,
       new_ep_target, new_halfmove_clock, new_fullmove_number)

    If there is no legal move (checkmate or stalemate), returns (None, ...).
    """
    mv = random_ai_move(
        board, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number,
        rng=rng
    )
    if mv is None:
        return (None, board, side, castling_rights, ep_target,
                halfmove_clock, fullmove_number)

    nb, ns, ncr, nep, nhm, nfm = apply_move_with_state(
        board, mv, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number
    )
    return mv, nb, ns, ncr, nep, nhm, nfm

# --- Simple evaluation and greedy AI ---

PIECE_VALUES = {
    'p': 1,
    'n': 3,
    'b': 3,
    'r': 5,
    'q': 9,
    'k': 0,   # king's material value doesn't matter for this simple eval
}

def evaluate_material(board):
    """
    Return a simple material score from White's point of view:
      +value for white pieces, -value for black pieces.
    """
    score = 0
    for r in range(8):
        for f in range(8):
            piece = board[r][f]
            if piece == EMPTY:
                continue
            v = PIECE_VALUES.get(piece.lower(), 0)
            if is_white(piece):
                score += v
            elif is_black(piece):
                score -= v
    return score


def greedy_ai_move(board, side,
                   castling_rights='-',
                   ep_target=None,
                   halfmove_clock=0,
                   fullmove_number=1,
                   rng=None):
    """
    Choose a legal move that maximizes material from the current side's perspective.
    One-ply lookahead:
      - generate all legal moves
      - apply each move
      - evaluate_material(new_board)
      - for White: maximize score
      - for Black: minimize score (equivalently, maximize -score)

    If multiple moves tie for best score, pick one at random if rng is given,
    otherwise just take the first.
    """
    legal = gen_legal_moves_with_state(
        board, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number,
    )
    if not legal:
        return None

    best_moves = []
    best_score = None

    for mv in legal:
        new_board, new_side, new_cr, new_ep, new_hm, new_fm = apply_move_with_state(
            board, mv, side,
            castling_rights=castling_rights,
            ep_target=ep_target,
            halfmove_clock=halfmove_clock,
            fullmove_number=fullmove_number,
        )
        score = evaluate_material(new_board)
        # perspective: white wants big score, black wants small score
        perspective = score if side == 'w' else -score

        if best_score is None or perspective > best_score:
            best_score = perspective
            best_moves = [mv]
        elif perspective == best_score:
            best_moves.append(mv)

    if rng is not None and len(best_moves) > 1:
        return rng.choice(best_moves)
    else:
        return best_moves[0]


def apply_greedy_ai_move(board, side,
                         castling_rights='-',
                         ep_target=None,
                         halfmove_clock=0,
                         fullmove_number=1,
                         rng=None):
    """
    Convenience: pick a greedy move and apply it, returning updated state.
    Returns (new_board, new_side, new_castling_rights, new_ep_target,
             new_halfmove_clock, new_fullmove_number, chosen_move)
    If there is no legal move, returns (board, side, ..., None).
    """
    mv = greedy_ai_move(
        board, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number,
        rng=rng,
    )
    if mv is None:
        return (board, side, castling_rights, ep_target,
                halfmove_clock, fullmove_number, None)

    new_board, new_side, new_cr, new_ep, new_hm, new_fm = apply_move_with_state(
        board, mv, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number,
    )
    return new_board, new_side, new_cr, new_ep, new_hm, new_fm, mv


def move_is_legal_with_state(board, move, side,
                             castling_rights='-',
                             ep_target=None,
                             halfmove_clock=0,
                             fullmove_number=1):
    """
    Like move_is_legal, but uses apply_move_with_state and full state
    (needed for en passant correctness).
    """
    new_board, new_side, new_cr, new_ep, new_hm, new_fm = apply_move_with_state(
        board,
        move,
        side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number
    )
    # Check that the moving side's king is not in check after the move
    return not in_check(new_board, side)

def castle_move_tuple(side, which):  # which in {'king', 'queen'}
    kf, kr = (4, 0) if side == 'w' else (4, 7)
    tf = 6 if which == 'king' else 2
    return ((kf, kr), (tf, kr), 'castle')


# testings

# if __name__ == "__main__":
#     assert square_index(0, 0) == 0    # a1
#     assert square_index(7, 0) == 7    # h1
#     assert square_index(0, 7) == 56   # a8
#     assert square_index(7, 7) == 63   # h8

#     assert index_to_file_rank(0) == (0, 0)
#     assert index_to_file_rank(63) == (7, 7)
#     assert index_to_file_rank(7) == (7, 0)
#     board = chess_board()
#     print_board(board)
#     print(algebraic_to_coords("e1"))
#     print(coords_to_algebraic(4, 0))
#     print_board_coords()
#     board = move_piece(board, "e2", "e3")
#     print_board(board)