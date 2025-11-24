let editMode = false;

// 🟢 Make all cells editable on page load
document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById("editable-table");
    const bodyRows = table.querySelectorAll("tbody tr");

    // Make every cell editable except "Avg" row
    bodyRows.forEach((row) => {
        const firstCellText = row.querySelector("td")?.innerText.trim();

        // ❌ Skip only Avg row (Deg C is editable ✅)
        if (firstCellText === "Avg") return;

        const cells = row.querySelectorAll("td");
        for (let i = 0; i < cells.length; i++) {
            cells[i].setAttribute("contenteditable", "true");
        }
    });

    // Initial average calculation
    calculateColumnAverages();
});

// ✏️ Enable edit mode
function modifyRow() {
    if (editMode) return;
    editMode = true;

    const table = document.getElementById("editable-table");
    const bodyRows = table.querySelectorAll("tbody tr");

    // 👉 Show Action column
    const actionCols = table.querySelectorAll(".action-col");
    actionCols.forEach(col => col.style.display = "");

    // 👉 Add delete buttons to editable rows
    bodyRows.forEach((row) => {
        const firstCell = row.querySelector("td");
        if (!firstCell) return;
        const label = firstCell.innerText.trim();

        // Skip Avg row only
        if (label === "Avg") return;

        const actionCell = row.querySelector(".action-col");
        if (actionCell) {
            actionCell.innerHTML = `
                <button class="btn btn-danger btn-sm" onclick="deleteRow(this)">
                    <i class="fas fa-trash"></i>
                </button>`;
        }
    });
}

// 🗑️ Delete row
function deleteRow(btn) {
    btn.closest("tr").remove();
    calculateColumnAverages();
}

// 📊 Calculate column averages (excluding Avg & Deg C rows ❌)
function calculateColumnAverages() {
    const table = document.getElementById("editable-table");
    const rows = table.querySelectorAll("tbody tr");
    const avgRow = Array.from(rows).find(row => row.cells[0].innerText.trim() === "Avg");

    if (!avgRow) return;

    // Include all except Avg & Deg C rows
    const dataRows = Array.from(rows).filter(row => {
        const label = row.cells[0].innerText.trim();
        return label !== "Avg" && label !== "Deg C";
    });

    const columnCount = avgRow.cells.length;
    const totals = new Array(columnCount).fill(0);
    const counts = new Array(columnCount).fill(0);

    // 🔢 Calculate totals
    dataRows.forEach(row => {
        for (let i = 1; i < columnCount; i++) {
            const val = parseFloat(row.cells[i]?.innerText.trim());
            if (!isNaN(val)) {
                totals[i] += val;
                counts[i]++;
            }
        }
    });

    // 🧮 Fill averages in Avg row
    for (let i = 1; i < columnCount; i++) {
        if (counts[i] > 0) {
            avgRow.cells[i].innerText = (totals[i] / counts[i]).toFixed(2);
        } else {
            avgRow.cells[i].innerText = "";
        }
    }
}

// 🔁 Recalculate when any cell changes
$(document).on("input", "#editable-table td[contenteditable='true']", function () {
    calculateColumnAverages();
});

// 💾 Save Draft Button Logic
$("#btnDraft").click(function () {
    const confirmSave = confirm("Do you want to save your data as draft?");
    if (!confirmSave) return;

    calculateColumnAverages(); // update before save

    const tableData = [];
    let rowIndex = 1;

    $("#editable-table tbody tr").each(function () {
        const firstCell = $(this).find("td:first").text().trim();

        // Skip Avg row only (include Deg C ✅)
        if (firstCell === "Avg") return;

        const cells = $(this).find("td");
        if (cells.length < 15) return;

        const rowData = {
            s_rowno: rowIndex++,
            s_date: $(cells[0]).text().trim(),
            s_ctm1moisture: $(cells[1]).text().trim(),
            s_ctm1co2: $(cells[2]).text().trim(),
            s_ctm3moisture: $(cells[3]).text().trim(),
            s_ctm3co2: $(cells[4]).text().trim(),
            s_shellmorawater_dp: $(cells[5]).text().trim(),
            s_shellmoraco2: $(cells[6]).text().trim(),
            s_gailoduruwater_dp: $(cells[7]).text().trim(),
            s_gailoduruco2: $(cells[8]).text().trim(),
            s_ongc1water_dp: $(cells[9]).text().trim(),
            s_ongc1co2: $(cells[10]).text().trim(),
            s_ongc2water_dp: $(cells[11]).text().trim(),
            s_ongc2co2: $(cells[12]).text().trim(),
            s_ongc3water_dp: $(cells[13]).text().trim(),
            s_ongc3co2: $(cells[14]).text().trim(),
            s_cs: ""
        };
        tableData.push(rowData);
    });

    $.ajax({
        url: "/submit_table14",
        type: "POST",
        contentType: "application/json",
        data: JSON.stringify(tableData),
        success: function () {
            alert("Draft saved successfully!");
            const btn = $("#btnDraft");
            btn.text("Saved");
            btn.removeClass("btn-primary").addClass("btn-secondary");
            btn.prop("disabled", true);
        },
        error: function () {
            alert("❌ Error saving data!");
        }
    });
});

// 🔙 Navigation Buttons
$("#btnBack").on("click", function () {
    window.location.href = "/table13";
});
$("#btnNext").on("click", function () {
    window.location.href = "/table15";
});
