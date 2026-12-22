function compareDeadlines(a, b, order) {
    if (a.end_date == null && b.end_date == null) {
        return 0;
    }
    if (a.end_date == null) {
        return 1;
    }
    if (b.end_date == null) {
        return -1;
    }
    const dateA = new Date(a.end_date);
    const dateB = new Date(b.end_date);
    return order === "deadline-asc" ? dateA - dateB : dateB - dateA;
}

export function sortEvents(programmes, order) {
    if (order === "name-asc") {
        programmes.sort((a, b) => a.name.localeCompare(b.name));
    } else if (order === "name-desc") {
        programmes.sort((a, b) => b.name.localeCompare(a.name));
    } else if (order === "deadline-asc" || order === "deadline-desc") {
        programmes.sort((a, b) => compareDeadlines(a, b, order));
    }
    return programmes;
}
