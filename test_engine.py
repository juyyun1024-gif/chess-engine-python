import unittest
import random

from chess_project import (
    EMPTY,
    square_index,
    index_to_file_rank,
    chess_board,
    algebraic_to_coords,
    coords_to_algebraic,
    isin_bounds,
    is_white,
    is_black,
    side_of,
    opponent,
    is_promotion_rank,
    gen_pawn,
    gen_knight,
    gen_bishop,
    gen_rook,
    gen_queen,
    gen_king,
    gen_moves_for_square,
    square_attacked,
    in_check,
    apply_move,
    gen_legal_moves,
    move_is_legal,
    is_checkmate,
    is_stalemate,
    has_legal_move,
    fen_to_board,
    board_to_fen,
    gen_castling_moves,
    gen_legal_moves_with_state,
    apply_move_with_state,
    random_ai_move,
    apply_random_ai_move,
    evaluate_material,
    greedy_ai_move,
    apply_greedy_ai_move
)

class TestHelpers(unittest.TestCase):
    def test_square_index_and_inverse(self):
        # a1 -> (0,0) -> 0
        self.assertEqual(square_index(0,0), 0)
        self.assertEqual(index_to_file_rank(0), (0,0))

        # h1 -> (7,0) -> 7
        self.assertEqual(square_index(7,0), 7)
        self.assertEqual(index_to_file_rank(7), (7,0))

        # a8 -> (0,7) -> 56
        self.assertEqual(square_index(0,7), 56)
        self.assertEqual(index_to_file_rank(56), (0,7))

        # h8 -> (7,7) -> 63
        self.assertEqual(square_index(7,7), 63)
        self.assertEqual(index_to_file_rank(63), (7,7))

    def test_algebraic_and_coords(self):
        self.assertEqual(algebraic_to_coords("a1"), (0,0))
        self.assertEqual(algebraic_to_coords("h8"), (7,7))
        self.assertEqual(coords_to_algebraic(4,0), "e1")
        self.assertEqual(coords_to_algebraic(0,7), "a8")

    def test_isin_bounds(self):
        self.assertTrue(isin_bounds(0,0))
        self.assertTrue(isin_bounds(7,7))
        self.assertFalse(isin_bounds(-1,0))
        self.assertFalse(isin_bounds(0,8))
        self.assertFalse(isin_bounds(99,99))

    def test_color_helpers(self):
        self.assertTrue(is_white("Q"))
        self.assertFalse(is_white("q"))
        self.assertFalse(is_white(EMPTY))

        self.assertTrue(is_black("q"))
        self.assertFalse(is_black("Q"))
        self.assertFalse(is_black(EMPTY))

        self.assertEqual(side_of("R"), "w")
        self.assertEqual(side_of("p"), "b")
        self.assertIsNone(side_of("."))

        self.assertEqual(opponent("w"), "b")
        self.assertEqual(opponent("b"), "w")
        self.assertIsNone(opponent(None))

    def test_is_promotion_rank(self):
        # white promotes when landing ON rank 7
        self.assertFalse(is_promotion_rank("w", 6))
        self.assertTrue(is_promotion_rank("w", 7))

        # black promotes when landing ON rank 0
        self.assertFalse(is_promotion_rank("b", 1))
        self.assertTrue(is_promotion_rank("b", 0))


class TestBoardSetup(unittest.TestCase):
    def test_chess_board_shape(self):
        b = chess_board()
        self.assertEqual(len(b), 8)
        for row in b:
            self.assertEqual(len(row), 8)

    def test_white_back_rank(self):
        b = chess_board()
        # rank 0 should be white major pieces
        self.assertEqual("".join(b[0]), "RNBQKBNR")

    def test_white_pawns_rank(self):
        b = chess_board()
        self.assertEqual(b[1], ["P"]*8)

    def test_black_back_rank(self):
        b = chess_board()
        # rank 7 should be black major pieces
        self.assertEqual("".join(b[7]), "rnbqkbnr")

    def test_black_pawns_rank(self):
        b = chess_board()
        # NOTE: your current code overwrites rank 6 with white pawns,
        # so this test is EXPECTED TO FAIL right now.
        # A correct board would be ["p"]*8 here.
        self.assertEqual(b[6], ["p"]*8)


class TestPawnMoves(unittest.TestCase):
    def test_white_pawn_forward_and_double(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[1][4] = "P"  # white pawn on rank 1, file 4
        moves = gen_pawn(b, 4, 1, 'w')
        self.assertIn(((4,1),(4,2)), moves)  # 1-step
        self.assertIn(((4,1),(4,3)), moves)  # 2-step

    def test_white_pawn_blocked(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[1][4] = "P"
        b[2][4] = "X"  # block directly in front
        moves = gen_pawn(b, 4, 1, 'w')
        self.assertNotIn(((4,1),(4,2)), moves)
        self.assertNotIn(((4,1),(4,3)), moves)

    def test_white_pawn_capture_and_promotion(self):
        b = [[EMPTY]*8 for _ in range(8)]
        # White pawn on rank 6, can move to rank 7 and promote
        b[6][4] = "P"
        # enemy diagonals on promotion row
        b[7][3] = "p"
        b[7][5] = "p"
        moves = gen_pawn(b, 4, 6, 'w')

        # forward promotion
        self.assertIn(((4,6),(4,7),'promote'), moves)

        # diagonal capture promotions
        self.assertIn(((4,6),(3,7),'promote'), moves)
        self.assertIn(((4,6),(5,7),'promote'), moves)

    def test_black_pawn_forward_and_double(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[6][4] = "p"  # black pawn on rank 6
        moves = gen_pawn(b, 4, 6, 'b')
        self.assertIn(((4,6),(4,5)), moves)  # 1-step
        self.assertIn(((4,6),(4,4)), moves)  # 2-step

    def test_black_pawn_promotion(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[1][4] = "p"
        # white blockers to capture on last rank
        b[0][3] = "P"
        b[0][5] = "P"
        moves = gen_pawn(b, 4, 1, 'b')

        # forward promotion
        self.assertIn(((4,1),(4,0),'promote'), moves)

        # diagonal capture promotions
        self.assertIn(((4,1),(3,0),'promote'), moves)
        self.assertIn(((4,1),(5,0),'promote'), moves)

class TestKnightMoves(unittest.TestCase):
    def test_knight_moves_empty_board(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "N"  # white knight at (4,4)
        moves = gen_knight(b, 4, 4, 'w')

        expected_dests = {
            (5,6),(6,5),(6,3),(5,2),
            (3,2),(2,3),(2,5),(3,6)
        }
        actual_dests = { m[1] for m in moves }
        self.assertTrue(expected_dests.issubset(actual_dests))

    def test_knight_cannot_capture_own(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "N"
        b[6][5] = "B"   # white piece there
        b[5][6] = "B"  # blocks (6,5)
        moves = gen_knight(b, 4, 4, 'w')
        self.assertNotIn(((4,4),(5,6)), moves)  # (df=+1,dr=+2) -> (5,6)
        # Wait, careful: (4,4)->(6,5) is (df=+2,dr=+1)
        self.assertNotIn(((4,4),(6,5)), moves)


class TestSlidingMoves(unittest.TestCase):
    def test_bishop_slides_until_block(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[3][3] = "B"      # bishop at (3,3)
        b[5][5] = "p"      # enemy along diag
        b[1][5] = "P"      # own piece off-diagonal (shouldn't matter unless hit)

        moves = gen_bishop(b, 3, 3, 'w')

        # bishop can go (4,4), (5,5) but should stop after capturing (5,5)
        self.assertIn(((3,3),(4,4)), moves)
        self.assertIn(((3,3),(5,5)), moves)
        self.assertNotIn(((3,3),(6,6)), moves)  # cannot move past capture

    def test_rook_slides_until_block(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "R"
        b[4][6] = "p"   # enemy to the right
        b[4][2] = "P"   # own piece to the left (blocks)

        moves = gen_rook(b, 4, 4, 'w')

        # right: can move (5,4), (6,4) capture, then stop
        self.assertIn(((4,4),(5,4)), moves)
        self.assertIn(((4,4),(6,4)), moves)
        self.assertNotIn(((4,4),(7,4)), moves)  # can't go past enemy

        # # left: cannot move onto or past own piece at (2,4)
        # self.assertNotIn(((4,4),(3,4)), moves)  # wait check coords careful:
        # self.assertNotIn(((4,4),(2,4)), moves)  # blocked by own piece at (2,4)
        # # (4,4) left 1 is (3,4). that's still before own block at (2,4), so this SHOULD be allowed.
        # # let's assert correctly:

        self.assertIn(((4,4),(3,4)), moves)    # square to the left is empty
        self.assertNotIn(((4,4),(2,4)), moves) # blocked by own piece at (2,4)

    def test_queen_is_union_of_bishop_and_rook(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "Q"
        b[4][6] = "p"   # rook-like capture
        b[6][6] = "p"   # bishop-like capture further out

        q_moves = gen_queen(b, 4, 4, 'w')
        r_moves = gen_rook(b, 4, 4, 'w')
        b_moves = gen_bishop(b, 4, 4, 'w')

        for mv in r_moves:
            self.assertIn(mv, q_moves)
        for mv in b_moves:
            self.assertIn(mv, q_moves)


class TestKingMoves(unittest.TestCase):
    def test_king_single_step(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "K"
        moves = gen_king(b, 4, 4, 'w')

        expected_dests = {
            (5,4),(3,4),(4,5),(4,3),
            (5,5),(5,3),(3,5),(3,3)
        }
        actual_dests = { m[1] for m in moves }
        self.assertTrue(expected_dests.issubset(actual_dests))

    def test_king_cannot_capture_own_piece(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "K"
        b[5][5] = "Q"  # same side
        moves = gen_king(b, 4, 4, 'w')
        self.assertNotIn(((4,4),(5,5)), moves)

    def test_king_can_capture_enemy_piece(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "K"
        b[5][5] = "q"  # enemy
        moves = gen_king(b, 4, 4, 'w')
        self.assertIn(((4,4),(5,5)), moves)


class TestDispatcher(unittest.TestCase):
    def test_dispatcher_calls_correct_generator(self):
        # put a white knight somewhere, make sure dispatcher returns its moves
        b = [[EMPTY]*8 for _ in range(8)]
        b[4][4] = "N"
        moves_direct = gen_knight(b, 4, 4, 'w')
        moves_dispatch = gen_moves_for_square(b, 4, 4)
        self.assertEqual(sorted(moves_direct), sorted(moves_dispatch))

    def test_dispatcher_empty_square(self):
        b = [[EMPTY]*8 for _ in range(8)]
        self.assertEqual(gen_moves_for_square(b, 3, 3), [])

    def test_dispatcher_black_piece(self):
        b = [[EMPTY]*8 for _ in range(8)]
        b[2][5] = "b"  # black bishop
        moves_direct = gen_bishop(b, 5, 2, 'b')
        moves_dispatch = gen_moves_for_square(b, 5, 2)
        self.assertEqual(sorted(moves_direct), sorted(moves_dispatch))

class TestAttacksAndCheck(unittest.TestCase):
    def empty_board(self):
        return [[EMPTY]*8 for _ in range(8)]

    def place(self, b, f, r, piece):
        b[r][f] = piece
        return b

    # --- Pawn attack direction (catches the original bug) ---
    def test_white_pawn_attacks_up(self):
        b = self.empty_board()
        # black king e5
        self.place(b, 4, 4, 'k')
        # white pawn d4 should attack e5
        self.place(b, 3, 3, 'P')
        self.assertTrue(square_attacked(b, 4, 4, 'w'))

    def test_white_pawn_does_not_attack_down(self):
        b = self.empty_board()
        # black king e5
        self.place(b, 4, 4, 'k')
        # white pawn d6 does NOT attack e5 (it attacks e7/c7)
        self.place(b, 3, 5, 'P')
        self.assertFalse(square_attacked(b, 4, 4, 'w'))

    def test_black_pawn_attacks_down(self):
        b = self.empty_board()
        # white king e5
        self.place(b, 4, 4, 'K')
        # black pawn d6 should attack e5
        self.place(b, 3, 5, 'p')
        self.assertTrue(square_attacked(b, 4, 4, 'b'))

    # --- Knights ---
    def test_knight_attacks_l_shape(self):
        b = self.empty_board()
        self.place(b, 4, 4, 'K')   # white king e5
        self.place(b, 5, 6, 'n')   # black knight f7
        self.assertTrue(square_attacked(b, 4, 4, 'b'))

    # --- Sliding pieces with blockers ---
    def test_bishop_blocked(self):
        b = self.empty_board()
        self.place(b, 4, 4, 'K')   # e5
        self.place(b, 7, 7, 'b')   # h8 bishop aimed at e5
        self.assertTrue(square_attacked(b, 4, 4, 'b'))  # clear diagonal

        # add blocker on g7 (6,6), should stop attack
        self.place(b, 6, 6, 'P')
        self.assertFalse(square_attacked(b, 4, 4, 'b'))

    def test_rook_blocked(self):
        b = self.empty_board()
        self.place(b, 4, 0, 'K')   # e1
        self.place(b, 4, 7, 'r')   # e8 rook: open file => attack
        self.assertTrue(square_attacked(b, 4, 0, 'b'))

        # add blocker at e4 (4,3) -> no attack now
        self.place(b, 4, 3, 'P')
        self.assertFalse(square_attacked(b, 4, 0, 'b'))

    # --- Kings adjacency ---
    def test_king_adjacent_attack(self):
        b = self.empty_board()
        self.place(b, 4, 4, 'K')
        self.place(b, 5, 5, 'k')
        self.assertTrue(square_attacked(b, 4, 4, 'b'))

    # --- in_check smoke tests ---
    def test_in_check_open_file_rook(self):
        b = self.empty_board()
        self.place(b, 4, 0, 'K')   # e1
        self.place(b, 4, 7, 'r')   # e8
        self.assertTrue(in_check(b, 'w'))
        # block with white pawn at e4 (4,3)
        self.place(b, 4, 3, 'P')
        self.assertFalse(in_check(b, 'w'))

    def test_in_check_starting_position_is_safe(self):
        b = chess_board()
        self.assertFalse(in_check(b, 'w'))
        self.assertFalse(in_check(b, 'b'))

class TestLegalityFiltering(unittest.TestCase):
    def empty_board(self):
        return [[EMPTY]*8 for _ in range(8)]
    def place(self, b, f, r, piece):
        b[r][f] = piece; return b

    def test_illegal_due_to_discovered_check(self):
        # Position: white king e1, white rook e2; black rook e8.
        # The white rook on e2 is pinned; moving it off e-file is illegal.
        b = self.empty_board()
        self.place(b, 4, 0, 'K')   # e1
        self.place(b, 4, 1, 'R')   # e2 (pinned)
        self.place(b, 4, 7, 'r')   # e8
        # Pseudo-legal rook moves include (e2 -> a2), but it's illegal.
        pseudo = gen_rook(b, 4, 1, 'w')
        self.assertIn(((4,1),(0,1)), pseudo)          # sanity: exists pseudo
        self.assertFalse(move_is_legal(b, ((4,1),(0,1)), 'w'))  # but illegal

        legal = gen_legal_moves(b, 'w')
        self.assertNotIn(((4,1),(0,1)), legal)        # filtered out

    def test_must_block_or_move_king_when_in_check(self):
        # Black rook gives check on e-file; only legal is block with a white rook.
        b = self.empty_board()
        self.place(b, 4, 0, 'K')   # e1
        self.place(b, 4, 7, 'r')   # e8 checking down the file
        self.place(b, 4, 1, 'R')   # e2 can block
        legal = gen_legal_moves(b, 'w')
        self.assertIn(((4,1),(4,2)), legal)  # e2->e3 blocks check
        # Moving the rook sideways should be illegal (discovered check)
        self.assertNotIn(((4,1),(5,1)), legal)
        # And moving a random non-king piece elsewhere isn’t allowed (none exist)

    def test_king_moves_cannot_step_into_check(self):
        # Black rook on e8; white king tries to move into attacked squares.
        b = self.empty_board()
        self.place(b, 4, 0, 'K')   # e1
        self.place(b, 4, 7, 'r')   # e8 controlling e-file
        legal = gen_legal_moves(b, 'w')
        # e1->e2 is illegal (still on attacked file)
        self.assertNotIn(((4,0),(4,1)), legal)
        # But e1->d1 or e1->f1 should be legal (not attacked)
        self.assertIn(((4,0),(3,0)), legal)
        self.assertIn(((4,0),(5,0)), legal)

class TestEndStates(unittest.TestCase):
    def empty(self):
        return [[EMPTY]*8 for _ in range(8)]
    def place(self, b, f, r, p):
        b[r][f] = p; return b

    def test_not_mate_in_startpos(self):
        b = chess_board()
        self.assertFalse(is_checkmate(b, 'w'))
        self.assertFalse(is_checkmate(b, 'b'))
        self.assertFalse(is_stalemate(b, 'w'))
        self.assertFalse(is_stalemate(b, 'b'))
        self.assertTrue(has_legal_move(b, 'w'))
        self.assertTrue(has_legal_move(b, 'b'))

    def test_simple_checkmate_pattern(self):
        # Smothered-ish: white king cornered, two black rooks deliver mate
        b = self.empty()
        self.place(b, 0, 0, 'K')      # a1
        self.place(b, 0, 2, 'r')      # a3
        self.place(b, 2, 0, 'r')      # c1
        # block escape squares with black king coverage
        self.place(b, 2, 2, 'k')      # c3 (guards b2, b3, c2)
        self.assertTrue(in_check(b, 'w'))
        self.assertTrue(is_checkmate(b, 'w'))

    def test_simple_stalemate_pattern(self):
        # White king cornered, not in check, no legal moves
        b = self.empty()
        self.place(b, 0, 0, 'K')      # a1
        self.place(b, 2, 1, 'k')      # c2
        self.place(b, 1, 2, 'q')      # b3
        self.assertFalse(in_check(b, 'w'))
        self.assertTrue(is_stalemate(b, 'w'))

class TestFEN(unittest.TestCase):
    def test_startpos_roundtrip(self):
        start_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        b, stm, cr, ep, hm, fm = fen_to_board(start_fen)
        self.assertEqual(b[0][0], 'R')   # a1
        self.assertEqual(b[1][4], 'P')   # e2
        self.assertEqual(b[6][0], 'p')   # a7
        self.assertEqual(b[7][4], 'k')   # e8
        self.assertEqual(stm, 'w'); self.assertEqual(cr, 'KQkq')
        self.assertIsNone(ep); self.assertEqual(hm, 0); self.assertEqual(fm, 1)

        fen_out = board_to_fen(b, stm, cr, ep, hm, fm)
        self.assertTrue(fen_out.startswith("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR "))

    def test_custom_position_roundtrip(self):
        custom = "r3k2r/6pp/2p5/8/3Q4/8/6PP/6K1 b kq c6 12 34"
        b, stm, cr, ep, hm, fm = fen_to_board(custom)
        self.assertEqual(stm, 'b'); self.assertEqual(cr, 'kq')
        self.assertEqual(ep, (2,5))  # c6
        fen_out = board_to_fen(b, stm, cr, ep, hm, fm)
        self.assertTrue(fen_out.startswith("r3k2r/6pp/2p5/8/3Q4/8/6PP/6K1 "))

class TestCastling(unittest.TestCase):
    def empty(self): return [[EMPTY]*8 for _ in range(8)]
    def place(self, b, f, r, p): b[r][f] = p; return b

    def test_kingside_castle_ok(self):
        b = self.empty()
        self.place(b, 4, 0, 'K'); self.place(b, 7, 0, 'R')
        rights = 'K'
        self.assertIn(((4,0),(6,0),'castle'), gen_castling_moves(b, 'w', rights))
        self.assertIn(((4,0),(6,0),'castle'), gen_legal_moves_with_state(b, 'w', rights))

    def test_kingside_blocked(self):
        b = self.empty()
        self.place(b, 4, 0, 'K'); self.place(b, 7, 0, 'R'); self.place(b, 5, 0, 'N')
        rights = 'K'
        self.assertNotIn(((4,0),(6,0),'castle'), gen_castling_moves(b, 'w', rights))

    def test_kingside_through_check_illegal(self):
        b = self.empty()
        self.place(b, 4, 0, 'K'); self.place(b, 7, 0, 'R')
        self.place(b, 5, 7, 'r')  # black rook attacking f-file
        rights = 'K'
        self.assertNotIn(((4,0),(6,0),'castle'), gen_castling_moves(b, 'w', rights))

    def test_queenside_castle_ok(self):
        b = self.empty()
        self.place(b, 4, 0, 'K'); self.place(b, 0, 0, 'R')
        rights = 'Q'
        self.assertIn(((4,0),(2,0),'castle'), gen_castling_moves(b, 'w', rights))

class TestApplyMoveWithState(unittest.TestCase):
    def empty(self): return [[EMPTY]*8 for _ in range(8)]
    def place(self, b, f, r, p): b[r][f] = p; return b

    def test_apply_kingside_castle_moves_rook_and_clears_rights(self):
        b = self.empty()
        self.place(b, 4, 0, 'K')
        self.place(b, 7, 0, 'R')
        mv = ((4,0),(6,0),'castle')

        nb, side2, cr, ep, hm, fm = apply_move_with_state(
            b, mv, 'w', castling_rights='KQ',
            ep_target=None, halfmove_clock=0, fullmove_number=1
        )

        self.assertEqual(nb[0][6], 'K')  # king on g1
        self.assertEqual(nb[0][5], 'R')  # rook on f1
        self.assertEqual(nb[0][4], EMPTY)
        self.assertEqual(nb[0][7], EMPTY)
        self.assertEqual(cr, '-')        # both rights cleared
        self.assertIsNone(ep)

        # state updates
        self.assertEqual(side2, 'b')     # side to move flips
        self.assertEqual(hm, 1)          # castling is non-capture, non-pawn
        self.assertEqual(fm, 1)          # white moved, so fullmove stays 1

    def test_rights_removed_when_rook_moves_or_captured(self):
        # White rooks a1/h1; rights KQ. Move rook from h1 -> h2 removes 'K'.
        b = self.empty()
        self.place(b, 4, 0, 'K')
        self.place(b, 7, 0, 'R')
        self.place(b, 0, 0, 'R')

        nb, side2, cr, ep, hm, fm = apply_move_with_state(
            b, ((7,0),(7,1)), 'w',
            castling_rights='KQ',
            ep_target=None, halfmove_clock=0, fullmove_number=1
        )
        self.assertEqual(cr, 'Q')        # kingside right dropped
        self.assertEqual(side2, 'b')
        self.assertEqual(hm, 1)          # rook move, no capture, non-pawn
        self.assertEqual(fm, 1)

        # If a rook on a8 is captured, remove 'q'
        b2 = self.empty()
        self.place(b2, 0, 7, 'r')  # black queenside rook
        self.place(b2, 0, 6, 'Q')  # white queen captures a8 from a7

        nb2, side3, cr2, ep2, hm2, fm2 = apply_move_with_state(
            b2, ((0,6),(0,7)), 'w',
            castling_rights='kq',
            ep_target=None, halfmove_clock=5, fullmove_number=10
        )
        self.assertEqual(cr2, 'k')       # 'q' removed
        self.assertEqual(side3, 'b')
        self.assertEqual(hm2, 0)         # capture resets halfmove
        self.assertEqual(fm2, 10)        # white moved, fullmove same

    def test_halfmove_resets_on_pawn_move(self):
        b = self.empty()
        self.place(b, 4, 1, 'P')  # white pawn e2

        nb, side2, cr, ep, hm, fm = apply_move_with_state(
            b, ((4,1),(4,3)), 'w',  # double push e2->e4
            castling_rights='KQkq',
            ep_target=None,
            halfmove_clock=7,
            fullmove_number=3
        )
        # pawn move → halfmove resets; EP target set
        self.assertEqual(hm, 0)
        self.assertEqual(ep, (4,2))      # e3 as EP target
        self.assertEqual(side2, 'b')
        self.assertEqual(fm, 3)          # white moved

    def test_fullmove_increments_after_black_move(self):
        b = self.empty()
        self.place(b, 4, 6, 'p')  # black pawn e7

        nb, side2, cr, ep, hm, fm = apply_move_with_state(
            b, ((4,6),(4,4)), 'b',  # e7->e5
            castling_rights='KQkq',
            ep_target=None,
            halfmove_clock=0,
            fullmove_number=5
        )
        # black moved: fullmove increments
        self.assertEqual(side2, 'w')
        self.assertEqual(fm, 6)
        self.assertEqual(hm, 0)          # pawn move
        self.assertEqual(ep, (4,5))      # e6 as EP target

class TestEnPassant(unittest.TestCase):
    def empty(self):
        return [[EMPTY]*8 for _ in range(8)]

    def place(self, b, f, r, p):
        b[r][f] = p
        return b

    def test_white_can_capture_en_passant(self):
        # Position:
        #   White pawn on d5 (3,4)
        #   Black pawn on e7 (4,6) about to play e7->e5
        b = self.empty()
        self.place(b, 3, 4, 'P')   # d5
        self.place(b, 4, 6, 'p')   # e7

        # Black double-push e7->e5, creating ep target e6 (4,5)
        b2, side2, cr2, ep2, hm2, fm2 = apply_move_with_state(
            b,
            ((4,6), (4,4)),         # e7 -> e5
            'b',
            castling_rights='-',
            ep_target=None,
            halfmove_clock=0,
            fullmove_number=1
        )

        self.assertEqual(side2, 'w')
        self.assertEqual(ep2, (4,5))    # e6 as ep target

        # Now white should have d5xe6 en passant: (3,4) -> (4,5), 'ep'
        moves = gen_legal_moves_with_state(
            b2, 'w',
            castling_rights=cr2,
            ep_target=ep2,
            halfmove_clock=hm2,
            fullmove_number=fm2
        )
        self.assertIn(((3,4),(4,5),'ep'), moves)

        # Apply the en passant move
        b3, side3, cr3, ep3, hm3, fm3 = apply_move_with_state(
            b2,
            ((3,4),(4,5),'ep'),
            'w',
            castling_rights=cr2,
            ep_target=ep2,
            halfmove_clock=hm2,
            fullmove_number=fm2
        )

        # The capturing pawn ends up on e6 (4,5)
        self.assertEqual(b3[5][4], 'P')
        # The black pawn that was on e5 (4,4) is removed
        self.assertEqual(b3[4][4], EMPTY)
        # EP target cleared
        self.assertIsNone(ep3)
        # Halfmove clock reset due to capture
        self.assertEqual(hm3, 0)
        # Side to move is now black
        self.assertEqual(side3, 'b')

    def test_black_can_capture_en_passant(self):
        # Position:
        #   Black pawn on d4 (3,3)
        #   White pawn on e2 (4,1) about to play e2->e4
        b = self.empty()
        self.place(b, 3, 3, 'p')   # d4
        self.place(b, 4, 1, 'P')   # e2

        # White double-push e2->e4, creating ep target e3 (4,2)
        b2, side2, cr2, ep2, hm2, fm2 = apply_move_with_state(
            b,
            ((4,1), (4,3)),         # e2 -> e4
            'w',
            castling_rights='-',
            ep_target=None,
            halfmove_clock=0,
            fullmove_number=1
        )

        self.assertEqual(side2, 'b')
        self.assertEqual(ep2, (4,2))    # e3 as ep target

        # Now black should have d4xe3 en passant: (3,3) -> (4,2), 'ep'
        moves = gen_legal_moves_with_state(
            b2, 'b',
            castling_rights=cr2,
            ep_target=ep2,
            halfmove_clock=hm2,
            fullmove_number=fm2
        )
        self.assertIn(((3,3),(4,2),'ep'), moves)

        # Apply the en passant move
        b3, side3, cr3, ep3, hm3, fm3 = apply_move_with_state(
            b2,
            ((3,3),(4,2),'ep'),
            'b',
            castling_rights=cr2,
            ep_target=ep2,
            halfmove_clock=hm2,
            fullmove_number=fm2
        )

        # The capturing pawn ends up on e3 (4,2)
        self.assertEqual(b3[2][4], 'p')
        # The white pawn that was on e4 (4,3) is removed
        self.assertEqual(b3[3][4], EMPTY)
        # EP target cleared
        self.assertIsNone(ep3)
        # Halfmove clock reset due to capture
        self.assertEqual(hm3, 0)
        # Side to move is now white
        self.assertEqual(side3, 'w')

    def test_no_en_passant_without_ep_target(self):
        # Same pawn layout, but no ep_target set -> no 'ep' moves
        b = self.empty()
        self.place(b, 3, 4, 'P')   # d5
        self.place(b, 4, 4, 'p')   # e5 (as if it moved single step earlier)

        moves = gen_legal_moves_with_state(
            b, 'w',
            castling_rights='-',
            ep_target=None,
            halfmove_clock=0,
            fullmove_number=1
        )
        self.assertNotIn(((3,4),(4,5),'ep'), moves)

class TestRandomAI(unittest.TestCase):
    def test_random_ai_picks_legal_move_in_startpos(self):
        start_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        b, stm, cr, ep, hm, fm = fen_to_board(start_fen)

        rng = random.Random(123)
        mv = random_ai_move(b, stm, cr, ep, hm, fm, rng=rng)

        legal = gen_legal_moves_with_state(
            b, stm,
            castling_rights=cr,
            ep_target=ep,
            halfmove_clock=hm,
            fullmove_number=fm
        )
        self.assertIsNotNone(mv)
        self.assertIn(mv, legal)

    def test_apply_random_ai_move_updates_side_and_state(self):
        start_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        b, stm, cr, ep, hm, fm = fen_to_board(start_fen)

        rng = random.Random(42)
        mv, nb, ns, ncr, nep, nhm, nfm = apply_random_ai_move(
            b, stm, cr, ep, hm, fm, rng=rng
        )

        self.assertIsNotNone(mv)
        self.assertEqual(ns, 'b')   # side to move flips
        self.assertEqual(nfm, 1)    # white moved, fullmove stays 1

    def test_random_ai_returns_none_when_no_legal_moves(self):
        # Same mated pattern as earlier
        b = [[EMPTY]*8 for _ in range(8)]
        b[0][0] = 'K'
        b[2][0] = 'r'
        b[0][2] = 'r'
        b[2][2] = 'k'

        rng = random.Random(7)
        mv = random_ai_move(b, 'w', castling_rights='-', ep_target=None,
                            halfmove_clock=0, fullmove_number=1, rng=rng)
        self.assertIsNone(mv)

class TestEvaluation(unittest.TestCase):
    def empty(self):
        return [[EMPTY]*8 for _ in range(8)]

    def place(self, b, f, r, p):
        b[r][f] = p
        return b

    def test_startpos_is_materially_even(self):
        b = chess_board()
        self.assertEqual(evaluate_material(b), 0)

    def test_simple_material_difference(self):
        b = self.empty()
        # white queen vs black rook
        self.place(b, 0, 0, 'Q')
        self.place(b, 7, 7, 'r')
        score = evaluate_material(b)
        # queen (9) - rook (5) = +4 for white
        self.assertEqual(score, 4)

    def test_symmetric_position_zero(self):
        b = self.empty()
        self.place(b, 0, 0, 'Q')
        self.place(b, 7, 7, 'q')  # same piece for black
        self.assertEqual(evaluate_material(b), 0)


class TestGreedyAI(unittest.TestCase):
    def empty(self):
        return [[EMPTY]*8 for _ in range(8)]

    def place(self, b, f, r, p):
        b[r][f] = p
        return b

    def test_white_prefers_capturing_more_valuable_piece(self):
        # White queen can capture either a pawn or a rook.
        # Greedy AI should choose capturing the rook.
        b = self.empty()
        # White queen on d4 (3,3)
        self.place(b, 3, 3, 'Q')
        # Black pawn on d5 (3,4) and black rook on d6 (3,5)
        self.place(b, 3, 4, 'p')
        self.place(b, 3, 2, 'r')

        rights = '-'
        ep = None
        hm = 0
        fm = 1

        mv = greedy_ai_move(
            b, 'w',
            castling_rights=rights,
            ep_target=ep,
            halfmove_clock=hm,
            fullmove_number=fm,
            rng=None
        )
        # Queen should go to d6: (3,3) -> (3,5)
        self.assertEqual(mv[0], (3,3))
        self.assertEqual(mv[1], (3,2))

    def test_black_prefers_capture_that_improves_score(self):
        # Black to move: black rook can capture a free white queen.
        b = self.empty()
        # white queen on d4
        self.place(b, 3, 3, 'Q')
        # black rook on d8
        self.place(b, 3, 7, 'r')

        mv = greedy_ai_move(
            b, 'b',
            castling_rights='-',
            ep_target=None,
            halfmove_clock=0,
            fullmove_number=1,
            rng=None
        )
        # rook should capture queen: d8 -> d4 (3,7) -> (3,3)
        self.assertEqual(mv[0], (3,7))
        self.assertEqual(mv[1], (3,3))

    def test_apply_greedy_ai_move_updates_state(self):
        b = self.empty()
        # simple: white pawn can move forward
        self.place(b, 4, 1, 'P')  # e2

        nb, side2, cr2, ep2, hm2, fm2, mv = apply_greedy_ai_move(
            b, 'w',
            castling_rights='KQkq',
            ep_target=None,
            halfmove_clock=5,
            fullmove_number=3,
            rng=None
        )

        # Should have made some legal pawn move (e3 or e4)
        self.assertIsNotNone(mv)
        self.assertEqual(side2, 'b')  # side to move flipped
        # halfmove should reset since pawn moved
        self.assertEqual(hm2, 0)

if __name__ == "__main__":
    unittest.main()
