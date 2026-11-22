(() => {
  const search = document.querySelector("#study-search");
  const results = document.querySelector("#search-results");
  if (!search || !results) return;

  let entries = [];
  let indexLoaded = false;
  fetch("/search-index.json")
    .then((response) => {
      if (!response.ok) throw new Error(`Search index request failed (${response.status})`);
      return response.json();
    })
    .then((data) => {
      entries = data;
      indexLoaded = true;
      renderResults();
    })
    .catch((error) => {
      console.error("Could not load the study search index.", error);
      results.innerHTML = '<p class="search-empty">Search is temporarily unavailable.</p>';
      results.classList.add("is-visible");
    });

  const renderResults = () => {
    const query = search.value.trim().toLowerCase();
    if (query.length < 2) {
      results.replaceChildren();
      results.classList.remove("is-visible");
      document.querySelector(".topic-grid")?.classList.remove("searching");
      return;
    }

    if (!indexLoaded) {
      results.replaceChildren();
      const loading = document.createElement("p");
      loading.className = "search-empty";
      loading.textContent = "Loading search…";
      results.append(loading);
      results.classList.add("is-visible");
      return;
    }

    const terms = query.split(/\s+/);
    const matches = entries
      .map((entry) => {
        const title = entry.title.toLowerCase();
        const topic = entry.topic.toLowerCase();
        const text = entry.text.toLowerCase();
        const searchable = `${title} ${topic} ${text}`;
        return {
          ...entry,
          score: terms.reduce(
            (score, term) =>
              score +
              (title.includes(term) ? 4 : 0) +
              (topic.includes(term) ? 2 : 0) +
              (text.includes(term) ? 1 : 0),
            0,
          ),
          matchedTerms: terms.filter((term) => searchable.includes(term)).length,
        };
      })
      .filter((entry) => entry.matchedTerms === terms.length)
      .sort((a, b) => b.score - a.score)
      .slice(0, 8);

    results.replaceChildren();
    results.classList.add("is-visible");
    document.querySelector(".topic-grid")?.classList.add("searching");
    if (!matches.length) {
      const empty = document.createElement("p");
      empty.className = "search-empty";
      empty.textContent = "No matching sections. Try another term.";
      results.append(empty);
      return;
    }

    matches.forEach((entry) => {
      const link = document.createElement("a");
      link.className = "search-result";
      link.href = entry.url;
      const title = document.createElement("strong");
      title.textContent = entry.title;
      const topic = document.createElement("span");
      topic.textContent = entry.topic;
      const snippet = document.createElement("p");
      snippet.textContent = entry.text.slice(0, 190);
      link.append(title, topic, snippet);
      results.append(link);
    });
  };

  search.addEventListener("input", renderResults);
  document.addEventListener("keydown", (event) => {
    if (
      event.key === "/" &&
      !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)
    ) {
      event.preventDefault();
      search.focus();
    }
    if (event.key === "Escape" && document.activeElement === search) {
      search.value = "";
      renderResults();
      search.blur();
    }
  });
})();
