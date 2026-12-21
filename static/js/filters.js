const searchBar = document.querySelector("#search-bar");
const statusFilter = document.querySelector("#status-filter");
const filters = document.querySelector(".filters");

const searchInfo = document.createElement("div");
const resultCount = document.createElement("span");
const resetSearch = document.createElement("button");
const noResultsMessage = document.createElement("p");

export function filterEvents() {
    const searchQuery = searchBar.value.trim().toLowerCase();
    const selectedStatus = statusFilter.value;
    const eventCards = document.querySelectorAll(".event-card");
    let visibleCount = 0;
    for (const card of eventCards) {
        const cardStatus = card.dataset.status;
        const title = card.querySelector(".event-title").textContent.trim().toLowerCase();
        const description = card.querySelector(".event-description").textContent.trim().toLowerCase();
        const matchesSearch = (title.includes(searchQuery) || description.includes(searchQuery));
        const matchesStatus = (selectedStatus === "all" || selectedStatus === cardStatus);
        if (matchesSearch && matchesStatus) {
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
    resultCount.classList.add("result-count");
    resetSearch.classList.add("reset-search");
    resetSearch.textContent = "Reset";
    searchInfo.append(resultCount, resetSearch);
    filters.after(searchInfo);
    noResultsMessage.classList.add("no-element-found");
    noResultsMessage.textContent = "No programs found";
    searchInfo.after(noResultsMessage);
    noResultsMessage.hidden = true;
}

export function setupEventListeners() {
    searchBar.addEventListener("input", filterEvents);
    statusFilter.addEventListener("change", filterEvents);
    resetSearch.addEventListener("click", function() {
        searchBar.value = "";
        statusFilter.value = "all";
        filterEvents();
        searchBar.focus();
    });
}