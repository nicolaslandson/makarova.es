(function () {
    const list = document.querySelector(".blog-list");
    if (!list) return;

    const cards = Array.from(list.querySelectorAll(".blog-card"));
    if (!cards.length) return;

    const allowedPerPage = [5, 10, 20];
    const toolbar = document.querySelector(".blog-toolbar");
    const pagination = document.querySelector(".blog-pagination");
    const status = document.querySelector(".blog-status");
    const perButtons = Array.from(document.querySelectorAll("[data-per-page]"));

    function readState() {
        const params = new URLSearchParams(window.location.search);
        const perRaw = params.get("per") || "5";
        const perPage = perRaw === "all" ? cards.length : Number(perRaw);
        const page = Number(params.get("page") || "1");
        return {
            perPage: allowedPerPage.includes(perPage) || perRaw === "all" ? perPage : 5,
            perKey: perRaw === "all" ? "all" : String(allowedPerPage.includes(perPage) ? perPage : 5),
            page: Number.isFinite(page) && page > 0 ? page : 1,
        };
    }

    function writeState(page, perKey) {
        const params = new URLSearchParams();
        if (page > 1) params.set("page", String(page));
        if (perKey !== "5") params.set("per", perKey);
        const query = params.toString();
        const next = query ? `${window.location.pathname}?${query}` : window.location.pathname;
        window.history.replaceState({}, "", next);
    }

    function render() {
        const state = readState();
        const totalPages = Math.max(1, Math.ceil(cards.length / state.perPage));
        const page = Math.min(state.page, totalPages);
        const start = (page - 1) * state.perPage;
        const end = Math.min(start + state.perPage, cards.length);

        cards.forEach((card, index) => {
            card.classList.toggle("is-page-visible", index >= start && index < end);
        });

        perButtons.forEach((button) => {
            const active = button.getAttribute("data-per-page") === state.perKey;
            button.classList.toggle("is-active", active);
            button.setAttribute("aria-pressed", active ? "true" : "false");
        });

        if (status) {
            status.textContent = `Показаны ${start + 1}–${end} из ${cards.length}`;
        }

        if (pagination) {
            pagination.innerHTML = "";
            if (totalPages > 1) {
                pagination.appendChild(makePageButton("Назад", page - 1, page === 1, state.perKey));
                pageWindow(page, totalPages).forEach((item) => {
                    if (item === "…") {
                        const gap = document.createElement("span");
                        gap.className = "blog-page-gap";
                        gap.textContent = "…";
                        gap.setAttribute("aria-hidden", "true");
                        pagination.appendChild(gap);
                        return;
                    }
                    const button = makePageButton(String(item), item, false, state.perKey);
                    if (item === page) {
                        button.classList.add("is-active");
                        button.setAttribute("aria-current", "page");
                    }
                    pagination.appendChild(button);
                });
                pagination.appendChild(makePageButton("Вперёд", page + 1, page === totalPages, state.perKey));
            }
        }

        writeState(page, state.perKey);
        if (toolbar) toolbar.hidden = false;
        if (pagination) pagination.hidden = totalPages <= 1;
    }

    function pageWindow(page, totalPages) {
        if (totalPages <= 7) {
            return Array.from({ length: totalPages }, (_, index) => index + 1);
        }
        const items = [1];
        const start = Math.max(2, page - 1);
        const end = Math.min(totalPages - 1, page + 1);
        if (start > 2) items.push("…");
        for (let i = start; i <= end; i += 1) items.push(i);
        if (end < totalPages - 1) items.push("…");
        items.push(totalPages);
        return items;
    }

    function makePageButton(label, page, disabled, perKey) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "blog-page-btn";
        button.textContent = label;
        button.disabled = disabled;
        button.addEventListener("click", () => {
            const params = new URLSearchParams(window.location.search);
            params.set("page", String(page));
            if (perKey === "5") params.delete("per");
            else params.set("per", perKey);
            const query = params.toString();
            window.history.pushState({}, "", query ? `${window.location.pathname}?${query}` : window.location.pathname);
            render();
            list.scrollIntoView({ behavior: "smooth", block: "start" });
        });
        return button;
    }

    perButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const perKey = button.getAttribute("data-per-page") || "5";
            const params = new URLSearchParams();
            if (perKey !== "5") params.set("per", perKey);
            const query = params.toString();
            window.history.pushState({}, "", query ? `${window.location.pathname}?${query}` : window.location.pathname);
            render();
        });
    });

    window.addEventListener("popstate", render);
    document.documentElement.classList.add("blog-js");
    render();
})();
