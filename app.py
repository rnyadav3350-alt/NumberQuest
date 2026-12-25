from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Game Table", page_icon="🎲", layout="centered")

# Make the Streamlit page match the game background
st.markdown(
    """
    <style>
    .stApp { background: #e9e2d3; }
    header[data-testid="stHeader"], footer { display: none; }
    .block-container { padding: 0; max-width: 560px; }
    </style>
    """,
    unsafe_allow_html=True,
)

css = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")

html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>/*CSS*/</style>
</head>
<body>

<main>
    <nav class="tabs">
        <button class="tab active" data-game="slide">Picture Slide</button>
        <button class="tab" data-game="xo">X O</button>
        <button class="tab" data-game="sudoku">Sudoku</button>
    </nav>

    <section id="slide" class="game">
    <h1>Picture Slide</h1>
    <p class="intro">Slide the pieces until the photo comes back together.</p>

    <div class="scorebar">
        <span>Moves <b id="moves">0</b></span>
        <span>Time <b id="timer">0:00</b></span>
        <span>Best <b id="best">none yet</b></span>
    </div>

    <div class="frame">
        <div class="board" id="board"></div>
    </div>

    <p class="status" id="status" aria-live="polite"></p>

    <div class="buttons">
        <button id="newPhoto" class="primary">New photo</button>
        <button id="restart">Start over</button>
        <label class="button">Use my photo
            <input type="file" id="upload" accept="image/*" hidden>
        </label>
    </div>

    <div class="extras">
        <figure>
            <img id="preview" alt="The finished picture">
            <figcaption>what you're making</figcaption>
        </figure>
        <label class="toggle">
            <input type="checkbox" id="numbers" checked> show numbers
        </label>
    </div>
    </section>

    <section id="xo" class="game" hidden>
        <h1>X O</h1>
        <p class="intro">Get three in a row. You can't undo a move.</p>

        <div class="scorebar">
            <span>X <b id="xWins">0</b></span>
            <span>Draws <b id="draws">0</b></span>
            <span>O <b id="oWins">0</b></span>
        </div>

        <label class="choose">Play against
            <select id="xoMode">
                <option value="easy">Computer (easy)</option>
                <option value="hard">Computer (can't be beaten)</option>
                <option value="friend">A friend</option>
            </select>
        </label>

        <div class="frame"><div id="xoBoard"></div></div>
        <p class="status" id="xoStatus" aria-live="polite"></p>
        <div class="buttons"><button id="xoNew" class="primary">New round</button></div>
    </section>

    <section id="sudoku" class="game" hidden>
        <h1>Sudoku</h1>
        <p class="intro">Fill every row, column and box with 1 to 9.</p>

        <label class="choose">Level
            <select id="level">
                <option value="40">Easy</option>
                <option value="32">Medium</option>
                <option value="26">Hard</option>
            </select>
        </label>

        <div class="frame"><div id="grid"></div></div>
        <p class="status" id="sdStatus" aria-live="polite"></p>
        <div id="pad"></div>
        <div class="buttons">
            <button id="sdNew" class="primary">New puzzle</button>
            <button id="sdClear">Start over</button>
        </div>
    </section>
    <footer class="credit">
        <p class="made">Made by <strong>Rohan Yadav</strong></p>
        <nav aria-label="Contact Rohan Yadav">
            <a href="mailto:rnyadav3350@gmail.com" target="_blank" rel="noopener">Email</a>
            <a href="https://www.linkedin.com/in/yadav-rohan-it-ssgp-dte" target="_blank" rel="noopener noreferrer">LinkedIn</a>
            <a href="https://www.instagram.com/rohan_4.2.0" target="_blank" rel="noopener noreferrer">Instagram</a>
        </nav>
        <p class="mail">rnyadav3350@gmail.com</p>
    </footer>
</main>

<script>
const $ = id => document.getElementById(id);
const boardEl = $("board");

let board = [];      // board[position] = piece number, 8 is the gap
let startBoard = [];
let tiles = [];
let image = "";
let moves = 0;
let startTime = null;
let timerId = null;
let solved = false;
let loadId = 0;      // ignores a slow photo if a newer one was asked for

function formatTime(s) {
    return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
}

function elapsed() {
    return startTime ? Math.floor((Date.now() - startTime) / 1000) : 0;
}

function neighbors(i) {
    const row = Math.floor(i / 3), col = i % 3, list = [];
    if (row > 0) list.push(i - 3);
    if (row < 2) list.push(i + 3);
    if (col > 0) list.push(i - 1);
    if (col < 2) list.push(i + 1);
    return list;
}

function isSolved(b) {
    return b.every((piece, i) => piece === i);
}

// Shuffle with real moves, so every puzzle can be solved
function shuffled() {
    const b = [0,1,2,3,4,5,6,7,8];
    let gap = 8, last = -1;
    for (let i = 0; i < 150; i++) {
        const options = neighbors(gap).filter(n => n !== last);
        const next = options[Math.floor(Math.random() * options.length)];
        [b[gap], b[next]] = [b[next], b[gap]];
        last = gap;
        gap = next;
    }
    return isSolved(b) ? shuffled() : b;
}

function buildTiles() {
    boardEl.innerHTML = "";
    tiles = [];
    for (let piece = 0; piece < 9; piece++) {
        const tile = document.createElement("button");
        tile.className = piece === 8 ? "tile last" : "tile";
        tile.setAttribute("aria-label", "Piece " + (piece + 1));
        if (image) {
            tile.style.backgroundImage = 'url("' + image + '")';
            tile.style.backgroundPosition =
                (piece % 3) * 50 + "% " + Math.floor(piece / 3) * 50 + "%";
        }
        tile.innerHTML = "<span>" + (piece + 1) + "</span>";
        tile.addEventListener("click", () => move(board.indexOf(piece)));
        boardEl.appendChild(tile);
        tiles.push(tile);
    }
}

function place() {
    board.forEach((piece, pos) => {
        tiles[piece].style.left = (pos % 3) * 100 / 3 + "%";
        tiles[piece].style.top = Math.floor(pos / 3) * 100 / 3 + "%";
    });
}

function updateStats() {
    $("moves").textContent = moves;
    $("timer").textContent = formatTime(elapsed());
}

function reset(newBoard) {
    clearInterval(timerId);
    board = newBoard.slice();
    moves = 0;
    startTime = null;
    solved = false;
    boardEl.classList.remove("done");
    $("status").textContent = image
        ? "Tap a piece next to the gap, or use the arrow keys."
        : "Photo didn't load. Play with numbers, or try another.";
    place();
    updateStats();
}

function move(pos) {
    const gap = board.indexOf(8);
    if (solved || !tiles.length || !neighbors(gap).includes(pos)) return;

    if (!startTime) {                 // clock starts on the first move
        startTime = Date.now();
        timerId = setInterval(updateStats, 500);
    }

    [board[gap], board[pos]] = [board[pos], board[gap]];
    moves++;
    place();
    updateStats();

    if (isSolved(board)) win();
}

function win() {
    solved = true;
    clearInterval(timerId);
    boardEl.classList.add("done");    // the 9th piece fades in

    let message = "Solved in " + moves + (moves === 1 ? " move, " : " moves, ") + formatTime(elapsed()) + ".";
    try {
        const old = Number(localStorage.getItem("slide_best")) || Infinity;
        if (moves < old) {
            localStorage.setItem("slide_best", moves);
            message += " That's your best so far.";
        }
    } catch (e) {}
    $("status").textContent = message;
    showBest();
}

function showBest() {
    try {
        const best = localStorage.getItem("slide_best");
        $("best").textContent = best ? best + (best === "1" ? " move" : " moves") : "none yet";
    } catch (e) {}
}

function startWith(src) {
    image = src;
    $("preview").src = src;
    $("preview").hidden = !src;
    startBoard = shuffled();
    buildTiles();
    boardEl.classList.toggle("plain", !src);
    reset(startBoard);
}

function newPhoto() {
    const id = ++loadId;
    const seed = Date.now() + "-" + Math.floor(Math.random() * 100000);
    const src = "https://picsum.photos/seed/" + seed + "/600/600";

    clearInterval(timerId);
    tiles = [];
    boardEl.innerHTML = "";
    $("status").textContent = "Fetching a photo...";

    const img = new Image();
    img.onload = () => { if (id === loadId) startWith(src); };
    img.onerror = () => { if (id === loadId) startWith(""); };
    img.src = src;
}

// Crop the user's photo to a centred square
$("upload").addEventListener("change", event => {
    const file = event.target.files[0];
    if (!file) return;

    const id = ++loadId;
    const url = URL.createObjectURL(file);
    const img = new Image();

    img.onload = () => {
        const side = Math.min(img.width, img.height);
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = 600;
        canvas.getContext("2d").drawImage(
            img, (img.width - side) / 2, (img.height - side) / 2,
            side, side, 0, 0, 600, 600
        );
        URL.revokeObjectURL(url);
        if (id === loadId) startWith(canvas.toDataURL("image/jpeg", 0.9));
    };
    img.onerror = () => {
        $("status").textContent = "That file couldn't be opened as a photo.";
    };
    img.src = url;
    event.target.value = "";
});

document.addEventListener("keydown", event => {
    // Arrow moves the neighbouring piece into the gap
    const step = { ArrowUp: 3, ArrowDown: -3, ArrowLeft: 1, ArrowRight: -1 }[event.key];
    if (!step || $("slide").hidden) return;
    event.preventDefault();
    const gap = board.indexOf(8);
    move(gap + step);
});

$("newPhoto").addEventListener("click", newPhoto);
$("restart").addEventListener("click", () => { if (tiles.length) reset(startBoard); });
$("numbers").addEventListener("change", e => {
    boardEl.classList.toggle("no-numbers", !e.target.checked);
});

showBest();
newPhoto();

/* ---------- Tabs ---------- */

document.querySelectorAll(".tab").forEach(tab => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t === tab));
        document.querySelectorAll(".game").forEach(g => g.hidden = g.id !== tab.dataset.game);
    });
});

/* ---------- X O ---------- */

const LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
let xo, turn, over, thinking;
const score = { X: 0, O: 0, draw: 0 };

const winningLine = b => LINES.find(([a, c, d]) => b[a] && b[a] === b[c] && b[a] === b[d]);
const freeCells = b => b.map((v, i) => v ? -1 : i).filter(i => i >= 0);

// Score of a position for the player about to move
function minimax(b, me) {
    const other = me === "X" ? "O" : "X";
    if (winningLine(b)) return -1 - freeCells(b).length;
    const free = freeCells(b);
    if (!free.length) return 0;
    return Math.max(...free.map(i => {
        b[i] = me;
        const value = -minimax(b, other);
        b[i] = "";
        return value;
    }));
}

function computerMove() {
    const free = freeCells(xo);
    let choice = free[Math.floor(Math.random() * free.length)];
    if ($("xoMode").value === "hard" || Math.random() < 0.3) {
        let best = -Infinity;
        free.forEach(i => {
            xo[i] = "O";
            const value = -minimax(xo, "X");
            xo[i] = "";
            if (value > best) { best = value; choice = i; }
        });
    }
    playCell(choice);
}

function drawXO() {
    const line = winningLine(xo) || [];
    [...$("xoBoard").children].forEach((cell, i) => {
        cell.textContent = xo[i];
        cell.className = (xo[i] === "O" ? "o" : "x") + (line.includes(i) ? " win" : "");
    });
}

function playCell(i) {
    if (over || xo[i]) return;
    xo[i] = turn;

    if (winningLine(xo)) {
        over = true;
        score[turn]++;
        $("xoStatus").textContent = turn + " wins this round.";
    } else if (!freeCells(xo).length) {
        over = true;
        score.draw++;
        $("xoStatus").textContent = "It's a draw.";
    } else {
        turn = turn === "X" ? "O" : "X";
        $("xoStatus").textContent = turn + " to play.";
    }

    $("xWins").textContent = score.X;
    $("oWins").textContent = score.O;
    $("draws").textContent = score.draw;
    drawXO();

    if (!over && turn === "O" && $("xoMode").value !== "friend") {
        thinking = setTimeout(() => { thinking = null; computerMove(); }, 350);
    }
}

function newRound() {
    clearTimeout(thinking);
    thinking = null;
    xo = Array(9).fill("");
    turn = "X";
    over = false;
    $("xoStatus").textContent = "X to play.";
    drawXO();
}

for (let i = 0; i < 9; i++) {
    const cell = document.createElement("button");
    cell.setAttribute("aria-label", "Square " + (i + 1));
    cell.addEventListener("click", () => { if (!thinking) playCell(i); });
    $("xoBoard").appendChild(cell);
}
$("xoNew").addEventListener("click", newRound);
$("xoMode").addEventListener("change", newRound);
newRound();

/* ---------- Sudoku ---------- */

let puzzle, cells, picked = -1;
let values = [];

const sameBox = (a, b) =>
    Math.floor(a / 27) === Math.floor(b / 27) &&
    Math.floor(a % 9 / 3) === Math.floor(b % 9 / 3);
const related = (a, b) =>
    a !== b && (Math.floor(a / 9) === Math.floor(b / 9) || a % 9 === b % 9 || sameBox(a, b));

const mix = list => {
    for (let i = list.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
};

// Counts solutions up to "limit", always filling the tightest cell first
function solve(g, limit) {
    let at = -1, options = null;
    for (let i = 0; i < 81; i++) {
        if (g[i]) continue;
        const used = new Set();
        for (let j = 0; j < 81; j++) if (g[j] && related(i, j)) used.add(g[j]);
        const open = [1,2,3,4,5,6,7,8,9].filter(n => !used.has(n));
        if (!options || open.length < options.length) { at = i; options = open; }
        if (open.length < 2) break;
    }
    if (at < 0) return 1;

    let found = 0;
    for (const n of mix(options)) {
        g[at] = n;
        found += solve(g, limit - found);
        if (found >= limit) return found;   // keeps g filled
    }
    g[at] = 0;
    return found;
}

// Remove numbers only while there is still exactly one answer
function makePuzzle(clues) {
    const full = Array(81).fill(0);
    solve(full, 1);
    const p = full.slice();
    let left = 81;
    for (const i of mix([...Array(81).keys()])) {
        if (left <= clues) break;
        const keep = p[i];
        p[i] = 0;
        if (solve(p.slice(), 2) === 1) left--;
        else p[i] = keep;
    }
    return p;
}

function drawSudoku() {
    let wrong = false;
    cells.forEach((cell, i) => {
        const v = values[i];
        const clash = v && values.some((other, j) => other === v && related(i, j));
        wrong = wrong || clash;
        cell.textContent = v || "";
        cell.classList.toggle("given", !!puzzle[i]);
        cell.classList.toggle("clash", !!clash);
        cell.classList.toggle("picked", i === picked);
    });
    const done = !wrong && values.every(v => v);
    $("sdStatus").textContent = done ? "Solved. Nicely done."
        : wrong ? "A number repeats. Check the red squares."
        : "Pick a square, then a number.";
}

function enter(n) {
    if (picked < 0 || puzzle[picked]) return;
    values[picked] = n;
    drawSudoku();
}

function newSudoku() {
    puzzle = makePuzzle(Number($("level").value));
    values = puzzle.slice();
    picked = -1;
    drawSudoku();
}

cells = [...Array(81).keys()].map(i => {
    const cell = document.createElement("button");
    cell.className = "cell";
    cell.setAttribute("aria-label", "Row " + (Math.floor(i / 9) + 1) + " column " + (i % 9 + 1));
    cell.addEventListener("click", () => { picked = i; drawSudoku(); });
    $("grid").appendChild(cell);
    return cell;
});

[1,2,3,4,5,6,7,8,9,0].forEach(n => {
    const key = document.createElement("button");
    key.textContent = n || "⌫";
    key.setAttribute("aria-label", n ? "Enter " + n : "Erase");
    key.addEventListener("click", () => enter(n));
    $("pad").appendChild(key);
});

document.addEventListener("keydown", event => {
    if ($("sudoku").hidden) return;
    if (/^[1-9]$/.test(event.key)) enter(Number(event.key));
    if (event.key === "Backspace" || event.key === "Delete") enter(0);
});

$("sdNew").addEventListener("click", newSudoku);
$("sdClear").addEventListener("click", () => { values = puzzle.slice(); drawSudoku(); });
$("level").addEventListener("change", newSudoku);
newSudoku();
</script>
</body>
</html>
"""

components.html(html.replace("/*CSS*/", css), height=1060, scrolling=True)
