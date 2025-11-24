// --- READ FILE AS BASE64 ---
function readFileAsBase64(file) {
    return new Promise((resolve, reject) => {
        if (!file) {
            resolve(null);
            return;
        }
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = error => reject(error);
        reader.readAsDataURL(file);
    });
}

// --- SETUP IMAGE UPLOAD BOX ---
function setupUploadBox(boxId) {
    const uploadBox = $(`#${boxId}`);
    if (uploadBox.length === 0) return;
    const uploadArea = uploadBox.find('.upload-area');
    const fileInput = uploadBox.find('input[type="file"]');

    uploadBox.find('button.upload-btn').on('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });

    fileInput.on('change', function () {
        if (this.files && this.files.length > 0) handleFile(this.files[0]);
    });

    uploadArea.on('dragover dragenter', (e) => {
        e.preventDefault(); e.stopPropagation(); uploadBox.addClass('drag-over');
    });

    uploadArea.on('dragleave drop', (e) => {
        e.preventDefault(); e.stopPropagation(); uploadBox.removeClass('drag-over');
    });

    uploadArea.on('drop', (e) => {
        const files = e.originalEvent.dataTransfer.files;
        if (files.length > 0) handleFile(files[0]);
    });

    function handleFile(file) {
        uploadBox.data('file', file);
        const reader = new FileReader();
        reader.onload = (e) => {
            const imgPreview = $('<img>').attr('src', e.target.result).css({
                'max-width': '100%',
                'max-height': '120px',
                'object-fit': 'contain',
                'margin-top': '10px'
            });
            uploadArea.empty().append(imgPreview);
        };
        reader.readAsDataURL(file);
    }
}

// --- HELPER FUNCTION TO GET VALUE FROM INPUT ---
const getCellValue = (cell) => {
    if (!cell) return "";
    const input = cell.querySelector("input");
    return input ? input.value.trim() : "";
};

// --- ADD ROW FUNCTION (insert before total row) ---
document.getElementById("addRowButton").addEventListener("click", () => {
    const tbody = document.querySelector("#editable-table tbody");
    const totalRow = document.getElementById("total-row");

    const newRow = document.createElement("tr");
    let rowHTML = `<td><input type="text" class="form-control form-control-sm"/></td>`;
    for (let i = 0; i < 20; i++) {
        rowHTML += `<td><input type="text" class="form-control form-control-sm"/></td>`;
    }

    // add action cell (hidden by default)
    rowHTML += `
        <td class="action-cell" style="display: none;">
            <button class="btn btn-danger btn-sm delete-row" title="Delete row">
                <i class="fas fa-trash-alt"></i>
            </button>
        </td>`;

    newRow.innerHTML = rowHTML;

    // ✅ insert before total row instead of after it
    if (totalRow) {
        tbody.insertBefore(newRow, totalRow);
    } else {
        tbody.appendChild(newRow);
    }

    calculateAndUpdateTotals();
});

// --- DELEGATED DELETE HANDLER ---
$(document).on("click", ".delete-row", function (e) {
    e.preventDefault();
    $(this).closest("tr").remove();
    calculateAndUpdateTotals();
});

// --- SAVE BUTTON HANDLER ---
document.getElementById("btnDraft").addEventListener("click", async function () {
    this.disabled = true;
    this.innerHTML = "Saving...";

    try {
        await saveTable11_Async();
    } catch (error) {
        console.error("Save failed:", error);
        alert("❌ Save failed. Check console.");
    } finally {
        this.disabled = false;
        this.innerHTML = "Save to Draft";
    }
});

// --- SAVE FUNCTION ---
async function saveTable11_Async() {

    // 🟢 Step 1: Ask for confirmation before saving
    const confirmSave = confirm("Do you want to save your data as a draft?");
    if (!confirmSave) return; // user canceled

    const file1 = $('#uploadBox3').data('file');
    const file2 = $('#uploadBox4').data('file');

    let s_img1_base64, s_img2_base64;
    try {
        [s_img1_base64, s_img2_base64] = await Promise.all([
            readFileAsBase64(file1),
            readFileAsBase64(file2)
        ]);
    } catch (error) {
        console.error("Error converting images to Base64:", error);
        alert("⚠️ Error processing images. Please try re-uploading them.");
        return;
    }

    calculateAndUpdateTotals();

    let s_total1_val = null;
    let s_csalltotal_val = null;

    const rows = [];
    const tbodyRows = document.querySelectorAll("#editable-table tbody tr:not(#total-row)");

    tbodyRows.forEach((row, index) => {
        const values = [];
        const cells = row.querySelectorAll("td");

        for (let i = 0; i < cells.length - 1; i++) {
            if (i >= 21) break;
            values.push(getCellValue(cells[i]));
        }

        if (values.length >= 21) {
            rows.push({
                s_rowno: (index + 1).toString(),
                s_category: values[0],
                s_cs01schedule: values[1],
                s_cs01status: values[2],
                s_cs02schedule: values[3],
                s_cs02status: values[4],
                s_cs03schedule: values[5],
                s_cs03status: values[6],
                s_cs04schedule: values[7],
                s_cs04status: values[8],
                s_cs05schedule: values[9],
                s_cs05status: values[10],
                s_cs06schedule: values[11],
                s_cs06status: values[12],
                s_cs07schedule: values[13],
                s_cs07status: values[14],
                s_cs08schedule: values[15],
                s_cs08status: values[16],
                s_cs09schedule: values[17],
                s_cs09status: values[18],
                s_cs10schedule: values[19],
                s_cs10status: values[20],
                s_csalltotal: s_csalltotal_val,
                s_total1: s_total1_val,
                s_img1: s_img1_base64,
                s_img2: s_img2_base64
            });
        }
    });

    if (rows.length === 0) {
        alert("⚠️ No data to save.");
        return;
    }

    // 🟡 Step 2: Proceed with AJAX save
    fetch("/submit_table11", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(rows)
    })
        .then(res => res.json())
        .then(response => {
            if (response.status === "success") {
                // 🟢 Step 3: Show success alert
                alert("✅ Draft saved successfully!");

                // 🔒 Disable Save button
                document.getElementById("btnDraft").disabled = true;
                document.getElementById("btnDraft").innerHTML = "Saved";

            } else {
                alert("❌ Failed to save: " + response.message);
            }
        })
        .catch(err => {
            console.error("Save failed:", err);
            alert("❌ Error: " + err);
        });
}


// --- PAGE NAVIGATION BUTTONS ---
$("#btnBack").on("click", function () {
    window.location.href = "/table9";
});

$("#btnNext").on("click", function () {
    window.location.href = "/table12";
});

// --- PREDEFINED CATEGORY LIST ---
const papCategories = [
    "Cat-A: Landowners and Pipeline Mitra",
    "Cat-B: Places of congregation (close proximity pipeline)",
    "Cat-C: Emergency officer (District Revenue officers / District Collector, Local Police Authorities, Local fire services department)",
    "Cat-D: Public official (Panchayat / Municipal offices tehsil office)",
    "Cat-E: Excavator / Borewell agencies",
    "Cat-F: Development authorities (PWD / Railway / Irrigation / Town Planning department)",
    "Cat-G: Foreign pipeline crossing Authorities",
    "Cat-H: Local / State Electricity board authority / Forest officer",
    "Cat-I: Customers",
    "Cat-J: ARC contractor"
];

// --- POPULATE INITIAL TABLE ---
function loadPAPTable() {
    const tbody = document.getElementById("pap-table-body");
    tbody.innerHTML = "";

    papCategories.forEach((category) => {
        const row = document.createElement("tr");
        let rowHTML = `<td><input type="text" class="form-control form-control-sm" value="${category}"></td>`;
        for (let i = 0; i < 20; i++) {
            rowHTML += `<td><input type="text" class="form-control form-control-sm" /></td>`;
        }

        // add hidden action cell
        rowHTML += `<td class="action-cell" style="display: none;">
                        <button class="btn btn-danger btn-sm delete-row" title="Delete row">
                            <i class="fas fa-trash-alt"></i>
                        </button>
                    </td>`;

        row.innerHTML = rowHTML;
        tbody.appendChild(row);
    });

    const totalRow = document.createElement("tr");
    totalRow.id = "total-row";
    let totalHTML = `<td>Total</td>`;
    for (let i = 0; i < 20; i++)
        totalHTML += `<td><input type="text" class="form-control form-control-sm" readonly></td>`;
    totalHTML += `<td class="action-cell" style="display: none;"></td>`;
    totalRow.innerHTML = totalHTML;
    tbody.appendChild(totalRow);
}

// --- LIVE TOTAL CALCULATION ---
function setupAutoTotal() {
    const tableBody = document.querySelector("#editable-table tbody");
    tableBody.addEventListener("input", function (e) {
        if (!e.target.matches("input")) return;
        calculateAndUpdateTotals();
    });
}

// --- CALCULATE TOTALS ---
function calculateAndUpdateTotals() {
    const columnSums = new Array(20).fill(0);
    const dataRows = document.querySelectorAll("#editable-table tbody tr:not(#total-row)");

    dataRows.forEach(row => {
        const cells = row.querySelectorAll("td");
        for (let i = 1; i <= 20; i++) {
            if (cells[i]) {
                const valStr = getCellValue(cells[i]);
                const valNum = parseFloat(valStr) || 0;
                columnSums[i - 1] += valNum;
            }
        }
    });

    const totalRow = document.querySelector("#editable-table tbody tr#total-row");
    if (totalRow) {
        const totalCells = totalRow.querySelectorAll("td");
        for (let i = 1; i <= 20; i++) {
            if (totalCells[i]) {
                const sum = columnSums[i - 1];
                const formattedSum = (sum % 1 === 0) ? sum : sum.toFixed(2);
                const input = totalCells[i].querySelector("input");
                if (input) input.value = formattedSum;
            }
        }
    }
}

// --- TOGGLE DELETE BUTTONS ---
let showDelete = false;
function modifyRow() {
    showDelete = !showDelete;

    if (showDelete) {
        $("th.action-column, td.action-cell").show();
        $(".delete-row").show();
    } else {
        $("th.action-column, td.action-cell").hide();
        $(".delete-row").hide();
    }
}

// --- ON PAGE LOAD ---
$(document).ready(function () {
    setupUploadBox('uploadBox3');
    setupUploadBox('uploadBox4');
    loadPAPTable();
    setupAutoTotal();
});
