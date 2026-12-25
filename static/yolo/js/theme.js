(() => {
  const choice = localStorage.getItem("theme");

  if (choice === "light" || choice === "dark") {
    document.documentElement.dataset.theme = choice;
  }
})();
