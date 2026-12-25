
import random
import time
from pathlib import Path
import streamlit as st

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Number Quest",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ==========================================
# LOAD CSS USING st.html()
# ==========================================

css_path = Path(__file__).parent / "assets" / "style.css"

if css_path.exists():
    st.html(f"<style>{css_path.read_text(encoding='utf-8')}</style>")

# ==========================================
# HTML RENDERING
# ==========================================

def render_html(content):
    st.html(content)


# ==========================================
# GAME CONSTANTS
# ==========================================

SIZE = 3
SOLVED_BOARD = list(range(1, 9)) + [0]


# ==========================================
# PUZZLE GENERATION
# ==========================================

def get_neighbors(index):
    row, col = divmod(index, SIZE)
    neighbors = []

    if row > 0:
        neighbors.append(index - SIZE)
    if row < SIZE - 1:
        neighbors.append(index + SIZE)
    if col > 0:
        neighbors.append(index - 1)
    if col < SIZE - 1:
        neighbors.append(index + 1)

    return neighbors


def generate_puzzle():
    board = SOLVED_BOARD.copy()
    previous_empty = -1

    for _ in range(150):
        empty = board.index(0)

        choices = [
            p for p in get_neighbors(empty)
            if p != previous_empty
        ]

        next_pos = random.choice(choices)

        board[empty], board[next_pos] = (
            board[next_pos], board[empty]
        )

        previous_empty = empty

    if board == SOLVED_BOARD:
        return generate_puzzle()

    return board


# ==========================================
# GAME STATE
# ==========================================

def start_new_game():
    board = generate_puzzle()

    st.session_state.board = board
    st.session_state.initial_board = board.copy()
    st.session_state.moves = 0
    st.session_state.start_time = time.time()
    st.session_state.final_time = 0
    st.session_state.finished = False


def initialize_game():
    if "board" not in st.session_state:
        start_new_game()

    if "best_moves" not in st.session_state:
        st.session_state.best_moves = None

    if "best_time" not in st.session_state:
        st.session_state.best_time = None


def restart_game():
    st.session_state.board = (
        st.session_state.initial_board.copy()
    )
    st.session_state.moves = 0
    st.session_state.start_time = time.time()
    st.session_state.final_time = 0
    st.session_state.finished = False


def move_tile(index):
    if st.session_state.finished:
        return

    board = st.session_state.board
    empty = board.index(0)

    if index not in get_neighbors(empty):
        return

    board[index], board[empty] = (
        board[empty], board[index]
    )

    st.session_state.moves += 1

    if board == SOLVED_BOARD:
        elapsed = int(
            time.time() - st.session_state.start_time
        )

        st.session_state.final_time = elapsed
        st.session_state.finished = True

        moves = st.session_state.moves

        if (
            st.session_state.best_moves is None
            or moves < st.session_state.best_moves
        ):
            st.session_state.best_moves = moves

        if (
            st.session_state.best_time is None
            or elapsed < st.session_state.best_time
        ):
            st.session_state.best_time = elapsed


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_elapsed_time():
    if st.session_state.finished:
        return st.session_state.final_time

    return int(time.time() - st.session_state.start_time)


def format_time(seconds):
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


# ==========================================
# HEADER
# ==========================================

def render_header():
    render_html("""
        <div class="hero">
            <div class="brand-icon">✦</div>
            <div class="eyebrow">THE DAILY BRAIN CHALLENGE</div>
            <h1>NUMBER <span>QUEST</span></h1>
            <p class="hero-subtitle">
                Think smart. Move wisely. Master the numbers.
            </p>
            <div class="game-tag">
                <span class="live-dot"></span>
                CLASSIC SLIDING PUZZLE
            </div>
        </div>
    """)


# ==========================================
# STATISTICS
# ==========================================

def render_stats():
    col1, col2 = st.columns(2)

    with col1:
        render_html(f"""
            <div class="stat-card">
                <div class="stat-icon">↗</div>
                <div class="stat-label">TOTAL MOVES</div>
                <div class="stat-value">
                    {st.session_state.moves}
                </div>
            </div>
        """)

    with col2:
        render_html(f"""
            <div class="stat-card">
                <div class="stat-icon">◷</div>
                <div class="stat-label">TIME ELAPSED</div>
                <div class="stat-value">
                    {format_time(get_elapsed_time())}
                </div>
            </div>
        """)


# ==========================================
# PUZZLE BOARD
# ==========================================

def render_board():
    render_html("""
        <div class="board-heading">
            <div>
                <div class="section-title">Arrange the tiles</div>
                <div class="section-subtitle">
                    Put every number in the correct order
                </div>
            </div>
            <div class="board-level">LEVEL 01</div>
        </div>
    """)

    with st.container(key="puzzle_board"):
        for row in range(SIZE):
            columns = st.columns(3, gap="small")

            for col in range(SIZE):
                index = row * SIZE + col
                value = st.session_state.board[index]

                with columns[col]:
                    if value == 0:
                        st.button(
                            " ",
                            key=f"tile_{index}",
                            disabled=True,
                            use_container_width=True
                        )
                    else:
                        st.button(
                            str(value),
                            key=f"tile_{index}",
                            on_click=move_tile,
                            args=(index,),
                            disabled=st.session_state.finished,
                            use_container_width=True
                        )

    render_html("""
        <div class="board-instruction">
            <span>✦</span>
            Tap a tile next to the empty space to move it
        </div>
    """)


# ==========================================
# CONTROLS
# ==========================================

def render_controls():
    render_html("""
        <div class="controls-heading">GAME CONTROLS</div>
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.button(
            "↻ NEW GAME",
            key="new_game",
            on_click=start_new_game,
            use_container_width=True
        )

    with col2:
        st.button(
            "⟲ RESTART",
            key="restart",
            on_click=restart_game,
            use_container_width=True
        )


# ==========================================
# PERSONAL BEST
# ==========================================

def render_best_score():
    moves = st.session_state.best_moves
    best_time = st.session_state.best_time

    moves_text = str(moves) if moves is not None else "--"
    time_text = format_time(best_time) if best_time is not None else "--:--"

    render_html(f"""
        <div class="best-card">
            <div class="best-title">
                🏆 YOUR PERSONAL BEST
            </div>
            <div class="best-grid">
                <div>
                    <div class="best-label">FEWEST MOVES</div>
                    <div class="best-value">{moves_text}</div>
                </div>
                <div>
                    <div class="best-label">FASTEST TIME</div>
                    <div class="best-value">{time_text}</div>
                </div>
            </div>
        </div>
    """)


# ==========================================
# VICTORY SCREEN
# ==========================================

def render_win_screen():
    render_html(f"""
        <div class="win-card">
            <div class="trophy">🏆</div>
            <div class="win-title">PUZZLE SOLVED!</div>
            <div class="win-subtitle">
                Excellent work! You conquered the challenge.
            </div>
            <div class="win-stats">
                <div>
                    <div class="best-label">MOVES</div>
                    <div class="win-number">
                        {st.session_state.moves}
                    </div>
                </div>
                <div>
                    <div class="best-label">TIME</div>
                    <div class="win-number">
                        {format_time(st.session_state.final_time)}
                    </div>
                </div>
            </div>
        </div>
    """)

    st.balloons()

    st.button(
        "PLAY AGAIN →",
        key="play_again",
        on_click=start_new_game,
        use_container_width=True
    )


# ==========================================
# FOOTER
# ==========================================

def render_footer():
    render_html("""
        <div class="footer">
            <div class="footer-brand">NUMBER QUEST ✦</div>
            <div>BUILT FOR CURIOUS MINDS</div>
            <div class="footer-copy">
                © 2026 NUMBER QUEST. HAVE FUN!
            </div>
        </div>
    """)


# ==========================================
# MAIN APPLICATION
# ==========================================

initialize_game()
render_header()


@st.fragment(run_every="1s")
def game_screen():
    render_html('<div class="stats-heading">YOUR SESSION</div>')

    render_stats()
    st.write("")

    if st.session_state.finished:
        render_win_screen()
    else:
        render_board()
        render_controls()

    st.write("")
    render_best_score()


game_screen()
render_footer()
