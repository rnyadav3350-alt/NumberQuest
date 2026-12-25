
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Number Quest",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS from project root
CSS_PATH = Path(__file__).parent / "style.css"

if CSS_PATH.exists():
    css = CSS_PATH.read_text(encoding="utf-8")
else:
    css = ""

# Winning animation CSS
celebration_css = """
.win-card {
    animation: victoryEnter .65s cubic-bezier(.2,.8,.2,1);
    overflow: hidden;
}

@keyframes victoryEnter {
    0% {
        opacity: 0;
        transform: scale(.65) translateY(30px);
    }
    70% {
        transform: scale(1.06) translateY(-5px);
    }
    100% {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
}

.trophy {
    display: inline-block;
    animation: trophyBounce 1s ease-in-out infinite alternate;
}

@keyframes trophyBounce {
    from {
        transform: translateY(0) rotate(-8deg) scale(1);
    }
    to {
        transform: translateY(-12px) rotate(8deg) scale(1.15);
    }
}

.win-title {
    animation: titleGlow 1.5s ease-in-out infinite alternate;
}

@keyframes titleGlow {
    from {
        text-shadow: 0 0 5px rgba(255,214,140,.2);
    }
    to {
        text-shadow: 0 0 22px rgba(255,214,140,.9);
    }
}

.confetti-piece {
    position: fixed;
    top: -20px;
    width: 10px;
    height: 15px;
    z-index: 99999;
    pointer-events: none;
    animation: confettiFall var(--fall-duration) linear forwards;
}

@keyframes confettiFall {
    0% {
        transform: translate3d(0,0,0) rotate(0deg);
        opacity: 1;
    }
    100% {
        transform: translate3d(var(--drift),110vh,0) rotate(900deg);
        opacity: 0;
    }
}

.win-card .play-again {
    animation: buttonPulse 1.5s ease-in-out infinite alternate;
}

@keyframes buttonPulse {
    from {
        box-shadow: 0 0 5px rgba(136,117,255,.2);
    }
    to {
        box-shadow: 0 0 24px rgba(136,117,255,.8);
    }
}
"""

css += "\n" + celebration_css

html = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
/*CSS*/
</style>
</head>

<body>

<div class="game-container">

    <header class="hero">
        <div class="brand-icon">✦</div>
        <div class="eyebrow">THE DAILY BRAIN CHALLENGE</div>
        <h1>NUMBER <span>QUEST</span></h1>
        <p>Think smart. Move wisely. Master the numbers.</p>
        <div class="game-tag">
            <span class="live-dot"></span>
            CLASSIC SLIDING PUZZLE
        </div>
    </header>

    <section class="stats-section">
        <div class="section-label">YOUR SESSION</div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-icon">↗</div>
                <div class="stat-label">TOTAL MOVES</div>
                <div class="stat-value" id="moves">0</div>
            </div>

            <div class="stat-card">
                <div class="stat-icon">◷</div>
                <div class="stat-label">TIME ELAPSED</div>
                <div class="stat-value" id="timer">00:00</div>
            </div>
        </div>
    </section>

    <section class="puzzle-section">
        <div class="board-heading">
            <div>
                <div class="section-title">Arrange the tiles</div>
                <div class="section-subtitle">
                    Put every number in the correct order
                </div>
            </div>
            <div class="level-tag">LEVEL 01</div>
        </div>

        <div class="board-wrapper">
            <div class="board" id="board"></div>
        </div>

        <div class="instruction">
            <span>✦</span>
            Tap a tile next to the empty space to move it
        </div>
    </section>

    <section class="controls-section">
        <div class="section-label">GAME CONTROLS</div>

        <div class="controls-grid">
            <button class="new-game" id="newGame">
                ↻ NEW GAME
            </button>

            <button class="restart" id="restart">
                ⟲ RESTART
            </button>
        </div>
    </section>

    <section class="best-card">
        <div class="best-title">🏆 YOUR PERSONAL BEST</div>

        <div class="best-grid">
            <div>
                <div class="best-label">FEWEST MOVES</div>
                <div class="best-value" id="bestMoves">--</div>
            </div>

            <div>
                <div class="best-label">FASTEST TIME</div>
                <div class="best-value" id="bestTime">--:--</div>
            </div>
        </div>
    </section>

    <section class="win-card" id="winCard">
        <div class="trophy">🏆</div>
        <div class="win-title">PUZZLE SOLVED!</div>
        <p>Excellent work! You conquered the challenge.</p>

        <div class="win-stats">
            <div>
                <div class="best-label">MOVES</div>
                <div class="win-number" id="winMoves">0</div>
            </div>

            <div>
                <div class="best-label">TIME</div>
                <div class="win-number" id="winTime">00:00</div>
            </div>
        </div>

        <button class="new-game play-again" id="playAgain">
            PLAY AGAIN →
        </button>
    </section>

    <footer class="footer">
        <div class="footer-brand">NUMBER QUEST ✦</div>
        <div>BUILT FOR CURIOUS MINDS</div>
        <div class="footer-copy">
            © 2026 NUMBER QUEST. HAVE FUN!
        </div>
    </footer>

</div>

<script>

const solved = [1,2,3,4,5,6,7,8,0];

let board = [];
let initialBoard = [];
let moves = 0;
let startTime = Date.now();
let elapsed = 0;
let finished = false;

const boardElement = document.getElementById("board");

function formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remaining = seconds % 60;

    return String(minutes).padStart(2,"0") + ":" +
           String(remaining).padStart(2,"0");
}

function getElapsed() {
    if (finished) return elapsed;

    return Math.floor((Date.now() - startTime) / 1000);
}

function updateStats() {
    document.getElementById("moves").textContent = moves;

    document.getElementById("timer").textContent =
        formatTime(getElapsed());
}

function neighbors(index) {
    const row = Math.floor(index / 3);
    const col = index % 3;

    const result = [];

    if (row > 0) result.push(index - 3);
    if (row < 2) result.push(index + 3);
    if (col > 0) result.push(index - 1);
    if (col < 2) result.push(index + 1);

    return result;
}

function renderBoard() {
    boardElement.innerHTML = "";

    board.forEach((value, index) => {
        const tile = document.createElement("button");

        tile.className = value === 0 ? "tile empty" : "tile";

        tile.textContent = value === 0 ? "" : value;

        tile.setAttribute(
            "aria-label",
            value === 0 ? "Empty space" : "Tile " + value
        );

        if (value !== 0) {
            tile.addEventListener("click", () => moveTile(index));
        }

        boardElement.appendChild(tile);
    });
}

function generatePuzzle() {
    let values = solved.slice();
    let previousEmpty = -1;

    for (let i = 0; i < 150; i++) {
        const empty = values.indexOf(0);

        let options = neighbors(empty).filter(
            position => position !== previousEmpty
        );

        const next = options[
            Math.floor(Math.random() * options.length)
        ];

        [values[empty], values[next]] =
            [values[next], values[empty]];

        previousEmpty = empty;
    }

    if (values.every((v, i) => v === solved[i])) {
        return generatePuzzle();
    }

    return values;
}

function moveTile(index) {
    if (finished) return;

    const empty = board.indexOf(0);

    if (!neighbors(empty).includes(index)) return;

    [board[index], board[empty]] =
        [board[empty], board[index]];

    moves++;

    renderBoard();
    updateStats();

    if (board.every((value, i) => value === solved[i])) {
        winGame();
    }
}

/* CONFETTI CELEBRATION */

function celebrate() {
    const colors = [
        "#8875ff",
        "#ffcf70",
        "#6df0b2",
        "#ff79b0",
        "#70c8ff",
        "#ffffff"
    ];

    for (let i = 0; i < 100; i++) {
        const piece = document.createElement("div");

        piece.className = "confetti-piece";

        piece.style.left = Math.random() * 100 + "vw";

        piece.style.backgroundColor =
            colors[Math.floor(Math.random() * colors.length)];

        piece.style.setProperty(
            "--drift",
            (Math.random() * 300 - 150) + "px"
        );

        piece.style.setProperty(
            "--fall-duration",
            (2 + Math.random() * 3) + "s"
        );

        piece.style.animationDelay =
            (Math.random() * 0.8) + "s";

        document.body.appendChild(piece);

        setTimeout(() => piece.remove(), 6000);
    }
}

/* WIN FUNCTION */

function winGame() {

    // Capture time BEFORE marking the game finished
    elapsed = Math.floor((Date.now() - startTime) / 1000);

    finished = true;

    document.getElementById("winMoves").textContent = moves;

    document.getElementById("winTime").textContent =
        formatTime(elapsed);

    const winCard = document.getElementById("winCard");

    winCard.style.display = "block";

    // Restart victory entrance animation
    winCard.style.animation = "none";

    void winCard.offsetWidth;

    winCard.style.animation =
        "victoryEnter .65s cubic-bezier(.2,.8,.2,1)";

    // Launch confetti
    celebrate();

    // Save personal records
    try {
        const oldMoves = Number(
            localStorage.getItem("nq_best_moves")
        ) || Infinity;

        const oldTime = Number(
            localStorage.getItem("nq_best_time")
        ) || Infinity;

        if (moves < oldMoves) {
            localStorage.setItem("nq_best_moves", moves);
        }

        if (elapsed < oldTime) {
            localStorage.setItem("nq_best_time", elapsed);
        }

    } catch (error) {
        console.log("Storage unavailable");
    }

    loadBestScores();
    updateStats();
}

function startNewGame() {
    board = generatePuzzle();

    initialBoard = board.slice();

    moves = 0;
    elapsed = 0;
    finished = false;

    startTime = Date.now();

    document.getElementById("winCard").style.display = "none";

    renderBoard();
    updateStats();
}

function restartGame() {
    board = initialBoard.slice();

    moves = 0;
    elapsed = 0;
    finished = false;

    startTime = Date.now();

    document.getElementById("winCard").style.display = "none";

    renderBoard();
    updateStats();
}

function loadBestScores() {
    try {
        const savedMoves =
            localStorage.getItem("nq_best_moves");

        const savedTime =
            localStorage.getItem("nq_best_time");

        document.getElementById("bestMoves").textContent =
            savedMoves || "--";

        document.getElementById("bestTime").textContent =
            savedTime === null
                ? "--:--"
                : formatTime(Number(savedTime));

    } catch (error) {
        document.getElementById("bestMoves").textContent = "--";
        document.getElementById("bestTime").textContent = "--:--";
    }
}

document.getElementById("newGame").addEventListener(
    "click", startNewGame
);

document.getElementById("restart").addEventListener(
    "click", restartGame
);

document.getElementById("playAgain").addEventListener(
    "click", startNewGame
);

loadBestScores();

startNewGame();

setInterval(() => {
    updateStats();
}, 1000);

</script>

</body>
</html>
"""

# Insert CSS into HTML
html = html.replace("/*CSS*/", css)

# Render game
components.html(
    html,
    height=1150,
    scrolling=True
)
