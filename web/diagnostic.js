const statusLine = document.querySelector("#status");
const requests = document.querySelector("#requests");

async function refreshRequests() {
  try {
    const response = await fetch("/diagnostic/requetes");
    const entries = await response.json();
    const seen = new Set();
    const items = [];
    for (const { path, status } of entries) {
      const row = `${status} · ${path}`;
      if (seen.has(row)) {
        continue;
      }

      seen.add(row);
      const item = document.createElement("li");
      item.textContent = row;
      if (status >= 400) {
        item.className = "missing";
      }
      items.push(item);
    }
    requests.replaceChildren(...items);
  } catch (error) {
    console.error(error);
  }
  setTimeout(refreshRequests, 1000);
}

refreshRequests();

async function startPlayer() {
  const player = window.RufflePlayer.newest().createPlayer();
  document.querySelector("#player").append(player);
  const response = await fetch("/diagnostic/config");
  if (!response.ok) {
    throw new Error(`Configuration locale indisponible (${response.status})`);
  }
  const config = await response.json();
  await player.ruffle().load({
    ...config,
    autoplay: "on",
    unmuteOverlay: "hidden",
    allowNetworking: "internal",
  });
  statusLine.textContent = "Ruffle a ouvert le SWF. Les chargements suivants apparaissent sous le lecteur.";
}

startPlayer().catch((error) => {
  statusLine.textContent = "Erreur au lancement · " + error.message;
  console.error(error);
});
