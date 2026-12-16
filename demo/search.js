"use strict";

const form = document.querySelector("#search");
const input = document.querySelector("#question");
const status = document.querySelector("#status");
const results = document.querySelector("#results");
const buttons = document.querySelectorAll("[data-example]");
const ignored = new Set("a an and are at be by can do does for from how i it me my of on or s should the to what when where which who will with you your".split(" "));
const attempts = [];
let policies;

function words(text) {
  return text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
}

function showPassage(passage, terms) {
  const card = document.createElement("article");
  const title = document.createElement("h2");
  title.textContent = passage.title;
  const excerpt = document.createElement("blockquote");
  for (const part of passage.text.split(/([\p{L}\p{N}]+)/gu)) {
    if (terms.has(part.toLowerCase())) {
      const mark = document.createElement("mark");
      mark.textContent = part;
      excerpt.append(mark);
    } else {
      excerpt.append(part);
    }
  }
  const source = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "Open exact source · " + passage.id;
  const revision = document.createElement("p");
  revision.textContent = "Source revision " + passage.source_revision;
  const original = document.createElement("p");
  original.textContent = passage.text;
  source.append(summary, revision, original);
  card.append(title, excerpt, source);
  results.append(card);
}

function search() {
  results.replaceChildren();
  const question = input.value.trim();
  if (!question || input.value.length > 240) {
    status.textContent = "Enter a question or keywords of up to 240 characters.";
    return;
  }
  const now = performance.now();
  while (attempts.length && now - attempts[0] >= 10000) attempts.shift();
  if (attempts.length >= 8) {
    status.textContent = "Too many searches. Wait a few seconds and try again.";
    return;
  }
  attempts.push(now);

  const terms = new Set(words(question).filter(word => !ignored.has(word)));
  const example = Object.values(policies.examples).find(item => item.question === question);
  if (example) {
    status.textContent = example.answer.citations.length
      ? "Precomputed Python example · supported by one excerpt"
      : "Precomputed Python example · insufficient evidence in the sample policies.";
    for (const citation of example.answer.citations) {
      showPassage({id: citation.passage_id, ...citation, text: citation.excerpt}, terms);
    }
    return;
  }

  const matches = terms.size ? policies.passages.filter(passage => {
    const sourceTerms = new Set(words(passage.title + " " + passage.text));
    return [...terms].every(term => sourceTerms.has(term));
  }) : [];
  status.textContent = matches.length
    ? "Local keyword matches · " + matches.length + (matches.length === 1 ? " excerpt" : " excerpts")
    : "No matching evidence in the sample policies. Try a shorter keyword search.";
  for (const passage of matches) showPassage(passage, terms);
}

function runSearch() {
  try {
    search();
  } catch {
    results.replaceChildren();
    status.textContent = "Search is unavailable. Try reloading the page.";
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  if (policies) runSearch();
});
form.addEventListener("reset", () => {
  results.replaceChildren();
  status.textContent = policies ? "" : status.textContent;
  input.focus();
});
for (const button of buttons) {
  button.addEventListener("click", () => {
    input.value = policies.examples[button.dataset.example].question;
    runSearch();
  });
}

fetch("policies.json")
  .then(response => {
    if (!response.ok) throw new Error();
    return response.json();
  })
  .then(data => {
    if (!Array.isArray(data.passages) || !data.examples) throw new Error();
    policies = data;
    form.querySelector("[type=submit]").disabled = false;
    for (const button of buttons) button.disabled = false;
    status.textContent = "";
  })
  .catch(() => {
    status.textContent = "Sample policies could not load. Try reloading the page.";
  });
