const dateDisplayOptions = {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    timeZone: "UTC"
};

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

export function createEventCard(programme) {
    const eventHeader = createEventHeader(programme);
    const eventDescription = createEventDescription(programme);
    const eventDeadline = createEventDeadline(programme);
    const eventFooter = createEventFooter(programme);
    const eventCard = document.createElement("li");
    eventCard.classList.add("event-card");
    eventCard.dataset.status = programme.status;
    eventCard.dataset.projectTypes = JSON.stringify(programme.project_types ?? []);
    eventCard.append(eventHeader, eventDescription, eventDeadline, eventFooter);
    return eventCard;
}
