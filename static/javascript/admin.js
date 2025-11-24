document.addEventListener("DOMContentLoaded", function () {
    const yearSelect = document.getElementById("yearSelect");
    const currentYear = new Date().getFullYear();

    // Populate Year dropdown
    for (let i = currentYear; i <= currentYear + 5; i++) {
        const opt = document.createElement("option");
        opt.value = i;
        opt.textContent = i;
        yearSelect.appendChild(opt);
    }

    // Save & Next button
    $("#saveNextBtn").on("click", function () {
        saveMonthYear()
            .then(() => {
                hideLoader();
                alert("✅ Month & Year saved successfully!");
                window.location.href = "/table1";
            })
            .catch((err) => {
                hideLoader();
                console.error("Save failed:", err);
            });
    });

    // Reset button
    $("#resetBtn").on("click", function () {
        $("#monthSelect").val('');
        $("#yearSelect").val('');
        $("#dateMsg").text('');
    });

    // Save function
    const saveMonthYear = () => {
        return new Promise((resolve, reject) => {
            if (!confirm('📝 Are you sure to save Month & Year?')) {
                return reject("User cancelled");
            }

            try {
                const month = $("#monthSelect").val();
                const year = $("#yearSelect").val();

                // Validation
                if (!month || !year) {
                    $("#dateMsg").text("⚠️ Please select both Month and Year.");
                    return reject("Validation failed");
                }
                $("#dateMsg").text("");

                showLoader();

                const monthYearData = {
                    month: month,
                    year: year,
                    createddate: new Date().toISOString(),
                    user: "1",
                    draft_status: 0
                };

                // $.ajax({
                //     type: "POST",
                //     url: "/submit_admin",
                //     data: JSON.stringify(monthYearData),
                //     contentType: "application/json; charset=utf-8",
                //     success: function (response) {
                //         if (response && response.status === "success") {
                //             resolve();
                //         } else if (response && response.error && response.error.includes("Duplicate")) {
                //             $("#dateMsg").text(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${response.existing_reciptno}`);
                //             reject("Duplicate entry");
                //         } else {
                //             $("#dateMsg").text("❌ Failed to save. Try again.");
                //             reject(response);
                //         }
                //     },
                //     error: function (xhr) {
                //         if (xhr.status === 409) {
                //             const resp = xhr.responseJSON;
                //             $("#dateMsg").text(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${resp.existing_reciptno}`);
                //             reject("Duplicate entry");
                //         } else {
                //             $("#dateMsg").text("🚨 Server error occurred.");
                //             reject(xhr);
                //         }
                //     }
                // });
                $.ajax({
                    type: "POST",
                    url: "/submit_admin",
                    data: JSON.stringify(monthYearData),
                    contentType: "application/json; charset=utf-8",
                    success: function (response) {
                        if (response && response.status === "success") {
                            resolve();
                        } else if (response && response.error && response.error.includes("Duplicate")) {
                            alert(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${response.existing_reciptno}`);
                            $("#dateMsg").text(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${response.existing_reciptno}`);
                            reject("Duplicate entry");
                        } else {
                            $("#dateMsg").text("❌ Failed to save. Try again.");
                            reject(response);
                        }
                    },
                    error: function (xhr) {
                        if (xhr.status === 409) {
                            const resp = xhr.responseJSON;
                            alert(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${resp.existing_reciptno}`);
                            $("#dateMsg").text(`⚠️ Entry for ${month} ${year} already exists! Receipt No: ${resp.existing_reciptno}`);
                            reject("Duplicate entry");
                        } else {
                            $("#dateMsg").text("🚨 Server error occurred.");
                            reject(xhr);
                        }
                    }
                });

            } catch (err) {
                console.error("Unexpected error:", err);
                reject(err);
            }
        });
    };

    // Loader functions
    function showLoader() {
        if (!document.getElementById("loader")) {
            const loader = document.createElement("div");
            loader.id = "loader";
            loader.style.position = "fixed";
            loader.style.top = "0";
            loader.style.left = "0";
            loader.style.width = "100%";
            loader.style.height = "100%";
            loader.style.backgroundColor = "rgba(0,0,0,0.4)";
            loader.style.display = "flex";
            loader.style.justifyContent = "center";
            loader.style.alignItems = "center";
            loader.style.zIndex = "1000";
            loader.innerHTML = `<div style="padding: 20px; background: white; border-radius: 10px; font-size: 18px;">⏳ Saving...</div>`;
            document.body.appendChild(loader);
        }
    }

    function hideLoader() {
        const loader = document.getElementById("loader");
        if (loader) {
            loader.remove();
        }
    }
});
