import { isFavorite } from "./favorites.js";

const searchBar = document.querySelector("#search-bar");
const statusFilter = document.querySelector("#status-filter");
const filters = document.querySelector(".filters");
const typeFilter = document.querySelector("#type-filter");
const sortOrder = document.querySelector("#sort-order");

const searchInfo = document.createElement("div");
const resultCount = document.createElement("span");
const resetSearch = document.createElement("button");
const noResultsMessage = document.createElement("p");
const favoritesLabel = document.createElement("label");
const favoritesOnly = document.createElement("input");

function getProjectTypes(programmes) {
    const projectTypes = new Set();
    for (const programme of programmes) {
        for (const type of programme.project_types ?? []) {
            projectTypes.add(type);
        }
    }
    return projectTypes;
}

export function populateTypeFilter(programmes) {
    const projectTypes = getProjectTypes(programmes);
    for (const type of projectTypes) {
        const option = document.createElement("option");
        option.value = type;
        option.textContent = type;
        typeFilter.append(option);
    }
}

export function filterEvents() {
    const searchQuery = searchBar.value.trim().toLowerCase();
    const selectedStatus = statusFilter.value;
    const selectedType = typeFilter.value;
    const showFavoritesOnly = favoritesOnly.checked;
    const eventCards = document.querySelectorAll(".event-card");
    let visibleCount = 0;
    for (const card of eventCards) {
        const cardStatus = card.dataset.status;
        const cardTypes = JSON.parse(card.dataset.projectTypes);
        const title = card.querySelector(".event-title").textContent.trim().toLowerCase();
        const description = card
            .querySelector(".event-description")
            .textContent.trim()
            .toLowerCase();
        const matchesSearch = title.includes(searchQuery) || description.includes(searchQuery);
        const matchesStatus = selectedStatus === "all" || selectedStatus === cardStatus;
        const matchesType = selectedType === "all" || cardTypes.includes(selectedType);
        const matchesFavorite = !showFavoritesOnly || isFavorite(title);
        if (matchesSearch && matchesStatus && matchesType && matchesFavorite) {
            card.style.display = "";
            visibleCount++;
        } else {
            card.style.display = "none";
        }
    }
    resultCount.textContent = `${visibleCount} of ${eventCards.length} programs`;
    noResultsMessage.hidden = visibleCount > 0 || eventCards.length === 0;
}

export function setupSearchUI() {
    searchInfo.classList.add("search-info");
    favoritesOnly.type = "checkbox";
    favoritesLabel.classList.add("favorites-label");
    favoritesLabel.append(favoritesOnly, "Favorites only");
    resultCount.classList.add("result-count");
    resetSearch.classList.add("reset-search");
    resetSearch.textContent = "Reset";
    searchInfo.append(resultCount, favoritesLabel, resetSearch);
    filters.after(searchInfo);
    noResultsMessage.classList.add("no-element-found");
    noResultsMessage.textContent = "No programs found";
    searchInfo.after(noResultsMessage);
    noResultsMessage.hidden = true;
}

export function setupEventListeners() {
    searchBar.addEventListener("input", filterEvents);
    statusFilter.addEventListener("change", filterEvents);
    typeFilter.addEventListener("change", filterEvents);
    favoritesOnly.addEventListener("change", filterEvents);
    document.addEventListener("favoritesChanged", filterEvents);
    resetSearch.addEventListener("click", function () {
        searchBar.value = "";
        statusFilter.value = "all";
        typeFilter.value = "all";
        favoritesOnly.checked = false;
        sortOrder.value = "deadline-asc";
        sortOrder.dispatchEvent(new Event("change"));
        searchBar.focus();
    });
}
