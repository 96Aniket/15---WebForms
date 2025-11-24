function modifyRow() {
  // Show delete buttons and action column
  document.querySelectorAll('.action-column').forEach(col => {
    col.style.display = '';
  });
}

document.getElementById('addRowButton').addEventListener('click', () => {
  const table = document.querySelector('table tbody');
  const newRow = document.createElement('tr');

  for (let i = 0; i < 10; i++) {
    const cell = document.createElement('td');
    cell.contentEditable = true;
    newRow.appendChild(cell);
  }

  // Action column for delete
  const actionCell = document.createElement('td');
  actionCell.classList.add('action-column');
  actionCell.innerHTML = `<button class="btn btn-sm btn-danger delete-btn"><i class="fas fa-trash"></i></button>`;
  newRow.appendChild(actionCell);

  table.appendChild(newRow);
});

document.addEventListener('click', function (event) {
  if (event.target.closest('.delete-btn')) {
    const row = event.target.closest('tr');
    row.remove();
  }
});

document.getElementById('btnDraft').addEventListener('click', () => {
  const rows = [];
  const tableRows = document.querySelectorAll('table tbody tr');

  tableRows.forEach((tr, index) => {
    const cells = tr.querySelectorAll('td');
    if (cells.length < 10) return;

    const rowData = {
      s_rowno: index + 1,
      s_srnumber: cells[0].innerText.trim(),
      s_dateofissue: cells[1].innerText.trim(),
      s_segments: cells[2].innerText.trim(),
      s_risklevel: cells[3].innerText.trim(),
      s_controlmeasuresadopted: cells[4].innerText.trim(),
      s_presentstatus: cells[5].innerText.trim(),
      s_presentrisklevel: cells[6].innerText.trim(),
      s_responsibility: cells[7].innerText.trim(),
      s_targetdate: cells[8].innerText.trim(),
      s_remark: cells[9].innerText.trim()
    };

    rows.push(rowData);
  });

  // --- Confirmation before saving ---
  if (!confirm("Do you want to save this data as a draft?")) return;

  fetch('/submit_table9', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(rows)
  })
  .then(response => response.json())
  .then(data => {
    if (data.status === 'success') {
      alert(" Draft saved successfully!");

      // --- Disable Save Button after success ---
      const btnDraft = document.getElementById("btnDraft");
      btnDraft.innerText = "Saved";
      btnDraft.classList.remove("btn-primary");
      btnDraft.classList.add("btn-secondary");
      btnDraft.disabled = true;
    } else {
      alert("❌ Failed to save data: " + data.message);
    }
  })
  .catch(error => {
    console.error("❌ Error submitting data:", error);
    alert("❌ Error submitting data to server.");
  });
});


// ===== Navigation Buttons =====
$("#btnBack").on("click", function () {
  window.location.href = "/table8";
});

$("#btnNext").on("click", function () {
  window.location.href = "/table11";
});
