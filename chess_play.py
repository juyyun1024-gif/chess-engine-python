# play_cli_modes.py
#
# Flexible CLI:
#   - Let user choose controller for White and Black
#   - Controllers: human, random AI, greedy AI
#   - Supports AI vs AI games

from chess_project import (
    fen_to_board,
    gen_legal_moves_with_state,
    apply_move_with_state,
    random_ai_move,
    greedy_ai_move,
    print_board,
    algebraic_to_coords,
    coords_to_algebraic,
    in_check,
)

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

HUMAN = "human"
RANDOM = "random"
GREEDY = "greedy"


def choose_controller(side_label):
    """
    Ask user what controls a given side (White or Black).
    Returns one of HUMAN, RANDOM, GREEDY.
    """
    while True:
        print(f"Choose controller for {side_label}:")
        print("  1) Human")
        print("  2) Random AI")
        print("  3) Greedy AI")
        choice = input("Enter 1/2/3: ").strip()

        if choice == "1":
            return HUMAN
        elif choice == "2":
            return RANDOM
        elif choice == "3":
            return GREEDY
        else:
            print("Invalid choice, try again.\n")


def parse_move_str(move_str, legal_moves):
    """
    Parse a user move like 'e2e4' (or 'e7e8q') and match it
    against the list of legal move tuples.

    Returns the matching move tuple or None if invalid/illegal.
    """
    s = move_str.strip()
    if len(s) not in (4, 5):
        return None

    from_sq = s[0:2]
    to_sq = s[2:4]

    try:
        ff, fr = algebraic_to_coords(from_sq)
        tf, tr = algebraic_to_coords(to_sq)
    except Exception:
        return None

    promo_char = s[4].lower() if len(s) == 5 else None

    for mv in legal_moves:
        (mf, mr), (mtf, mtr), *tags = mv
        if mf == ff and mr == fr and mtf == tf and mtr == tr:
            # If user typed a promotion char, require a promotion-tagged move
            if promo_char is not None:
                if "promote" in tags:
                    return mv
                else:
                    continue
            return mv

    return None


def game_over_check(board, side, castling_rights, ep_target, halfmove_clock, fullmove_number):
    """
    Check for checkmate or stalemate using full-state legal move generation.
    Returns a message string if game is over, else None.
    """
    legal = gen_legal_moves_with_state(
        board, side,
        castling_rights=castling_rights,
        ep_target=ep_target,
        halfmove_clock=halfmove_clock,
        fullmove_number=fullmove_number
    )

    if legal:
        return None

    if in_check(board, side):
        # side has no legal moves and is in check -> checkmate
        winner = "Black" if side == "w" else "White"
        return f"Checkmate! {winner} wins."
    else:
        return "Stalemate. Game drawn."


def controller_name(ctrl):
    if ctrl == HUMAN:
        return "Human"
    if ctrl == RANDOM:
        return "Random AI"
    if ctrl == GREEDY:
        return "Greedy AI"
    return str(ctrl)


def main():
    board, side_to_move, castling_rights, ep_target, halfmove_clock, fullmove_number = fen_to_board(START_FEN)

    print("===========================================")
    print("  CLI Chess with Selectable Controllers")
    print("  Available controllers:")
    print("    - Human")
    print("    - Random AI")
    print("    - Greedy AI")
    print("===========================================\n")

    white_ctrl = choose_controller("White")
    black_ctrl = choose_controller("Black")

    controllers = {
        "w": white_ctrl,
        "b": black_ctrl,
    }

    print("\nGame setup:")
    print(f"  White: {controller_name(white_ctrl)}")
    print(f"  Black: {controller_name(black_ctrl)}")
    print("Type 'quit' / 'resign' only works when your side is Human.\n")

    move_number = 1

    while True:
        print()
        print_board(board)
        side_label = "White" if side_to_move == "w" else "Black"
        ctrl = controllers[side_to_move]
        print(f"\nMove {move_number}, {side_label} to move ({controller_name(ctrl)})")

        # Check if game is already over
        msg = game_over_check(board, side_to_move, castling_rights, ep_target, halfmove_clock, fullmove_number)
        if msg is not None:
            print("\n" + msg)
            break

        if ctrl == HUMAN:
            # ---- Human move ----
            user_input = input("Your move (e.g. e2e4, or 'quit'): ").strip()
            if user_input.lower() in ("q", "quit", "exit", "resign"):
                print(f"{side_label} resigned. Game over.")
                break

            legal = gen_legal_moves_with_state(
                board, side_to_move,
                castling_rights=castling_rights,
                ep_target=ep_target,
                halfmove_clock=halfmove_clock,
                fullmove_number=fullmove_number
            )

            mv = parse_move_str(user_input, legal)
            if mv is None:
                print("Invalid or illegal move. Try again.")
                continue

            board, side_to_move, castling_rights, ep_target, halfmove_clock, fullmove_number = apply_move_with_state(
                board, mv, ctrl_side := ("w" if side_label == "White" else "b"),
                castling_rights=castling_rights,
                ep_target=ep_target,
                halfmove_clock=halfmove_clock,
                fullmove_number=fullmove_number
            )

            # Optional: announce check
            if in_check(board, side_to_move):
                print("Check!")
        else:
            # ---- AI move ----
            if ctrl == RANDOM:
                mv = random_ai_move(
                    board, side_to_move,
                    castling_rights=castling_rights,
                    ep_target=ep_target,
                    halfmove_clock=halfmove_clock,
                    fullmove_number=fullmove_number,
                    rng=None,
                )
            elif ctrl == GREEDY:
                mv = greedy_ai_move(
                    board, side_to_move,
                    castling_rights=castling_rights,
                    ep_target=ep_target,
                    halfmove_clock=halfmove_clock,
                    fullmove_number=fullmove_number,
                    rng=None,
                )
            else:
                print("Unknown controller type, aborting.")
                break

            if mv is None:
                msg = game_over_check(board, side_to_move, castling_rights, ep_target, halfmove_clock, fullmove_number)
                if msg is not None:
                    print("\n" + msg)
                else:
                    print("\nNo legal moves. Game over.")
                break

            (sf, sr), (tf, tr), *tags = mv
            move_str = coords_to_algebraic(sf, sr) + coords_to_algebraic(tf, tr)
            if "promote" in tags:
                move_str += "q"  # engine always promotes to queen
            print(f"{side_label} ({controller_name(ctrl)}) plays: {move_str}")

            board, side_to_move, castling_rights, ep_target, halfmove_clock, fullmove_number = apply_move_with_state(
                board, mv, side_label[0].lower(),  # 'w' or 'b'
                castling_rights=castling_rights,
                ep_target=ep_target,
                halfmove_clock=halfmove_clock,
                fullmove_number=fullmove_number
            )

            if in_check(board, side_to_move):
                print("Check!")

        # Increment human-readable move number after Black moves
        if side_to_move == "w":
            move_number += 1


if __name__ == "__main__":
    main()
