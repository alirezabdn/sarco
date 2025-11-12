document.addEventListener("click", function (event) {
  var dropdown = document.getElementById("toggleDropdown");
  var dropdownContent = document.querySelector(".dropdown-content");
  var isClickInside =
    dropdownContent.contains(event.target) || dropdown.contains(event.target);

  if (!isClickInside) {
    dropdown.checked = false;
  }
});
