const dateDisplayOptions = {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    timeZone: "UTC"
};

const eventList = document.querySelector("ul");
const searchBar = document.querySelector("#search-bar");
const statusFilter = document.querySelector("#status-filter");

const searchInfo = document.createElement("div");
const resultCount = document.createElement("span");
const resetSearch = document.createElement("button");
const noResultsMessage = document.createElement("p");

function createEventHeader(programme) {
    const eventHeader = document.createElement("div");
    eventHeader.classList.add("event-header");
    const eventIdentity = document.createElement("div");
    eventIdentity.classList.add("event-identity");
    if (programme.logo_url != null) {
        const eventLogo = document.createElement("img");
        eventLogo.addEventListener("error", function() {
            eventLogo.remove();
        });
        eventLogo.classList.add("event-logo");
        eventLogo.src = programme.logo_url;
        eventLogo.alt = "";
        eventIdentity.append(eventLogo);
    }
    const eventName = document.createElement("h2");
    eventName.classList.add("event-title");
    eventName.textContent = programme.name;
    eventIdentity.append(eventName);
    const eventStatus = document.createElement("span");
    eventStatus.classList.add("event-status", `status-${programme.status}`);
    eventStatus.textContent = programme.status;
    eventHeader.append(eventIdentity, eventStatus);
    return eventHeader;
}

function createEventDescription(programme) {
    const eventDescription = document.createElement("p");
    eventDescription.classList.add("event-description");
    eventDescription.textContent = programme.description ?? "No description available";
    return eventDescription;
}

function createEventDeadline(programme) {
    const eventDeadline = document.createElement("p");
    eventDeadline.classList.add("event-deadline");
    if (programme.end_date != null) {
        const date = new Date(programme.end_date);
        const formattedDate = date.toLocaleDateString("fr-FR", dateDisplayOptions);
        eventDeadline.textContent = "Ends on "+formattedDate;
    }
    else {
        eventDeadline.textContent = "No deadline";
    }
    return eventDeadline;
}

function createEventFooter(programme) {
    const eventLink = document.createElement("a");
    eventLink.classList.add("event-link");
    if (programme.url == null) {
        eventLink.textContent = "No website";
    }
    else {
        eventLink.textContent = "Visit website";
        eventLink.href = programme.url;
        eventLink.target = "_blank";
        eventLink.rel = "noopener noreferrer";
    }
    const eventFooter = document.createElement("div");
    eventFooter.classList.add("event-footer");
    eventFooter.append(eventLink);
    if (programme.slack_url != null && programme.slack_channel != null) {
        const eventSlack = document.createElement("a");
        eventSlack.classList.add("event-slack");
        eventSlack.href = programme.slack_url;
        eventSlack.textContent = `#${programme.slack_channel}`;
        eventSlack.target = "_blank";
        eventSlack.rel = "noopener noreferrer";
        eventFooter.append(eventSlack);
    }
    return eventFooter;
}

function createEventCard(programme) {
    const eventHeader = createEventHeader(programme);
    const eventDescription = createEventDescription(programme);
    const eventDeadline = createEventDeadline(programme);
    const eventFooter = createEventFooter(programme);
    const eventCard = document.createElement("li");
    eventCard.classList.add("event-card");
    eventCard.dataset.status = programme.status;
    eventCard.append(eventHeader, eventDescription, eventDeadline, eventFooter);
    return eventCard;
}

function displayError(message) {
    const errorMessage = document.createElement("h2");
    console.error(message);
    errorMessage.append(message);
    document.body.append(errorMessage);
}

function filterEvents() {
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

function setupSearchUI() {
    searchInfo.classList.add("search-info");
    resultCount.classList.add("result-count");
    resetSearch.classList.add("reset-search");
    resetSearch.textContent = "Reset";
    searchInfo.append(resultCount, resetSearch);
    searchBar.after(searchInfo);
    noResultsMessage.classList.add("no-element-found");
    noResultsMessage.textContent = "No programs found";
    searchInfo.after(noResultsMessage);
    noResultsMessage.hidden = true;
}

function setupEventListeners() {
    searchBar.addEventListener("input", filterEvents);
    statusFilter.addEventListener("change", filterEvents);
    resetSearch.addEventListener("click", function() {
        searchBar.value = "";
        statusFilter.value = "all";
        filterEvents();
        searchBar.focus();
    });
}

async function loadEvents() {
    const errorMessage = document.createElement("h2");
    try {
        const response = await fetch("/events");
        if (!response.ok) {
            displayError("Event catalogue temporarily unavailable");
        } else {
            const programmes = await response.json();
            if (programmes.length === 0) {
                errorMessage.append("No event available");
                document.body.append(errorMessage);
            }
            for (const programme of programmes) {
                eventList.append(createEventCard(programme));
            }
        }
        filterEvents();

    } catch (error) {
        console.error(error);
        if (error instanceof SyntaxError) {
            displayError("Invalid data received from the server");
        } else if (error instanceof TypeError) {
            displayError("Unable to connect to the server");
        } else {
            displayError("An unexpected error occurred");
        }
    }
}

setupSearchUI();
setupEventListeners();
await loadEvents();