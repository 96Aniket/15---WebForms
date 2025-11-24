$(document).ready(function () {

  // =========================
  // IMAGE UPLOAD PREVIEW LOGIC
  // =========================
  function setupImageUpload(uploadBoxId) {
    const uploadBox = document.getElementById(uploadBoxId);
    const fileInput = uploadBox.querySelector("input[type='file']");
    const uploadBtn = uploadBox.querySelector(".upload-btn");
    const previewArea = uploadBox.querySelector(".upload-area");

    // Click button → open file dialog
    uploadBtn.addEventListener("click", () => fileInput.click());

    // File selected
    fileInput.addEventListener("change", (e) => handleFile(e.target.files[0], uploadBox, previewArea));

    // Drag & Drop
    uploadBox.addEventListener("dragover", (e) => {
      e.preventDefault();
      uploadBox.classList.add("drag-over");
    });
    uploadBox.addEventListener("dragleave", () => uploadBox.classList.remove("drag-over"));
    uploadBox.addEventListener("drop", (e) => {
      e.preventDefault();
      uploadBox.classList.remove("drag-over");
      handleFile(e.dataTransfer.files[0], uploadBox, previewArea);
    });
  }

  function handleFile(file, uploadBox, previewArea) {
    if (!file || !file.type.startsWith("image/")) {
      alert("Please select a valid image file!");
      return;
    }
    const reader = new FileReader();
    reader.onload = (e) => {
      uploadBox.dataset.base64 = e.target.result; // Store Base64
      previewArea.innerHTML = `<img src="${e.target.result}" alt="Preview" style="max-width:200px;margin-top:10px;border-radius:10px;">`;
    };
    reader.readAsDataURL(file);
  }

  // Initialize image boxes
  setupImageUpload("uploadBox3");
  setupImageUpload("uploadBox4");

  // =========================
  // SAVE TABLE DATA
  // =========================
  $("#btnDraft").click(function () {
    const saveBtn = this;

    if (!confirm("Do you want to save your data as a draft?")) {
      return;
    }

    const newIssues = $("#newIssuesCell").text().trim();
    const resolvedIssues = $("#resolvedIssuesCell").text().trim();
    const generalNote = $("#generalNoteCell").text().trim();
    const categoryDetails = $("#categoryDetailsCell").text().trim();
    const extraNote = $("#extraNoteCell").text().trim();

    const rows = [];

    $("table tbody tr.data-row").each(function () {
      const cells = $(this).find("td");
      rows.push({
        s_rowno: cells.eq(0).text().trim(),
        s_jurisdiction: cells.eq(1).text().trim(),

        s_cat1_previous: cells.eq(2).text().trim(),
        s_cat1_new: cells.eq(3).text().trim(),
        s_cat1_resolved: cells.eq(4).text().trim(),
        s_cat1_pending: cells.eq(5).text().trim(),

        s_cat2_previous: cells.eq(6).text().trim(),
        s_cat2_new: cells.eq(7).text().trim(),
        s_cat2_resolved: cells.eq(8).text().trim(),
        s_cat2_pending: cells.eq(9).text().trim(),

        s_cat3_previous: cells.eq(10).text().trim(),
        s_cat3_new: cells.eq(11).text().trim(),
        s_cat3_resolved: cells.eq(12).text().trim(),
        s_cat3_pending: cells.eq(13).text().trim(),

        s_cat4_previous: cells.eq(14).text().trim(),
        s_cat4_new: cells.eq(15).text().trim(),
        s_cat4_resolved: cells.eq(16).text().trim(),
        s_cat4_pending: cells.eq(17).text().trim(),

        s_cumu_previous: cells.eq(18).text().trim(),
        s_cumu_new: cells.eq(19).text().trim(),
        s_cumu_resolved: cells.eq(20).text().trim(),
        s_cumu_pending: cells.eq(21).text().trim(),

        // Notes
        new_issues_this_month: newIssues,
        issues_resolved_this_month: resolvedIssues,
        general_note: generalNote,
        category_details: categoryDetails,
        extra_note: extraNote,

        // Images
        b_img1: $("#uploadBox3")[0].dataset.base64 || "",
        b_img2: $("#uploadBox4")[0].dataset.base64 || ""
      });
    });

    console.log("Data to be saved:", rows);

    $.ajax({
      url: "/submit_table6",
      type: "POST",
      contentType: "application/json",
      data: JSON.stringify(rows),
      success: () => {
        alert(" Draft saved successfully!");

        // 🔒 Disable save button after success
        $(saveBtn)
          .prop("disabled", true)
          .text("Saved")
          .removeClass("btn-primary")
          .addClass("btn-secondary");
      },
      error: (xhr) => {
        alert(" Failed to save: " + xhr.responseText);
      }
    });
  });

  // =========================
  // NAVIGATION
  // =========================
  $("#btnBack").click(() => window.location.href = "/table5");
  $("#btnNext").click(() => window.location.href = "/table7");
});
