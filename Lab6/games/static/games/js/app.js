document.addEventListener('DOMContentLoaded', () => {
    // Elementy filtrów i listy gier
    const btnFetch = document.getElementById('btn-fetch');
    const filterAvailable = document.getElementById('filter-available');
    const filterGenre = document.getElementById('filter-genre');
    const filterStatus = document.getElementById('filter-status');
    const filterPlatform = document.getElementById('filter-platform');
    const filterDeckSup = document.getElementById('filter-decksup');
    const filterSearch = document.getElementById('filter-search');
    const filterSort = document.getElementById('filter-sort');
    const apiUrlPreview = document.getElementById('api-url-preview');

    const loadingSpinner = document.getElementById('loading-spinner');
    const errorBox = document.getElementById('error-box');
    const errorDetails = document.getElementById('error-details');
    const emptyBox = document.getElementById('empty-box');
    const summaryBar = document.getElementById('summary-bar');
    const summaryCount = document.getElementById('summary-count');
    const gamesContainer = document.getElementById('games-container');

    // Elementy formularza dodawania gry (Lab 6)
    const itemForm = document.getElementById('item-form');
    const formMessage = document.getElementById('form-message');
    const btnSubmit = document.getElementById('btn-submit');

    // Pomocnik do pobierania cookie CSRF w razie potrzeby
    function getCsrfToken() {
        const tokenInput = itemForm ? itemForm.querySelector('[name=csrfmiddlewaretoken]') : null;
        if (tokenInput && tokenInput.value) {
            return tokenInput.value;
        }
        const cookies = document.cookie ? document.cookie.split(';') : [];
        for (let cookie of cookies) {
            const trimmed = cookie.trim();
            if (trimmed.startsWith('csrftoken=')) {
                return decodeURIComponent(trimmed.substring('csrftoken='.length));
            }
        }
        return '';
    }

    function showFormMessage(text, isSuccess) {
        if (!formMessage) return;
        formMessage.textContent = text;
        formMessage.classList.remove('hidden', 'msg-success', 'msg-error');
        formMessage.classList.add(isSuccess ? 'msg-success' : 'msg-error');
    }

    function clearFormMessage() {
        if (!formMessage) return;
        formMessage.textContent = '';
        formMessage.classList.add('hidden');
        formMessage.classList.remove('msg-success', 'msg-error');
    }

    // Obsługa dodawania nowej gry (Lab 6 - Zadanie 4 i 5)
    if (itemForm) {
        itemForm.addEventListener('submit', async (event) => {
            event.preventDefault();
            clearFormMessage();

            const formData = new FormData(itemForm);
            const data = Object.fromEntries(formData.entries());

            // Obsługa pól typu checkbox
            const availableInput = document.getElementById('form-available');
            const decksupInput = document.getElementById('form-decksup');
            data.available = availableInput ? availableInput.checked : true;
            data.decksup = decksupInput ? decksupInput.checked : false;

            const csrfToken = getCsrfToken();

            if (btnSubmit) btnSubmit.disabled = true;

            try {
                const response = await fetch('/api/gry/dodaj/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(result.error || 'Nie udało się dodać rekordu.');
                }

                // Sukces: wyświetlenie komunikatu, wyczyszczenie formularza, odświeżenie listy
                showFormMessage(result.message || `Gra "${result.title}" została pomyślnie dodana!`, true);
                itemForm.reset();

                // Przywrócenie domyślnych wartości po reset
                const yearField = document.getElementById('form-year');
                const ratingField = document.getElementById('form-rating');
                const priceField = document.getElementById('form-price');
                if (yearField) yearField.value = new Date().getFullYear();
                if (ratingField) ratingField.value = 8;
                if (priceField) priceField.value = '149.99';
                if (availableInput) availableInput.checked = true;

                // Natychmiastowe odświeżenie listy gier w tle bez przeładowania strony
                await loadGames();

            } catch (err) {
                console.error('Błąd podczas dodawania gry:', err);
                showFormMessage(err.message || 'Wystąpił błąd podczas dodawania rekordu.', false);
            } finally {
                if (btnSubmit) btnSubmit.disabled = false;
            }
        });
    }

    // Budowanie adresu URL z parametrami zapytania ORM
    function buildApiUrl() {
        const params = new URLSearchParams();

        if (filterAvailable && filterAvailable.value !== '') {
            params.append('available', filterAvailable.value);
        }
        if (filterGenre && filterGenre.value !== '') {
            params.append('genre', filterGenre.value);
        }
        if (filterStatus && filterStatus.value !== '') {
            params.append('status', filterStatus.value);
        }
        if (filterPlatform && filterPlatform.value !== '') {
            params.append('platform', filterPlatform.value);
        }
        if (filterDeckSup && filterDeckSup.value !== '') {
            params.append('decksup', filterDeckSup.value);
        }
        const search = filterSearch ? filterSearch.value.trim() : '';
        if (search !== '') {
            params.append('search', search);
        }
        if (filterSort && filterSort.value !== '') {
            params.append('sort', filterSort.value);
        }

        const query = params.toString();
        return query ? `/api/gry/?${query}` : '/api/gry/';
    }

    function updatePreview() {
        if (apiUrlPreview) {
            apiUrlPreview.textContent = buildApiUrl();
        }
    }

    [filterAvailable, filterGenre, filterStatus, filterPlatform, filterDeckSup, filterSort].forEach(select => {
        if (select) {
            select.addEventListener('change', updatePreview);
        }
    });
    if (filterSearch) {
        filterSearch.addEventListener('input', updatePreview);
    }

    // Asynchroniczne pobieranie i wyświetlanie gier
    async function loadGames() {
        const url = buildApiUrl();
        updatePreview();

        if (btnFetch) btnFetch.disabled = true;
        if (loadingSpinner) loadingSpinner.classList.remove('hidden');
        if (errorBox) errorBox.classList.add('hidden');
        if (emptyBox) emptyBox.classList.add('hidden');
        if (summaryBar) summaryBar.classList.add('hidden');
        if (gamesContainer) gamesContainer.replaceChildren();

        try {
            const response = await fetch(url);

            if (!response.ok) {
                throw new Error(`Błąd HTTP ${response.status}`);
            }

            const data = await response.json();
            const items = data.items || [];

            if (items.length === 0) {
                if (emptyBox) emptyBox.classList.remove('hidden');
                return;
            }

            renderList(items);

            const total = typeof data.count === 'number' ? data.count : items.length;
            if (summaryCount) summaryCount.textContent = `Wyniki: ${items.length} z ${total}`;
            if (summaryBar) summaryBar.classList.remove('hidden');

        } catch (err) {
            console.error('Błąd pobierania danych:', err);
            if (errorDetails) errorDetails.textContent = err.message || 'Nie udało się pobrać danych.';
            if (errorBox) errorBox.classList.remove('hidden');
        } finally {
            if (loadingSpinner) loadingSpinner.classList.add('hidden');
            if (btnFetch) btnFetch.disabled = false;
        }
    }

    function createMetaItem(text) {
        const span = document.createElement('span');
        span.textContent = text;
        return span;
    }

    function createSeparator() {
        const span = document.createElement('span');
        span.classList.add('meta-separator');
        span.textContent = '|';
        return span;
    }

    function createStatusBadge(game) {
        const badge = document.createElement('span');
        badge.classList.add('game-status', `status-${(game.status || 'owned').toLowerCase()}`);
        badge.textContent = game.status_display || game.status;
        return badge;
    }

    function renderList(games) {
        if (!gamesContainer) return;
        gamesContainer.replaceChildren();

        games.forEach(game => {
            const item = document.createElement('div');
            item.classList.add('game-item');

            const header = document.createElement('div');
            header.classList.add('game-header');

            const title = document.createElement('h3');
            title.classList.add('game-title');
            title.textContent = game.title;

            const badgeGroup = document.createElement('div');
            badgeGroup.classList.add('badge-group');
            badgeGroup.appendChild(createStatusBadge(game));

            const availability = document.createElement('span');
            availability.classList.add('game-status');
            if (game.available) {
                availability.classList.add('status-available');
                availability.textContent = 'Dostępna';
            } else {
                availability.classList.add('status-unavailable');
                availability.textContent = 'Niedostępna';
            }
            badgeGroup.appendChild(availability);

            header.appendChild(title);
            header.appendChild(badgeGroup);

            const meta = document.createElement('div');
            meta.classList.add('game-meta');

            meta.appendChild(createMetaItem(`Gatunek: ${game.genre}`));
            meta.appendChild(createSeparator());
            meta.appendChild(createMetaItem(`Platforma: ${game.platform_display || game.platform}`));
            meta.appendChild(createSeparator());
            meta.appendChild(createMetaItem(`Rok: ${game.release_year}`));
            meta.appendChild(createSeparator());
            meta.appendChild(createMetaItem(`Ocena: ${game.rating}/10`));
            meta.appendChild(createSeparator());
            meta.appendChild(createMetaItem(`Cena: ${game.price} zł`));
            if (game.decksup) {
                meta.appendChild(createSeparator());
                meta.appendChild(createMetaItem(`SteamOS: Tak`));
            }

            const desc = document.createElement('p');
            desc.classList.add('game-description');
            desc.textContent = game.description;

            const footer = document.createElement('div');
            footer.classList.add('game-footer');

            const left = document.createElement('span');
            left.textContent = `ID: ${game.id}`;
            if (game.developer) {
                left.textContent += ` | Studio: ${game.developer}`;
            }

            const right = document.createElement('span');
            const dates = [];
            if (game.completion_date) {
                dates.push(`Ukończono: ${game.completion_date}`);
            }
            if (game.added_date) {
                dates.push(`Dodano: ${game.added_date}`);
            }
            right.textContent = dates.join(' | ');

            footer.appendChild(left);
            footer.appendChild(right);

            item.appendChild(header);
            item.appendChild(meta);
            item.appendChild(desc);
            item.appendChild(footer);

            gamesContainer.appendChild(item);
        });
    }

    if (btnFetch) {
        btnFetch.addEventListener('click', (e) => {
            e.preventDefault();
            loadGames();
        });
    }

    updatePreview();
    loadGames();
});