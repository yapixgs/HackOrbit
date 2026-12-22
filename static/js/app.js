import { createEventCard } from "./cards.js";
import { filterEvents, setupSearchUI, setupEventListeners, populateTypeFilter } from "./filters.js";
import { fetchEvents, ApiError } from "./api.js";

const eventList = document.querySelector("ul");

function displayError(message) {
    const errorMessage = document.createElement("h2");
    console.error(message);
    errorMessage.append(message);
    document.body.append(errorMessage);
}

async function loadEvents() {
    const errorMessage = document.createElement("h2");
    try {
        const programmes = await fetchEvents();
        populateTypeFilter(programmes);
        if (programmes.length === 0) {
            errorMessage.append("No event available");
            document.body.append(errorMessage);
        }
        for (const programme of programmes) {
            eventList.append(createEventCard(programme));
        }
        filterEvents();
    } catch (error) {
        console.error(error);
        if (error instanceof SyntaxError) {
            displayError("Invalid data received from the server");
        } else if (error instanceof TypeError) {
            displayError("Unable to connect to the server");
        } else if (error instanceof ApiError) {
            displayError(error.message);
        } else {
            displayError("An unexpected error occurred");
        }
    }
}

setupSearchUI();
setupEventListeners();
await loadEvents();
