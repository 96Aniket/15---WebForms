$(document).ready(function () {

  const table = document.getElementById("myTable");
  const tbody = table.querySelector("tbody");
  const addRowButton = document.getElementById("addRowButton");
  const modifyButton = document.querySelector(".modify-btn");
  let actionColumnVisible = false;

  // ===== Function to update Sr.No =====
  function updateSerialNumbers() {
    const rows = tbody.querySelectorAll("tr");
    rows.forEach((row, index) => {
      const firstCell = row.querySelector("td");
      if (firstCell) {
        firstCell.textContent = index + 1;
      }
    });
  }

  // ===== Function to calculate column totals =====
  function calculateTotals() {
    let totalWeightage = 0;
    let totalAchieved = 0;
    // let totalRemarks = 0;

    const rows = tbody.querySelectorAll("tr");

    rows.forEach(row => {
      const cells = row.querySelectorAll("td");

      const weightage = parseFloat(cells[3]?.innerText.trim()) || 0;
      const achieved = parseFloat(cells[4]?.innerText.trim()) || 0;
    //   const remarks = parseFloat(cells[5]?.innerText.trim()) || 0;

      totalWeightage += weightage;
      totalAchieved += achieved;
    //   totalRemarks += remarks;
    });

    // Update footer total row
    const footerRow = table.querySelector("tfoot tr");
    if (footerRow) {
      const footerCells = footerRow.querySelectorAll("td");
      footerCells[3].textContent = totalWeightage.toFixed(2);
      footerCells[4].textContent = totalAchieved.toFixed(2);
    //   footerCells[5].textContent = totalRemarks.toFixed(2);
    }
  }

  // ===== Function to show Action column =====
  function modifyRow() {
    if (actionColumnVisible) return;

    const headerRow = table.querySelector("thead tr");
    const actionHeader = document.createElement("th");
    actionHeader.textContent = "Action";
    actionHeader.classList.add("action-col");
    headerRow.appendChild(actionHeader);

    // Add delete buttons
    const rows = tbody.querySelectorAll("tr");
    rows.forEach(row => {
      const deleteCell = document.createElement("td");
      deleteCell.classList.add("action-col");

      const deleteBtn = document.createElement("button");
      deleteBtn.innerHTML = '<i class="fas fa-trash-alt"></i>';
      deleteBtn.classList.add("btn", "btn-danger", "btn-sm");

      deleteBtn.addEventListener("click", () => {
        row.remove();
        updateSerialNumbers();
        calculateTotals();
      });

      deleteCell.appendChild(deleteBtn);
      row.appendChild(deleteCell);
    });

    actionColumnVisible = true;
  }

  // ===== Add New Row =====
  addRowButton.addEventListener("click", () => {
    const newRow = document.createElement("tr");

    for (let i = 0; i < 6; i++) {
      const cell = document.createElement("td");

      if (i === 0) {
        cell.textContent = "";
        cell.contentEditable = false;
      } else {
        cell.contentEditable = true;
      }

      newRow.appendChild(cell);
    }

    if (actionColumnVisible) {
      const deleteCell = document.createElement("td");
      deleteCell.classList.add("action-col");

      const deleteBtn = document.createElement("button");
      deleteBtn.innerHTML = '<i class="fas fa-trash-alt"></i>';
      deleteBtn.classList.add("btn", "btn-danger", "btn-sm");

      deleteBtn.addEventListener("click", () => {
        newRow.remove();
        updateSerialNumbers();
        calculateTotals();
      });

      deleteCell.appendChild(deleteBtn);
      newRow.appendChild(deleteCell);
    }

    tbody.appendChild(newRow);
    updateSerialNumbers();
    calculateTotals();
  });

  modifyButton.addEventListener("click", modifyRow);

  // ===== Collect Table Data =====
  function collectTableData() {
    const rows = document.querySelectorAll("#myTable tbody tr");
    const data = [];

    const totalScoreInput = document.querySelector("#myTable tbody input");
    const totalScore = totalScoreInput ? totalScoreInput.value.trim() : "";

    const note1Cell = document.getElementById("note1Cell");
    const note1 = note1Cell ? note1Cell.innerText.trim() : "";
    const note2 = document.getElementById("note2Cell").innerText.trim();

    const uploadedImg = document.querySelector("#uploadedImagePreview img");
    const imgSrc = uploadedImg ? uploadedImg.src : "";

    rows.forEach((row, index) => {
      const cells = row.querySelectorAll("td");
      data.push({
        s_rowno: index + 1,
        s_rowtitle: cells[1]?.innerText.trim() || "",
        s_activity: cells[2]?.innerText.trim() || "",
        s_weightage: cells[3]?.innerText.trim() || "",
        s_achived: cells[4]?.innerText.trim() || "",
        s_remarks: cells[5]?.innerText.trim() || "",
        s_total_score: totalScore,
        s_note1: note1,
        s_note2: note2 || "",
        s_img: imgSrc
      });
    });

    console.log("Collected Table Data:", data);
    return data;
  }

  // ===== Send Data to Backend =====
function sendTableData() {
  // 🟢 Ask user before saving
  if (!confirm(" Do you want to save your data as a draft?")) {
    return; // User cancelled
  }

  const tablePayload = collectTableData();

  fetch("/save_table7", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(tablePayload)
  })
    .then(response => {
      if (!response.ok) throw new Error("Network error");
      return response.json();
    })
    .then(result => {
      // 🟢 Show custom success message
      alert(" Draft saved successfully!");

      $("#btnsavedraft")
        .prop("disabled", true)
        .text("Saved")
        .removeClass("btn-primary")
        .addClass("btn-secondary");
    })
    .catch(error => {
      console.error(" Error saving data:", error);
      alert(" Failed to save data.");
    });
}


  // Attach Save Draft Button
  document.getElementById("btnsavedraft").addEventListener("click", sendTableData);

  // Recalculate totals when any cell is edited
  $("#myTable").on("input", "td[contenteditable='true']", function () {
    calculateTotals();
  });

  // Initialize Sr.No & Totals
  updateSerialNumbers();
  calculateTotals();
});


// ===== Navigation =====
$("#btnBack").on("click", function () {
  window.location.href = "/table6";
});

$("#btnNext").on("click", function () {
  window.location.href = "/table8";
});

// ===== Image Upload with Preview =====
$(document).ready(function () {
  const uploadBtn = document.querySelector(".upload-btn");
  const fileInput = document.getElementById("fileInput");
  const previewContainer = document.getElementById("uploadedImagePreview");
  const uploadArea = document.getElementById("uploadArea");

  uploadBtn.addEventListener("click", () => fileInput.click());

  fileInput.addEventListener("change", (event) => {
    const file = event.target.files[0];
    if (file && file.type.startsWith("image/")) {
      const reader = new FileReader();
      reader.onload = function (e) {
        previewContainer.innerHTML = `
          <img src="${e.target.result}" 
               alt="Uploaded Image" 
               style="max-width: 300px; margin-top: 10px; border-radius: 10px;">
        `;
      };
      reader.readAsDataURL(file);
    } else {
      alert("Please select a valid image file!");
    }
  });

  uploadArea.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadArea.classList.add("drag-over");
  });

  uploadArea.addEventListener("dragleave", () => uploadArea.classList.remove("drag-over"));

  uploadArea.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadArea.classList.remove("drag-over");
    const file = e.dataTransfer.files[0];

    if (file && file.type.startsWith("image/")) {
      const reader = new FileReader();
      reader.onload = function (event) {
        previewContainer.innerHTML = `
          <img src="${event.target.result}" 
               alt="Uploaded Image" 
               style="max-width: 300px; margin-top: 10px; border-radius: 10px;">
        `;
      };
      reader.readAsDataURL(file);
    } else {
      alert("Please drop a valid image file!");
    }
  });
});
