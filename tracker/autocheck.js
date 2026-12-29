// ─── AUTOCHECK (version personnelle, locale) ──────────────────────────────────
// Coche les insectes reconnus en simulant un clic sur la case (son, compteur,
// sauvegarde et coop/race fonctionnent comme un clic manuel).
// Reçoit les prises (et les demandes de remise à zéro) d'AC Bug Tracker
// via ws://localhost:8765, dans une source Navigateur OBS ou un navigateur.
(function () {
    const WS_URL = "ws://localhost:8765";
    const params = new URLSearchParams(location.search);

    const gameSel = document.getElementById("gameSelect");
    const catSel  = document.getElementById("categorySelect");
    const wantGame = params.get("game") || "cf";
    const wantCat  = params.get("cat")  || "bugs";
    if (gameSel && catSel && (gameSel.value !== wantGame || catSel.value !== wantCat)) {
        gameSel.value = wantGame;
        catSel.value  = wantCat;
        gameSel.dispatchEvent(new Event("change"));
    }

    const badge = document.createElement("div");
    badge.id = "acBadge";
    // Pas de badge dans OBS (il apparaîtrait sur le stream), ni avec ?badge=off
    if (params.get("badge") !== "off" && !window.obsstudio) document.body.appendChild(badge);
    window.acSetBadge = function (text, state) {
        badge.textContent = text;
        badge.className = state || "";
    };

    function findCell(name, category) {
        const folder = "/" + (category || "bugs") + "/";
        for (const cell of document.querySelectorAll(".cell")) {
            const label = cell.querySelector(".name");
            const img   = cell.querySelector("img");
            if (label && label.textContent.trim() === name && img && img.src.includes(folder)) return cell;
        }
        return null;
    }

    window.acAutocheck = function (name, game, category) {
        if (game && gameSel && gameSel.value !== game) {
            console.warn("[autocheck] prise pour un autre jeu ignorée :", game, name); return;
        }
        const cell = findCell(name, category);
        if (!cell) { console.warn("[autocheck] case introuvable :", name); return; }
        if (cell.classList.contains("caught-bugs")) return;  // déjà cochée : ne jamais décocher
        cell.click();
    };

    // Remise à zéro demandée depuis l'icône AC Bug Tracker : on réutilise le bouton
    // Reset du tracker (coop/race compris), sans la boîte de confirmation.
    function resetRun() {
        const btn = document.getElementById("reset");
        if (!btn) return;
        const realConfirm = window.confirm;
        window.confirm = () => true;
        try { btn.click(); } finally { window.confirm = realConfirm; }
    }

    // Case cochée à la main (vrai clic de souris) : on prévient AC Bug Tracker, qui la reporte
    // sur la Google Sheet si elle est configurée. Les décochages ne sont jamais reportés.
    let socket = null;
    document.addEventListener("click", (ev) => {
        if (!ev.isTrusted) return;                       // clics simulés par l'autocheck : déjà envoyés
        const cell = ev.target.closest && ev.target.closest(".cell");
        const label = cell && cell.querySelector(".name");
        if (!label) return;
        // On regarde l'état AVANT le clic (on est en phase de capture, le tracker n'a pas encore basculé
        // la case). Le regarder après ne marche pas pour le dernier insecte : l'animation de fin
        // retire alors la couleur de toutes les cases pendant quelques secondes.
        if (cell.classList.contains("caught-bugs")) return;   // case déjà cochée : ce clic la décoche
        if (socket && socket.readyState === 1)
            socket.send(JSON.stringify({ type: "manual_check", name: label.textContent.trim() }));
    }, true);

    function connect() {
        let ws;
        try { ws = new WebSocket(WS_URL); } catch (e) { setTimeout(connect, 3000); return; }
        socket = ws;
        ws.onopen    = () => window.acSetBadge("Autocheck: connected", "ok");
        ws.onmessage = (ev) => {
            try {
                const msg = JSON.parse(ev.data);
                if (msg.type === "creature_caught" && msg.name) window.acAutocheck(msg.name, msg.game, msg.category);
                if (msg.type === "reset") resetRun();
            } catch (e) {}
        };
        ws.onclose = () => { window.acSetBadge("Autocheck: waiting for AC Bug Tracker", ""); setTimeout(connect, 3000); };
    }

    window.acSetBadge("Autocheck: waiting for AC Bug Tracker", "");
    connect();
})();
