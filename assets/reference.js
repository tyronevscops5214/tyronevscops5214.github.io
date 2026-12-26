'use strict';

const { version, rows } = window.methodCatalog;
const query = document.querySelector('#query');
const areaFilter = document.querySelector('#area');
const status = document.querySelector('#method-status');
const results = document.querySelector('#method-results');
const previous = document.querySelector('#previous');
const next = document.querySelector('#next');
const pageSize = 25;
let page = 0;

for (const area of new Set(rows.map(row => row[0]))) {
    areaFilter.add(new Option(area, area));
}

function render() {
    const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const matches = rows.filter(([area, owner, , signature]) =>
        (!areaFilter.value || area === areaFilter.value) &&
        terms.every(term => `${owner} ${signature}`.toLowerCase().includes(term)));
    const start = page * pageSize;
    const entries = matches.slice(start, start + pageSize).map(([, owner, , signature]) => {
        const entry = document.createElement('article');
        const label = document.createElement('h3');
        const code = document.createElement('code');
        label.textContent = owner;
        code.textContent = signature;
        entry.append(label, code);
        return entry;
    });
    results.replaceChildren(...entries);
    status.textContent = matches.length
        ? `${start + 1}–${start + entries.length} of ${matches.length.toLocaleString()} methods · v${version}`
        : 'No methods match your search.';
    previous.disabled = page === 0;
    next.disabled = start + pageSize >= matches.length;
}

function resetPage() {
    page = 0;
    render();
}

query.addEventListener('input', resetPage);
areaFilter.addEventListener('change', resetPage);
query.form.addEventListener('submit', event => event.preventDefault());
previous.addEventListener('click', () => { page--; render(); });
next.addEventListener('click', () => { page++; render(); });
render();
