const date_display_options = {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    timeZone: "UTC"
};


function createEventHeader(programme) {
    const event_header = document.createElement("div");
    event_header.classList.add("event-header");
    const event_identity = document.createElement("div");
    event_identity.classList.add("event-identity");
    if (programme.logo_url != null) {
        const event_logo = document.createElement("img");
        event_logo.addEventListener("error", function() {
            event_logo.remove();
        });
        event_logo.classList.add("event-logo");
        event_logo.src = programme.logo_url;
        event_logo.alt = "";
        event_identity.append(event_logo);
    }
    const event_name = document.createElement("h2");
    event_name.classList.add("event-title");
    event_name.textContent = programme.name;
    event_identity.append(event_name);
    const event_status = document.createElement("span");
    event_status.classList.add("event-status", `status-${programme.status}`);
    event_status.textContent = programme.status;
    event_header.append(event_identity, event_status);
    return event_header;
}

function createEventDescription(programme) {
    const event_description = document.createElement("p");
    event_description.classList.add("event-description");
    event_description.textContent = programme.description ?? "No description available";
    return event_description;
}

function createEventDeadline(programme) {
    const event_deadline = document.createElement("p");
    event_deadline.classList.add("event-deadline");
    if (programme.end_date != null) {
        const date = new Date(programme.end_date);
        const format_date = date.toLocaleDateString("fr-FR", date_display_options);
        event_deadline.textContent = "Ends on "+format_date;
    }
    else {
        event_deadline.textContent = "No deadline";
    }
    return event_deadline;
}

function createEventFooter(programme) {
    const event_link = document.createElement("a");
    event_link.classList.add("event-link");
    if (programme.url == null) {
        event_link.textContent = "No website";
    }
    else {
        event_link.textContent = "Visit website";
        event_link.href = programme.url;
        event_link.target = "_blank";
        event_link.rel = "noopener noreferrer";
    }
    const event_footer = document.createElement("div");
    event_footer.classList.add("event-footer");
    event_footer.append(event_link);
    if (programme.slack_url != null && programme.slack_channel != null) {
        const event_slack = document.createElement("a");
        event_slack.classList.add("event-slack");
        event_slack.href = programme.slack_url;
        event_slack.textContent = `#${programme.slack_channel}`;
        event_slack.target = "_blank";
        event_slack.rel = "noopener noreferrer";
        event_footer.append(event_slack);
    }
    return event_footer;
}

function createEventCard(programme) {
    const event_header = createEventHeader(programme);
    const event_description = createEventDescription(programme);
    const event_deadline = createEventDeadline(programme);
    const event_footer = createEventFooter(programme);
    const event_card = document.createElement("li");
    event_card.classList.add("event-card");
    event_card.dataset.status = programme.status;
    event_card.append(event_header, event_description, event_deadline, event_footer);
    return event_card;
}

const list = document.querySelector("ul");

function displayError(message) {
    const message_erreur = document.createElement("h2");
    console.error(message);
    message_erreur.append(message);
    document.body.append(message_erreur);
}

function filter_events() {
    const search_query = search_bar.value.trim().toLowerCase();
    const filter_query = status_filter.value;
    const data = document.querySelectorAll(".event-card");
    let visible_count = 0;
    for (const card of data) {
        const card_status = card.dataset.status;
        const title = card.querySelector(".event-title").textContent.trim().toLowerCase();
        const description = card.querySelector(".event-description").textContent.trim().toLowerCase();
        const matches_search = (title.includes(search_query) || description.includes(search_query));
        const matches_status = (filter_query === "all" || filter_query === card_status);
        if (matches_search && matches_status) {
            card.style.display = "";
            visible_count++;
        } else {
            card.style.display = "none";
        }
    }
    result_count.textContent = `${visible_count} of ${data.length} programs`;
    no_element_found.hidden = visible_count > 0 || data.length === 0;
}

const search_bar = document.querySelector("#search-bar");
const search_info = document.createElement("div");
search_info.classList.add("search-info");
const result_count = document.createElement("span");
result_count.classList.add("result-count");
const reset_search = document.createElement("button");
reset_search.classList.add("reset-search");
reset_search.textContent = "Reset";
search_info.append(result_count, reset_search);
search_bar.after(search_info);
const no_element_found = document.createElement("p");
no_element_found.classList.add("no-element-found");
no_element_found.textContent = "No programs found";
search_info.after(no_element_found);
no_element_found.hidden = true;

const status_filter = document.querySelector("#status-filter");
search_bar.addEventListener("input", filter_events);
status_filter.addEventListener("change", filter_events);
reset_search.addEventListener("click", function() {
    search_bar.value = "";
    status_filter.value = "all";
    filter_events();
    search_bar.focus();
});

const message_erreur = document.createElement("h2");
try {
    const reponse = await fetch("/events");
    if (!reponse.ok) {
        displayError("Event catalogue temporarily unavailable");
    } else {
        const programmes = await reponse.json();
        if (programmes.length === 0) {
            message_erreur.append("No event available");
            document.body.append(message_erreur);
        }
        for (const programme of programmes) {
            list.append(createEventCard(programme));
        }
    }
    filter_events();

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