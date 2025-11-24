$(document).ready(function () {
  let isEditing = false;

  // --- Edit mode ---
  $("#btnEdit").on("click", function () {
    if (isEditing) return;
    isEditing = true;

    // Clear previous action columns
    $("#editable-table tbody tr").find(".action-cell").remove();

    const groups = ["1", "2", "3", "4"];

    groups.forEach(group => {
      const groupRows = $(`#editable-table tbody tr`).filter(function () {
        return $(this).find("td:eq(0)").text().trim().startsWith(group + ".");
      });

      groupRows.each(function (index) {
        const descCell = $(this).find("td:eq(1)");
        descCell.attr("contenteditable", "true");
        $(this).addClass("editable-row");

        // Always add delete button
        let actionButtons = `
          <button class="btn btn-sm btn-danger btn-delete mr-1">
            <i class="fas fa-trash"></i>
          </button>
        `;

        // Only last child gets the add button
        if (index === groupRows.length - 1) {
          actionButtons += `
            <button class="btn btn-sm btn-success btn-add" data-group="${group}">
              <i class="fas fa-plus"></i>
            </button>
          `;
        }

        $(this).append(`<td class="action-cell" style="width: 90px;">${actionButtons}</td>`);
      });

      // Fill empty cell in parent row (like 1, 2, 3, 4)
      const parentRow = $(`#editable-table tbody tr`).filter(function () {
        return $(this).find("td:eq(0)").text().trim() === group;
      });
      if (parentRow.length && parentRow.children("td").length < 3) {
        parentRow.append(`<td style="width: 90px;"></td>`);
      }
    });
  });

  // --- Add new row ---
  $(document).on("click", ".btn-add", function () {
    const group = $(this).data("group");

    // Find current max number in this group
    const groupRows = $(`#editable-table tbody tr`).filter(function () {
      return $(this).find("td:eq(0)").text().trim().startsWith(group + ".");
    });

    let maxNum = 0;
    groupRows.each(function () {
      const sr = $(this).find("td:eq(0)").text().trim();
      const parts = sr.split(".");
      if (parts.length === 2) {
        const num = parseInt(parts[1]);
        if (!isNaN(num) && num > maxNum) maxNum = num;
      }
    });

    const newSr = `${group}.${maxNum + 1}`;
    const newRow = `
      <tr class="editable-row">
        <td>${newSr}</td>
        <td contenteditable="true"></td>
        <td class="action-cell" style="width: 90px;">
          <button class="btn btn-sm btn-danger btn-delete mr-1">
            <i class="fas fa-trash"></i>
          </button>
          <button class="btn btn-sm btn-success btn-add" data-group="${group}">
            <i class="fas fa-plus"></i>
          </button>
        </td>
      </tr>
    `;

    // Insert after current row
    const currentRow = $(this).closest("tr");
    currentRow.after(newRow);

    // Remove add button from previous last row
    $(this).remove();
  });

  // --- Delete row ---
  $(document).on("click", ".btn-delete", function () {
    const row = $(this).closest("tr");
    const srno = row.find("td:eq(0)").text().trim();
    const group = srno.split(".")[0];

    // If current row has add button, move it up to new last row
    const hasAdd = row.find(".btn-add").length > 0;

    row.remove();

    if (hasAdd) {
      const groupRows = $(`#editable-table tbody tr`).filter(function () {
        return $(this).find("td:eq(0)").text().trim().startsWith(group + ".");
      });

      if (groupRows.length) {
        const lastRow = groupRows.last();
        const actionCell = lastRow.find(".action-cell");

        // Avoid adding duplicate add button
        if (actionCell.find(".btn-add").length === 0) {
          actionCell.append(`
            <button class="btn btn-sm btn-success btn-add" data-group="${group}">
              <i class="fas fa-plus"></i>
            </button>
          `);
        }
      }
    }
  });

  // --- Save data ---
// $("#btnDraft").on("click", function () {
//   const rows = [];

//   $("#editable-table tbody tr.editable-row").each(function () {
//     const srno = $(this).find("td:eq(0)").text().trim();
//     const desc = $(this).find("td:eq(1)").text().trim();

//     if (srno && desc) {
//       rows.push({
//         s_rowno: srno,
//         s_description: desc
//       });
//     }
//   });

//   console.log(rows)

//   if (rows.length === 0) {
//     alert("Please fill at least one editable row.");
//     return;
//   }

//   // 🟢 Confirmation popup before saving
//   const confirmSave = confirm("Do you want to save your data as a draft?");
//   if (!confirmSave) return; // ❌ Cancel pressed → do nothing

//   $.ajax({
//     url: "/save_summary",
//     type: "POST",
//     contentType: "application/json; charset=utf-8",
//     data: JSON.stringify(rows),
//     success: function () {
//       alert(" Draft saved successfully!");

//       // ✅ Disable save button after success
//       $("#btnDraft")
//         .prop("disabled", true)
//         .text("Saved")
//         .removeClass("btn-primary")
//         .addClass("btn-secondary");
//     },
//     error: function () {
//       alert("Error saving.");
//     }
//   });
// });

$("#btnDraft").on("click", function () {
  const rows = [];

  $("#editable-table tbody tr").each(function () {
    const srno = $(this).find("td:eq(0)").text().trim();
    const desc = $(this).find("td:eq(1)").text().trim();

    // Skip completely empty rows
    if (srno || desc) {
      rows.push({
        s_rowno: srno,
        s_description: desc
      });
    }
  });

  console.log(rows);

  if (rows.length === 0) {
    alert("Please fill at least one row.");
    return;
  }

  const confirmSave = confirm("Do you want to save your data as a draft?");
  if (!confirmSave) return;

  $.ajax({
    url: "/save_summary",
    type: "POST",
    contentType: "application/json; charset=utf-8",
    data: JSON.stringify(rows),
    success: function () {
      alert("Draft saved successfully!");
      $("#btnDraft")
        .prop("disabled", true)
        .text("Saved")
        .removeClass("btn-primary")
        .addClass("btn-secondary");
    },
    error: function () {
      alert("Error saving.");
    }
  });
});



  // --- Navigation buttons ---
  $("#btnBack").click(function () {
    window.location.href = "/table1";
  });

  $("#btnNext").click(function () {
    window.location.href = "/table3";
  });
});
