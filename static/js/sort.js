export function sortEvents(programmes, order) {
    if (order === "name-asc") {
        programmes.sort((a, b) => a.name.localeCompare(b.name));
    }
    return programmes;
}
