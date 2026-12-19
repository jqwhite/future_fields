"use strict";

const mapData = new Map();
const loadingLayers = new Set();
const failedLayers = new Map();
const statusBox = document.getElementById("map-status");
const retryButton = statusBox.querySelector("button");
let cropRows;
let cropSets;

async function fetchCollection(name) {
    const response = await fetch(name + ".json");
    if (!response.ok) throw new Error(name + " returned HTTP " + response.status);
    const data = await response.json();
    if (name === "fields") {
        cropRows = data.cropRows;
        cropSets = data.cropSets;
    }
    if (name === "boundaries") {
        const fields = await getCollection("fields");
        return {
            type: "FeatureCollection",
            features: fields.features.map(field => ({
                ...field, geometry: data[field.id]
            }))
        };
    }
    return data;
}

function getCollection(name) {
    if (!mapData.has(name)) {
        const request = fetchCollection(name).catch(error => {
            mapData.delete(name);
            throw error;
        });
        mapData.set(name, request);
    }
    return mapData.get(name);
}

function updateMapStatus() {
    statusBox.hidden = loadingLayers.size === 0 && failedLayers.size === 0;
    retryButton.hidden = failedLayers.size === 0;
    statusBox.querySelector("span").textContent = failedLayers.size
        ? "Some map data could not be loaded." : "Loading map data…";
}

retryButton.addEventListener("click", () => {
    for (const retry of Array.from(failedLayers.values())) retry();
});

function loadMapLayer(layer, name, map) {
    let pending = false;
    let populated = false;
    async function show() {
        if (populated) return;
        loadingLayers.add(layer);
        failedLayers.delete(layer);
        updateMapStatus();
        if (pending) return;
        pending = true;
        try {
            const collection = await getCollection(name);
            if (map.hasLayer(layer)) {
                layer.addData(collection);
                populated = true;
            }
        } catch (error) {
            layer.clearLayers();
            if (map.hasLayer(layer)) failedLayers.set(layer, show);
            console.error(error);
        } finally {
            pending = false;
            loadingLayers.delete(layer);
            updateMapStatus();
        }
    }
    layer.on("add", show);
    layer.on("remove", () => {
        failedLayers.delete(layer);
        loadingLayers.delete(layer);
        updateMapStatus();
    });
}

function mapPopupValue(properties, key) {
    const value = properties[key];
    if (!key.startsWith("Recommended_Crops_") || !key.endsWith("_html")) {
        return value == null ? "" : value;
    }
    const wrapper = document.createElement("div");
    wrapper.className = "crop-list";
    const table = document.createElement("table");
    table.setAttribute("aria-label", "Suitable crops");
    const heading = table.createTHead().insertRow();
    const labels = ["Scientific name", "Common name", "Notes"];
    for (const label of labels) {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.textContent = label;
        heading.append(cell);
    }
    const body = table.createTBody();
    for (const index of cropSets[value]) {
        const row = body.insertRow();
        for (const [column, text] of cropRows[index].entries()) {
            const cell = row.insertCell();
            cell.dataset.label = labels[column];
            cell.textContent = text;
        }
    }
    wrapper.append(table);
    return wrapper.outerHTML;
}

function renderMapPopup(container, markup) {
    container.innerHTML = markup;
    const list = container.querySelector(".crop-list");
    if (list) {
        const row = list.closest("tr");
        container.append(list);
        row.remove();
    }
}

const legend = document.getElementById("legend-content");
const toggle = document.getElementById("legend-toggle");
function setLegend(open) {
    legend.hidden = !open;
    toggle.textContent = open ? "Hide Legend" : "Show Legend";
    toggle.setAttribute("aria-expanded", String(open));
}
toggle.onclick = () => setLegend(legend.hidden);
setLegend(!window.matchMedia("(max-width: 600px)").matches);

// Read color inputs from the loaded feature, not the original Folium export's
// generated case list. That list cannot follow score-data-only updates.
function futureFieldsGradient(value, low, high) {
    const stops = [[178, 34, 34], [255, 255, 255], [100, 149, 237]];
    const t = Math.max(0, Math.min(1, (value - low) / (high - low))) * 2;
    const i = Math.min(1, Math.floor(t));
    const rgb = stops[i].map((v, j) => Math.round(v + (stops[i + 1][j] - v) * (t - i)));
    return "#" + rgb.map(v => v.toString(16).padStart(2, "0")).join("");
}
