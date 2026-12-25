const username = document.getElementById('id_username');
const hint = document.getElementById('availability');

username.oninput = function () {
    hint.textContent = '';
};

username.onblur = async function () {
    const name = username.value.trim();
    if (!name) return;

    try {
        const response = await fetch(hint.dataset.url + '?username=' + encodeURIComponent(name));
        const data = await response.json();
        if (name === username.value.trim()) hint.textContent = data.message;
    } catch {
        hint.textContent = 'Could not check username. Try again.';
    }
};
