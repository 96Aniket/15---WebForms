let isEditing = false;

// 🟢 Make all cells editable on page load
document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById('editable-table');
    const rows = table.querySelectorAll('tbody tr');

    rows.forEach((row) => {
        const cells = row.querySelectorAll('td');
        cells.forEach((cell) => {
            cell.setAttribute("contenteditable", "true"); // always editable
        });
    });
});

// ✏️ When you press Edit, only show the Action column
function modifyRow() {
    if (isEditing) return;
    isEditing = true;

    const table = document.getElementById('editable-table');
    const thead = table.querySelector('thead tr');
    const rows = table.querySelectorAll('tbody tr');

    // 👉 Add 'Action' header dynamically
    const actionHeader = document.createElement("th");
    actionHeader.textContent = "Action";
    thead.appendChild(actionHeader);

    // 👉 Add Delete buttons
    rows.forEach((row) => {
        const actionCell = row.insertCell(-1);
        actionCell.innerHTML = `
            <button class="btn btn-sm btn-danger delete-row">
                <i class="fas fa-trash-alt"></i>
            </button>`;
    });
}

// 🗑️ Delete row
$(document).on('click', '.delete-row', function () {
    $(this).closest('tr').remove();
});

// 💾 Save to Draft
$("#btnDraft").click(function () {
    const confirmSave = confirm("Do you want to save your data as draft?");
    if (!confirmSave) return;

    const table = document.getElementById("editable-table").getElementsByTagName('tbody')[0];
    const rows = table.rows;
    const data = [];

    for (let i = 0; i < rows.length; i++) {
        const cells = rows[i].cells;

        const getCellText = (cellIndex) => {
            return cells[cellIndex]?.innerText.trim();
        };

        data.push({
            s_rowno: i + 1,
            s_cs: getCellText(0),
            s_tlpcovered: getCellText(1),
            s_tlpnotcovered: getCellText(2),
            s_totaltlp: getCellText(3),
            s_covered: getCellText(4),
            s_notcovered: getCellText(5),
            s_remark: getCellText(6)
        });
    }

    $.ajax({
        url: '/submit_table13',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(data),
        success: function (response) {
            alert("Draft saved successfully!");
            const btn = $("#btnDraft");
            btn.text("Saved");
            btn.removeClass("btn-primary").addClass("btn-secondary");
            btn.prop("disabled", true);
        },
        error: function (xhr) {
            alert("❌ Error saving data.");
            console.error(xhr.responseText);
        }
    });
});

// 🔙 Navigation Buttons
$("#btnBack").on("click", function () {
    window.location.href = "/table12";
});

$("#btnNext").on("click", function () {
    window.location.href = "/table14";
});
