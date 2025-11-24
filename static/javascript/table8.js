$(document).ready(function () {
// ===============================
// SAVE DATA (only 2 popups)
// ===============================
$("#btnDraft").on("click", function () {
  // 1️⃣ Ask confirmation before saving
  if (!confirm(" Do you want to save your data as a draft?")) {
    return; // Cancel → do nothing
  }

  const headingText = $("#editable-header").text().trim();
  const rows = [];

  $("table tbody tr").each(function () {
    const rowData = {
      s_rowno: $(this).find("td:eq(0)").text().trim(),
      s_area: $(this).find("td:eq(1)").text().trim(),
      s_fromchainage: $(this).find("td:eq(2)").text().trim(),
      s_tochainage: $(this).find("td:eq(3)").text().trim(),
      s_mainlinekm: $(this).find("td:eq(4)").text().trim(),
      s_spurlinekm: $(this).find("td:eq(5)").text().trim(),
      s_totalkm: $(this).find("td:eq(6)").text().trim(),
      s_completed: $(this).find("td:eq(7)").text().trim(),
      s_linewalkcompleted: $(this).find("td:eq(8)").text().trim(),
      s_remark: $(this).find("td:eq(9)").text().trim(),
    };
    rows.push(rowData);
  });

  if (rows.length === 0) return; // no popup, just exit silently

  const totalRow = $("table tfoot tr");
  const s_total = totalRow.find("td:eq(1)").text().trim();
  const s_completedkmtotal = totalRow.find("td:eq(2)").text().trim();
  const s_linewalktotal = totalRow.find("td:eq(3)").text().trim();

  rows.forEach((row) => {
    row.s_total = s_total;
    row.s_completedkmtotal = s_completedkmtotal;
    row.s_linewalktotal = s_linewalktotal;
    row.s_heading = headingText;
  });

  // 2️⃣ Save data to backend
  $.ajax({
    url: "/save_table8",
    type: "POST",
    contentType: "application/json; charset=utf-8",
    data: JSON.stringify(rows),
    success: function () {
      alert(" Draft saved successfully!");
      $("#btnDraft")
        .prop("disabled", true)
        .text("Saved")
        .removeClass("btn-primary")
        .addClass("btn-secondary");
    },
    error: function () {
      alert(" Failed to save draft!");
    },
  });
});



  // ===============================
  // NAVIGATION
  // ===============================
  $("#btnBack").click(() => (window.location.href = "/table7"));
  $("#btnNext").click(() => (window.location.href = "/table9"));

  // ===============================
  // ADD ROW
  // ===============================
  const addRowButton = document.getElementById("addRowButton");
  const tableBody = document.querySelector("table tbody");

  addRowButton.addEventListener("click", function () {
    const totalRow = tableBody.querySelector("tr.total-row");
    const rowCount = tableBody.querySelectorAll("tr:not(.total-row)").length;

    const newRow = document.createElement("tr");
    newRow.classList.add("editable-row");

    for (let i = 0; i < 10; i++) {
      const cell = document.createElement("td");
      cell.contentEditable = i === 0 ? "false" : "true";
      if (i === 0) cell.textContent = rowCount + 1;
      newRow.appendChild(cell);
    }

    const theadRow = document.querySelector("table thead tr");
    const actionExists = [...theadRow.cells].some(
      (cell) => cell.textContent === "Action"
    );

    if (actionExists) {
      const actionCell = document.createElement("td");
      const deleteBtn = document.createElement("button");
      deleteBtn.innerHTML = `<i class="fas fa-trash-alt"></i>`;
      deleteBtn.title = "Delete";
      Object.assign(deleteBtn.style, {
        backgroundColor: "#e74c3c",
        color: "white",
        border: "none",
        padding: "5px 10px",
        cursor: "pointer",
        fontSize: "14px",
      });

      deleteBtn.onclick = () => {
        newRow.remove();
        updateSrNumbers();
      };

      actionCell.appendChild(deleteBtn);
      newRow.appendChild(actionCell);
    }

    tableBody.insertBefore(newRow, totalRow);
    updateSrNumbers();
  });

  // ===============================
  // MODIFY (ADD ACTION COLUMN)
  // ===============================
  modifyRow = () => {
    const table = document.querySelector("table");
    const theadRow = table.querySelector("thead tr");
    const tbodyRows = table.querySelectorAll("tbody tr");
    const header = document.getElementById("editable-header");

    header.contentEditable = true;
    header.style.outline = "none";

    const actionExists = [...theadRow.cells].some(
      (cell) => cell.textContent === "Action"
    );
    if (actionExists) return;

    const th = document.createElement("th");
    th.textContent = "Action";
    theadRow.appendChild(th);

    tbodyRows.forEach((row) => {
      const td = document.createElement("td");
      const deleteBtn = document.createElement("button");
      deleteBtn.innerHTML = `<i class="fas fa-trash-alt"></i>`;
      deleteBtn.title = "Delete";
      Object.assign(deleteBtn.style, {
        backgroundColor: "#e74c3c",
        color: "white",
        border: "none",
        padding: "5px 10px",
        cursor: "pointer",
        fontSize: "14px",
      });

      deleteBtn.onclick = () => {
        row.remove();
        updateSrNumbers();
      };

      td.appendChild(deleteBtn);
      row.appendChild(td);
    });
  };

  // ===============================
  // UPDATE SERIAL NUMBERS
  // ===============================
  function updateSrNumbers() {
    const rows = document.querySelectorAll("table tbody tr:not(.total-row)");
    rows.forEach((row, index) => {
      const srCell = row.querySelector("td");
      if (srCell) srCell.textContent = index + 1;
    });
  }
});

// ===============================
// NAVIGATION OUTSIDE READY
// ===============================
$("#btnBack").on("click", function () {
  window.location.href = "/table7";
});

$("#btnNext").on("click", function () {
  window.location.href = "/table9";
});


$(document).ready(function () {
  const $table = $("#myTable");
  const $tbody = $table.find("tbody");

  // Convert cell text to float safely
  function parseCellFloat($cell) {
    const val = parseFloat($cell.text().trim().replace(/,/g, ""));
    return isNaN(val) ? 0 : val;
  }

  function calculateTotals() {
    let totalKmSum = 0;
    let completedKmSum = 0;
    let percentSum = 0;
    let percentCount = 0;

    $tbody.find("tr").each(function () {
      const $cells = $(this).find("td");
      const totalKm = parseCellFloat($cells.eq(6));
      const completedKm = parseCellFloat($cells.eq(7));
      const percent = parseCellFloat($cells.eq(8));

      totalKmSum += totalKm;
      completedKmSum += completedKm;
      if (!isNaN(percent) && percent > 0) {
        percentSum += percent;
        percentCount++;
      }
    });

    const avgPercent = percentCount ? (percentSum / percentCount) : 0;

    // Update totals in tfoot
    $("#totalKm").text(totalKmSum.toFixed(2));
    $("#completedKm").text(completedKmSum.toFixed(2));
    $("#avgPercent").text(avgPercent.toFixed(2) + " %");
  }

  // Recalculate totals on edit
  $tbody.on("input", "td[contenteditable='true']", calculateTotals);

  // Initial calculation
  calculateTotals();

  // // Optional: Save Draft button logic
  // $("#btnDraft").click(function () {
  //   calculateTotals(); // ensure updated
  //   alert("Draft saved with totals updated.");
  // });
});
