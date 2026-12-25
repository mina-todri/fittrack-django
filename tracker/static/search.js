const form = document.getElementById('search');
const results = document.getElementById('results');
let timer;
let lastSearch = 0;

async function search() {
    const current = ++lastSearch;
    const params = new URLSearchParams(new FormData(form));
    try {
        const response = await fetch('?ajax=1&' + params);
        if (!response.ok || response.redirected) throw new Error();
        const html = await response.text();
        // Ignore an older search if it finished late.
        if (current === lastSearch) results.innerHTML = html;
    } catch {
        results.textContent = 'Search failed. Refresh the page and try again.';
    }
}

form.oninput = function () {
    clearTimeout(timer);
    timer = setTimeout(search, 250);
};

form.onsubmit = function (event) {
    event.preventDefault();
    clearTimeout(timer);
    search();
};

document.getElementById('clear').onclick = function () {
    for (const field of form.querySelectorAll('input, select')) field.value = '';
    clearTimeout(timer);
    search();
};
