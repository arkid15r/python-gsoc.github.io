// Shows the sub-orgs on the Project Ideas page in a random order on every visit,
// so that no sub-org is always listed first.
(function () {
  "use strict";

  const container = document.getElementById("container");
  if (!container) {
    return;
  }

  const cards = Array.from(container.getElementsByClassName("shuffleMe"));
  for (let i = cards.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [cards[i], cards[j]] = [cards[j], cards[i]];
  }
  for (const card of cards) {
    container.appendChild(card);
  }
})();
