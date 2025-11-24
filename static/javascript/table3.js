$(document).ready(function () {
    let imageData = {}; // Stores images per box

    $('#btnBack').on('click', function () {
        window.location.href = "/table2";
    });

    $('#btnNext').on('click', function () {
        window.location.href = "/table4";
    });

    // 🔹 Handle file upload and preview
    function handleFile(file, imgNo, section, uploadArea) {
        if (!file.type.startsWith("image/")) {
            alert("Only image files allowed!");
            return;
        }

        imageData[imgNo] = { file: file, section: section };

        const reader = new FileReader();
        reader.onload = function (e) {
            uploadArea.innerHTML = `
                <div class="preview-wrapper" style="position:relative; display:inline-block;">
                    <img src="${e.target.result}" style="max-width:100%; max-height:200px; border:1px solid #ccc;">
                    <button class="delete-btn" 
                        style="position:absolute; top:5px; right:5px; background:red; color:#fff; border:none; border-radius:50%; width:25px; height:25px; cursor:pointer;">✖</button>
                </div>
            `;

            uploadArea.querySelector(".delete-btn").addEventListener("click", function () {
                deleteImage(imgNo, uploadArea);
            });
        };
        reader.readAsDataURL(file);
    }

    // 🔹 Reset box to original state
    function deleteImage(imgNo, uploadArea) {
        delete imageData[imgNo];

        uploadArea.innerHTML = `
            <p>Drag & Drop Image</p>
            <p>or</p>
            <button class="upload-btn">Browse</button>
            <input type="file" accept="image/*" style="display: none;" />
        `;

        initUploadBox(uploadArea.id, imgNo, uploadArea.getAttribute("data-section"));
    }

    // 🔹 Initialize one upload box
    function initUploadBox(areaId, imgNo, section) {
        const uploadArea = document.getElementById(areaId);
        uploadArea.setAttribute("data-section", section);
        const fileInput = uploadArea.querySelector("input[type='file']");
        const browseBtn = uploadArea.querySelector(".upload-btn");

        browseBtn.addEventListener("click", () => fileInput.click());
        fileInput.addEventListener("change", e => handleFile(e.target.files[0], imgNo, section, uploadArea));

        uploadArea.addEventListener("dragover", e => {
            e.preventDefault();
            uploadArea.classList.add("dragover");
        });
        uploadArea.addEventListener("dragleave", () => uploadArea.classList.remove("dragover"));
        uploadArea.addEventListener("drop", e => {
            e.preventDefault();
            uploadArea.classList.remove("dragover");
            if (e.dataTransfer.files.length > 0) {
                handleFile(e.dataTransfer.files[0], imgNo, section, uploadArea);
            }
        });
    }

    // 🔹 Initialize all upload boxes
    initUploadBox("uploadArea", "0", "CP Graph for Nov-2024");
    initUploadBox("uploadArea1", "1", `24" Oduru & 10" Kondapalli Spur Line`);
    initUploadBox("uploadArea2", "2", `24" Oduru & 10" Kondapalli Spur Line`);
    initUploadBox("uploadArea3", "3", `30" Atakpardi & 30" Ankot Spur Line`);
    initUploadBox("uploadArea4", "4", `30" Atakpardi & 30" Ankot Spur Line`);

   // 🔹 Save Images Function
saveImages = () => {
    return new Promise((resolve, reject) => {
        // 🟢 Confirmation popup before saving
        const confirmSave = confirm("Do you want to save your images as a draft?");
        if (!confirmSave) {
            reject("User cancelled");
            return;
        }

        try {
            if (Object.keys(imageData).length === 0) {
                alert(" Please upload at least one image before saving.");
                return reject("No images selected");
            }

            const formData = new FormData();
            let index = 0;
            for (let imgNo in imageData) {
                formData.append("images", imageData[imgNo].file);
                formData.append(`img_no_${index}`, imgNo);
                formData.append(`img_name_${index}`, imageData[imgNo].file.name);
                formData.append(`section_${index}`, imageData[imgNo].section);
                index++;
            }
            formData.append("total", index);

            $.ajax({
                type: "POST",
                url: "/save_Images",
                data: formData,
                processData: false,
                contentType: false,
                success: function (response) {
                    if (response && response.status === "success") {
                        resolve();
                    } else {
                        alert(" Failed to save images. Try again.");
                        reject(response);
                    }
                },
                error: function (err) {
                    console.error("Error saving images:", err);
                    alert(" Server error occurred while saving images.");
                    reject(err);
                }
            });
        } catch (err) {
            console.error("Unexpected error:", err);
            reject(err);
        }
    });
};


    // 🔹 Save button click handler
    document.getElementById("btnsavedraft").addEventListener("click", function () {
        const saveBtn = this;

        saveImages()
            .then(() => {
                alert(" Draft saved successfully!");

                // 🔒 Disable button after save
                saveBtn.disabled = true;
                saveBtn.textContent = "Saved";
                saveBtn.classList.remove("btn-primary");
                saveBtn.classList.add("btn-secondary");
            })
            .catch(err => {
                console.log("Save cancelled or failed:", err);
            });
    });
});
