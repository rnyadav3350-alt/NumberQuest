from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Picture Slide", page_icon="🧩", layout="centered")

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
    if (!step) return;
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
</script>
</body>
</html>
"""

components.html(html.replace("/*CSS*/", css), height=900, scrolling=True)
