// data-* used as plain text or a flag only: must NOT be listed under C16
document.querySelectorAll(".bad-fixture-tab").forEach(e=>{const id=e.dataset.tab;e.textContent=id;if("1"===e.dataset.open)e.classList.add("open")});
