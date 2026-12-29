// Small client-side helpers

// Ask before destructive actions: <form data-confirm="Are you sure?">
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!window.confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });
});

// Hide flash messages after a few seconds
setTimeout(function () {
  document.querySelectorAll(".flash-success").forEach(function (el) {
    el.style.transition = "opacity .5s";
    el.style.opacity = "0";
    setTimeout(function () { el.remove(); }, 500);
  });
}, 4000);

// Booking page: changing the date reloads the page with that date's free slots
var dateInput = document.querySelector("#booking-date");
if (dateInput) {
  dateInput.addEventListener("change", function () {
    window.location.search = "?date=" + dateInput.value;
  });
}
