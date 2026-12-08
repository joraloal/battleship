import { io } from "https://cdn.socket.io/4.8.1/socket.io.esm.min.js";

const BOARD_SIZE = 10;

// Same host as the page when served by the Python server, port 8000 otherwise.
const client = location.port === "8000" ? io() : io(`http://${location.hostname}:8000`);

const status = document.getElementById("status");
const placementSection = document.getElementById("placement");
const shipsButtons = document.getElementById("ships-buttons");
const rotateButton = document.getElementById("rotate-button");
const randomButton = document.getElementById("random-button");
const myBoard = document.getElementById("my-board");
const enemyBoard = document.getElementById("enemy-board");

let state = null;
let selectedShip = null;   // { id, name, size }
let horizontal = true;
let hoverCell = null;      // { x, y }

// ----- Server events -----
client.on("connect", () => setStatus("Connected, waiting for the game…"));
client.on("waiting", () => setStatus("Waiting for an opponent…"));
client.on("opponent_left", () => {
    state = null;
    setStatus("Your opponent left. Reload the page to play again.");
});
client.on("error_msg", message => setStatus(message, true));
client.on("connect_error", error => setStatus(error.message, true));
client.on("state", newState => {
    state = newState;
    if (selectedShip && !state.remaining_ships.some(ship => ship.id === selectedShip.id)) {
        selectedShip = null;
    }
    render();
});

// ----- Actions -----
function setStatus(message, isError = false) {
    status.textContent = message;
    status.classList.toggle("error", isError);
}

function toggleRotation() {
    horizontal = !horizontal;
    rotateButton.textContent = `Rotate: ${horizontal ? "horizontal" : "vertical"}`;
    render();
}

rotateButton.addEventListener("click", toggleRotation);
document.addEventListener("keydown", event => {
    if (event.key.toLowerCase() === "r") toggleRotation();
});
randomButton.addEventListener("click", () => client.emit("random_placement"));

// ----- Rendering -----
function previewCells() {
    if (!selectedShip || !hoverCell) return [];
    return Array.from({ length: selectedShip.size }, (_, i) =>
        horizontal ? `${hoverCell.x + i},${hoverCell.y}` : `${hoverCell.x},${hoverCell.y + i}`);
}

function renderBoard(container, grid, { onClick = null, preview = [] } = {}) {
    container.innerHTML = "";
    grid.forEach((row, y) => row.forEach((cellState, x) => {
        const cell = document.createElement("div");
        cell.className = `cell ${cellState}`;
        if (preview.includes(`${x},${y}`)) cell.classList.add("preview");
        if (onClick) {
            cell.classList.add("clickable");
            cell.addEventListener("click", () => onClick(x, y));
        }
        if (container === myBoard) {
            cell.addEventListener("mouseenter", () => {
                hoverCell = { x, y };
                if (selectedShip) renderMyBoard();
            });
        }
        container.appendChild(cell);
    }));
}

function renderMyBoard() {
    const placing = state.phase === "placement" && selectedShip;
    renderBoard(myBoard, state.my_board, {
        onClick: placing ? (x, y) => client.emit("place_ship", {
            ship_id: selectedShip.id, x, y, horizontal,
        }) : null,
        preview: placing ? previewCells() : [],
    });
}

function renderShipsButtons() {
    shipsButtons.innerHTML = "";
    state.remaining_ships.forEach(ship => {
        const button = document.createElement("button");
        button.className = "ship-button";
        button.style.setProperty("--width", ship.size);
        button.textContent = `${ship.name} (${ship.size})`;
        if (selectedShip && selectedShip.id === ship.id) button.classList.add("selected");
        button.addEventListener("click", () => {
            selectedShip = ship;
            render();
        });
        shipsButtons.appendChild(button);
    });
}

function render() {
    if (!state) return;

    const placing = state.phase === "placement";
    placementSection.classList.toggle("hidden", !placing);
    if (placing) renderShipsButtons();

    renderMyBoard();
    const canShoot = state.phase === "battle" && state.my_turn;
    renderBoard(enemyBoard, state.enemy_board, {
        onClick: canShoot ? (x, y) => client.emit("shoot", { x, y }) : null,
    });
    enemyBoard.classList.toggle("active", canShoot);

    if (state.phase === "over") {
        setStatus(state.you_lost ? "You lost… 💥" : "You won! 🎉");
    } else if (placing) {
        setStatus(state.remaining_ships.length
            ? (state.message || "Place your boats!")
            : "Waiting for your opponent to place their boats…");
    } else {
        const turn = state.my_turn ? "Your turn: shoot on the enemy board" : "Opponent's turn…";
        setStatus(state.message ? `${state.message} ${turn}` : turn);
    }
}

// Empty boards before the first state.
const emptyGrid = Array.from({ length: BOARD_SIZE }, () => Array(BOARD_SIZE).fill("empty"));
renderBoard(myBoard, emptyGrid);
renderBoard(enemyBoard, emptyGrid);
