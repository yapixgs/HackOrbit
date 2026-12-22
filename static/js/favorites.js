const FAVORITES_KEY = "hackorbit-favorites";

export function getFavorites() {
    try {
        const storedFavorites = localStorage.getItem(FAVORITES_KEY);
        const favorites = JSON.parse(storedFavorites);
        return Array.isArray(favorites) ? favorites : [];
    } catch (error) {
        console.error(error);
        return [];
    }
}

function saveFavorites(favorites) {
    try {
        localStorage.setItem(FAVORITES_KEY, JSON.stringify(favorites));
    } catch (error) {
        console.error(error);
    }
}

export function isFavorite(programmeName) {
    const favorites = getFavorites();
    const normalizedName = programmeName.trim().toLowerCase();
    return favorites.includes(normalizedName);
}

export function toggleFavorite(programmeName) {
    const favorites = getFavorites();
    const normalizedName = programmeName.trim().toLowerCase();
    if (favorites.includes(normalizedName)) {
        const updatedFavorites = favorites.filter((favorite) => favorite !== normalizedName);
        saveFavorites(updatedFavorites);
    } else {
        favorites.push(normalizedName);
        saveFavorites(favorites);
    }
}
