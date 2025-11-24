$(document).ready(function () {
    const table = document.querySelector("table tbody");
    const addRowButton = document.getElementById("addRowButton");
    const modifyBtn = document.querySelector(".modify-btn");

    let addWithDelete = false; // flag to control whether new rows have delete

    function createDropdown(options) {
        const select = document.createElement("select");
        select.classList.add("form-control");
        const defaultOpt = document.createElement("option");
        defaultOpt.value = "";
        defaultOpt.textContent = "";
        select.appendChild(defaultOpt);

        options.forEach(opt => {
            const option = document.createElement("option");
            option.textContent = opt;
            select.appendChild(option);
        });
        return select;
    }

    function addRow(withDelete = false) {
        const newRow = document.createElement("tr");
        newRow.innerHTML = `
            <td contenteditable="true"></td>
            <td><input type="date" class="form-control"></td>
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            <td contenteditable="true"></td>
            <td>
              <select class="form-control">
                <option value="">CS01</option>
                <option>CS02</option><option>CS03</option>
                <option>CS04</option><option>CS05</option><option>CS06</option>
                <option>CS07</option><option>CS08</option><option>CS09</option><option>CS10</option>
              </select>
            </td>
            <td>
              <select class="form-control">
                <option value="">I</option>
                <option>II</option><option>III</option><option>IV</option><option>V</option>
              </select>
            </td>
            <td>
              <select class="form-control">
                <option value="">Open</option>
                <option>Close</option>
              </select>
            </td>
        `;

        // Add delete button only in modify mode
        if (withDelete) {
            const deleteCell = document.createElement("td");
            const deleteBtn = document.createElement("button");
            deleteBtn.innerHTML = '<i class="fas fa-trash-alt"></i>';
            deleteBtn.classList.add("btn", "btn-danger", "btn-sm", "delete-btn");
            deleteBtn.addEventListener("click", () => newRow.remove());
            deleteCell.appendChild(deleteBtn);
            newRow.appendChild(deleteCell);
        }

        table.appendChild(newRow);
    }

    function modifyRow() {
        const rows = document.querySelectorAll("table tbody tr");

        // Add header "Action" once
        const headerRow = document.querySelector("table thead tr");
        if (headerRow && headerRow.children.length === 9) {
            const newHeader = document.createElement("th");
            newHeader.textContent = "Action";
            headerRow.appendChild(newHeader);
        }

        // Add delete button to existing rows
        rows.forEach((row) => {
            if (!row.querySelector(".delete-btn") && row.children.length === 9) {
                const deleteCell = document.createElement("td");
                const deleteBtn = document.createElement("button");
                deleteBtn.innerHTML = '<i class="fas fa-trash-alt"></i>';
                deleteBtn.classList.add("btn", "btn-danger", "btn-sm", "delete-btn");
                deleteBtn.addEventListener("click", () => row.remove());
                deleteCell.appendChild(deleteBtn);
                row.appendChild(deleteCell);
            }
        });

        // enable delete for future rows
        addWithDelete = true;
    }

    // only one listener for Add button
    addRowButton.addEventListener("click", addRow);

    // Modify button
    modifyBtn.addEventListener("click", modifyRow);

    // ---------------- Save Data ----------------
    function collectTableData() {
        const rows = table.querySelectorAll("tr");
        const tableData = [];

        rows.forEach((row) => {
            const cells = row.querySelectorAll("td");
            const rowData = {
                s_chainagekp: cells[0]?.innerText.trim(),
                s_reporteddate: cells[1]?.querySelector("input")?.value || "",
                s_village: cells[2]?.innerText.trim(),
                s_district: cells[3]?.innerText.trim(),
                s_typeofissue: cells[4]?.innerText.trim(),
                s_detailsofissue: cells[5]?.innerText.trim(),
                s_area: cells[6]?.querySelector("select")?.value || "",
                s_category: cells[7]?.querySelector("select")?.value || "",
                s_status: cells[8]?.querySelector("select")?.value || ""
            };
            tableData.push(rowData);
        });

        return tableData;
    }

    function saveTableData() {
        const data = collectTableData();

        return new Promise((resolve, reject) => {
            if (!confirm("Do you want to save your data as a draft?")) {
                return reject("User cancelled");
            }

            $.ajax({
                type: "POST",
                url: "/save_table5",
                data: JSON.stringify(data),
                contentType: "application/json",
                success: function (response) {
                    if (response && response.status === "success") {
                        resolve();
                    } else {
                        alert(" Failed to save data. Try again.");
                        reject(response);
                    }
                },
                error: function (err) {
                    console.error("Error saving data:", err);
                    alert(" Server error occurred while saving data.");
                    reject(err);
                }
            });
        });
    }

    // -------- Save Draft Button Behavior --------
    $("#btnsavedraft").on("click", function () {
        const saveBtn = this;

        saveTableData()
            .then(() => {
                alert(" Draft saved successfully!");
                // Disable and style the button after success
                saveBtn.disabled = true;
                saveBtn.textContent = "Saved";
                saveBtn.classList.remove("btn-primary");
                saveBtn.classList.add("btn-secondary");
            })
            .catch(err => console.log("Save cancelled or failed:", err));
    });

    // ---------- Navigation ----------
    $("#btnBack").on("click", () => window.location.href = "/table4");
    $("#btnNext").on("click", () => window.location.href = "/table6");
});
