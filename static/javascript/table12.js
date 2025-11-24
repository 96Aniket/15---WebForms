// ---------------- Always Editable ----------------
$(document).ready(function () {
    makeTableAlwaysEditable();
    $("th.action-column, td.action-cell").hide(); // Hide delete column initially
});

// Make all table cells editable (no UI change)
function makeTableAlwaysEditable() {
    $("#editable-table tbody tr").each(function () {
        $(this).find("td").each(function (index) {
            // Skip Sr No (index 0) and action column
            if (index === 0 || $(this).hasClass("action-cell")) return;

            // Make the cell directly editable without input box
            $(this).attr("contenteditable", "true");
        });
    });
}

// ---------------- Modify button toggles delete column ----------------
let showDelete = false;
function modifyRow() {
    showDelete = !showDelete;

    if (showDelete) {
        $("th.action-column, td.action-cell").show();

        // Add delete button if not present
        $("#editable-table tbody tr").each(function () {
            if ($(this).find(".delete-row").length === 0) {
                $(this).append(`
                    <td class="action-cell">
                        <button class="btn btn-danger btn-sm delete-row">
                            <i class="fas fa-trash-alt"></i>
                        </button>
                    </td>
                `);
            }
        });
    } else {
        $("th.action-column, td.action-cell").hide();
    }
}

// ---------------- Add Row ----------------
$("#addRowButton").click(function () {
    const rowCount = $("#editable-table tbody tr").length;
    const newSrNo = rowCount + 1;
    const months = ["Apr", "May", "Jun", "Jul", "Aug", "Sept", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"];
    const monthCells = months.map(() => `<td contenteditable="true"></td>`).join("");

    const newRow = `
        <tr>
            <td>${newSrNo}</td>
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            ${monthCells}
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            <td class="action-cell" style="display: ${showDelete ? 'table-cell' : 'none'};">
                <button class="btn btn-danger btn-sm delete-row">
                    <i class="fas fa-trash-alt"></i>
                </button>
            </td>
        </tr>
    `;

    $("#editable-table tbody").append(newRow);
    updateSerialNumbers(); // ✅ Recalculate Sr.No
});

// ---------------- Delete Row ----------------
$(document).on("click", ".delete-row", function () {
    $(this).closest("tr").remove();
    updateSerialNumbers(); // ✅ Recalculate Sr.No after delete
});

// ---------------- ✅ Auto Update Sr.No ----------------
function updateSerialNumbers() {
    $("#editable-table tbody tr").each(function (index) {
        // Update first column (Sr.No)
        $(this).find("td:first").text(index + 1);
    });
}

// ---------------- Helper Function: Convert File to Base64 ----------------
function readFileAsBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(",")[1]); // get base64 only
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// ---------------- Save Draft ----------------
$("#btnDraft").click(async function () {
    const confirmSave = confirm("Do you want to save your data as draft?");
    if (!confirmSave) return;

    let rowsData = [];

    // Loop through table rows
    $("#editable-table tbody tr").each(function () {
        const cells = $(this).find("td");

        const rowData = {
            s_rowno: $(cells[0]).text().trim(),
            s_objective: $(cells[1]).text().trim(),
            s_parameter: $(cells[2]).text().trim(),
            s_targets: $(cells[3]).text().trim(),
            s_apr: $(cells[4]).text().trim(),
            s_may: $(cells[5]).text().trim(),
            s_jun: $(cells[6]).text().trim(),
            s_jul: $(cells[7]).text().trim(),
            s_aug: $(cells[8]).text().trim(),
            s_sept: $(cells[9]).text().trim(),
            s_oct: $(cells[10]).text().trim(),
            s_nov: $(cells[11]).text().trim(),
            s_dec: $(cells[12]).text().trim(),
            s_jan: $(cells[13]).text().trim(),
            s_feb: $(cells[14]).text().trim(),
            s_mar: $(cells[15]).text().trim(),
            s_cumulative: $(cells[16]).text().trim(),
            s_frequency: $(cells[17]).text().trim()
        };

        rowsData.push(rowData);
    });

    // --- Handle any Base64 file inputs if present ---
    const fileInputs = document.querySelectorAll('input[type="file"]');
    for (let input of fileInputs) {
        if (input.files.length > 0) {
            const base64String = await readFileAsBase64(input.files[0]);
            rowsData.push({ file_data: base64String });
        }
    }

    // --- Send AJAX Request ---
    $.ajax({
        url: "/submit_table12",
        method: "POST",
        contentType: "application/json",
        data: JSON.stringify(rowsData),
        success: function (response) {
            alert("Draft saved successfully!");

            const btn = $("#btnDraft");
            btn.text("Saved");
            btn.removeClass("btn-primary").addClass("btn-secondary");
            btn.prop("disabled", true);
        },
        error: function (xhr) {
            alert("❌ Failed to save data.");
            console.log(xhr.responseText);
        }
    });
});

// ---------------- Navigation ----------------
$("#btnBack").click(() => window.location.href = "/table11");
$("#btnNext").click(() => window.location.href = "/table13");
