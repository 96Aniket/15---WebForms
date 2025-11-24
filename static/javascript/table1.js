$(document).ready(function () {
  const $table = $("#editable-table");
  const $tableHead = $table.find("thead tr:last"); // last header row
  const $tableBody = $table.find("tbody");
  const $modifyBtn = $(".modify-btn");
  const $addRowBtn = $("#addRowButton");
  const $btnSaveNext = $("#btnSaveNext");
  let deleteVisible = false;

  // --- 1️⃣ Ensure all cells except Sr No are editable ---
  $tableBody.find("tr").each(function () {
    $(this)
      .find("td")
      .each(function (i) {
        if (i === 0) $(this).attr("contenteditable", "false"); // Sr No
        else $(this).attr("contenteditable", "true"); // Others
      });
  });

  // --- 2️⃣ Add hidden Action header column if missing rowspan="2" ---
  if ($tableHead.find("th.action-col").length === 0) {
    $tableHead.append(
      
    );
  }

  // --- 3️⃣ Edit (pencil) button toggles delete buttons ---
  $modifyBtn.click(function () {
    deleteVisible = !deleteVisible;

    // Toggle Action header visibility
    $table.find("th.action-col").toggle(deleteVisible);

    $tableBody.find("tr").each(function () {
      const $lastCell = $(this).find("td:last-child");
      const hasDelete = $lastCell.find(".delete-btn").length > 0;

      if (deleteVisible) {
        if (!hasDelete) {
          $(this).append(`
            <td class="action-cell" style="text-align:center;">
              <button class="btn btn-danger btn-sm delete-btn" title="Delete Row">
                <i class="fas fa-trash"></i>
              </button>
            </td>
          `);
        } else {
          $lastCell.show();
        }
      } else {
        if (hasDelete) $lastCell.hide();
      }
    });
  });

  // --- 4️⃣ Add row button: adds a new editable row ---
  $addRowBtn.click(function () {
    const newSr = $tableBody.find("tr").length + 1;
    const newRow = $(`
      <tr class="user-added">
        <td contenteditable="false">${newSr}</td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
      </tr>
    `);

    if (deleteVisible) {
      newRow.append(`
        <td class="action-cell" style="text-align:center;">
          <button class="btn btn-danger btn-sm delete-btn" title="Delete Row">
            <i class="fas fa-trash"></i>
          </button>
        </td>
      `);
    }

    $tableBody.append(newRow);
    updateSrNo();
  });

  // --- 5️⃣ Delete row when delete button clicked ---
  $table.on("click", ".delete-btn", function () {
    $(this).closest("tr").remove();
    updateSrNo();
  });

  // --- 6️⃣ Helper: update serial numbers ---
  function updateSrNo() {
    $tableBody.find("tr").each(function (index) {
      $(this).find("td:first").text(index + 1);
    });
  }

  // --- 7️⃣ Save to Draft (POST to /save_bulk) ---

$btnSaveNext.click(function () {

  // 🟢 Step 1: Ask for confirmation first
  const confirmSave = confirm("Do you want to save your data as a draft?");
  if (!confirmSave) return; // User cancelled, stop here

  const rowsData = [];
  const preparedBy = $("#preparedBy").val();
  const issuedBy = $("#issuedBy").val();
  const asondate = $("#date").val();
  const issuedate = $("#issueDate").val();

  $tableBody.find("tr").each(function () {
    const $cells = $(this).find("td");
    const rowData = {
      sr_no: $cells.eq(0).text().trim(),
      index: $cells.eq(1).text().trim(),
      sheet_no: $cells.eq(2).text().trim(),
      name: $cells.eq(3).text().trim(),
      location: $cells.eq(4).text().trim(),
      copy: $cells.eq(5).text().trim(),
      preparedBy,
      issuedBy,
      asondate,
      issuedate
    };

    if (rowData.index || rowData.sheet_no || rowData.name || rowData.location || rowData.copy) {
      rowsData.push(rowData);
    }
  });

  if (rowsData.length === 0) {
    alert("⚠️ No data to save.");
    return;
  }

  // 🟡 Step 2: Proceed with AJAX save if confirmed
  fetch("/save_bulk", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(rowsData)
  })
    .then(res => res.json())
    .then(response => {
      if (response.status === "success") {

        // 🟢 Step 3: Show success popup
        alert(" Draft saved successfully!");

        // 🔒 Disable Save button
        $btnSaveNext.prop("disabled", true).text("Saved");

        // 🧹 Remove only user-added rows
        $tableBody.find("tr.user-added").remove();

        // 🔄 Update Sr No after removing rows
        updateSrNo();

      } else {
        alert("❌ Failed to save: " + response.message);
      }
    })
    .catch(err => alert("❌ Error: " + err));
});


  // --- 8️⃣ Next button navigation ---
  $("#btnNext").on("click", function () {
    window.location.href = "/table2";
  });
});
