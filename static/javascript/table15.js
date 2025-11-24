$(document).ready(function () {
  const $table = $("table tbody");
  const $tfoot = $("table tfoot");
  const $modifyBtn = $(".modify-btn");
  const $addRowBtn = $("#addRowButton");
  const $btnDraft = $("#btnDraft");
  let isEditMode = false;

  // --- Add Action header if missing ---
  if ($("table thead tr th").last().text() !== "Action") {
    $("table thead tr").append("<th class='action-col' style='display:none;'>Action</th>");
  }

  // --- MODIFY BUTTON ---
  $modifyBtn.click(function () {
    isEditMode = !isEditMode;

    $("table tbody tr").each(function () {
      $(this).find("td").each(function (i) {
        if (i >= 1 && i <= 3) {
          $(this).attr("contenteditable", isEditMode ? "true" : "false");
          $(this).toggleClass("editable-cell", isEditMode);
        }
      });
    });

    // Toggle Action column visibility
    $(".action-col").toggle(isEditMode);

    if (isEditMode) {
      // Show delete buttons when edit mode is ON
      $("table tbody tr").each(function () {
        if ($(this).find(".delete-btn").length === 0) {
          $(this).append(`
            <td class="action-col">
              <button class="btn btn-sm btn-danger delete-btn" title="Delete Row">
                <i class="fas fa-trash"></i>
              </button>
            </td>
          `);
        } else {
          $(this).find(".action-col").show();
        }
      });
    } else {
      // Hide delete buttons when edit mode is OFF
      $("table tbody tr .delete-btn").closest("td").remove();
    }
  });

  // --- ADD ROW BUTTON ---
  $addRowBtn.click(function () {
    let lastSr = parseInt($("table tbody tr:last-child td:first-child").text()) || 0;
    let newSr = lastSr + 1;

    // ✅ New row editable, but delete button hidden initially
    let newRow = `
      <tr>
        <td contenteditable="false">${newSr}</td>
        <td contenteditable="true" class="editable-cell"></td>
        <td contenteditable="true" class="editable-cell"></td>
        <td contenteditable="true" class="editable-cell"></td>
      </tr>
    `;

    $("table tbody").append(newRow);

    // Make sure Action column exists (hidden for now)
    $(".action-col").hide();

    updateSrNo();
    calculateAverages();
  });

  // --- DELETE ROW ---
  $("table").on("click", ".delete-btn", function () {
    $(this).closest("tr").remove();
    updateSrNo();
    calculateAverages();
  });

  // --- UPDATE SERIAL NUMBERS ---
  function updateSrNo() {
    $("table tbody tr").each(function (index) {
      $(this).find("td:first-child").text(index + 1);
    });
  }

  // --- AVERAGE CALCULATION ---
  function calculateAverages() {
    let dewPoints = [];
    let co2Values = [];

    $("table tbody tr").each(function () {
      const dew = parseFloat($(this).find("td").eq(2).text());
      const co2 = parseFloat($(this).find("td").eq(3).text());

      if (!isNaN(dew)) dewPoints.push(dew);
      if (!isNaN(co2)) co2Values.push(co2);
    });

    const avgDew = dewPoints.length
      ? (dewPoints.reduce((a, b) => a + b, 0) / dewPoints.length).toFixed(3)
      : "—";
    const avgCo2 = co2Values.length
      ? (co2Values.reduce((a, b) => a + b, 0) / co2Values.length).toFixed(3)
      : "—";

    const $avgRow = $("table tfoot td");
    $avgRow.eq(2).text(avgDew);
    $avgRow.eq(3).text(avgCo2);
  }

  // --- LIVE UPDATE AVERAGES ---
  $(document).on("input", "table tbody td[contenteditable='true']", function () {
    calculateAverages();
  });

  // --- SAVE BUTTON ---
  $btnDraft.click(function () {
    const confirmSave = confirm("Do you want to save your data as draft?");
    if (!confirmSave) return;

    const rowsData = [];
    $("table tbody tr").each(function () {
      const $cells = $(this).find("td");
      const s_rowno = $cells.eq(0).text().trim();
      const s_gassource = $cells.eq(1).text().trim();
      const s_wdpdegreecelsius = $cells.eq(2).text().trim();
      const s_co2mol = $cells.eq(3).text().trim();

      rowsData.push({
        s_rowno,
        s_gassource,
        s_wdpdegreecelsius,
        s_co2mol
      });
    });

    $.ajax({
      url: "/submit_table15",
      method: "POST",
      contentType: "application/json",
      data: JSON.stringify(rowsData),
      success: function (response) {
        alert("Draft saved successfully!");
        $btnDraft.text("Saved");
        $btnDraft.removeClass("btn-primary").addClass("btn-secondary");
        $btnDraft.prop("disabled", true);
      },
      error: function (xhr) {
        let msg = "Unknown error during save.";
        if (xhr.responseJSON && xhr.responseJSON.message) {
          msg = xhr.responseJSON.message;
        }
        alert("❌ Error: " + msg);
      },
    });
  });

  // --- BACK / NEXT ---
  $("#btnBack").on("click", function () {
    window.location.href = "/table14";
  });

  $("#btnNext").on("click", function () {
    window.location.href = "/#";
  });
});
