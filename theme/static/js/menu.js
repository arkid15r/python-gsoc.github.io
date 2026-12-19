// Opens and closes the side menu on small screens.
(function () {
  "use strict";

  const layout = document.getElementById("layout");
  const menu = document.getElementById("menu");
  const menuLink = document.getElementById("menuLink");
  const main = document.getElementById("main");

  function toggleMenu(event) {
    event.preventDefault();
    for (const element of [layout, menu, menuLink]) {
      element.classList.toggle("active");
    }
  }

  menuLink.addEventListener("click", toggleMenu);

  // Tapping the page while the menu is open closes it. The tap still works as
  // usual, so a link that was tapped is followed.
  main.addEventListener("click", function () {
    if (menu.classList.contains("active")) {
      for (const element of [layout, menu, menuLink]) {
        element.classList.remove("active");
      }
    }
  });
})();
