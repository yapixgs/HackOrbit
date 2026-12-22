export class ApiError extends Error {}

export async function fetchEvents() {
    const response = await fetch("/events");
    if (response.ok) {
        return await response.json();
    } else {
        throw new ApiError("Event catalogue temporarily unavailable");
    }
}
