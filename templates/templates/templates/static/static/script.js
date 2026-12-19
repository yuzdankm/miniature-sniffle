
const urlInput = document.getElementById("video-url");
const downloadBtn = document.getElementById("download-btn");
const buttonText = document.getElementById("button-text");
const clearBtn = document.getElementById("clear-btn");

const progressSection = document.getElementById("progress-section");
const progressBar = document.getElementById("progress-bar");
const progressPercent = document.getElementById("progress-percent");
const progressTitle = document.getElementById("progress-title");
const progressSpeed = document.getElementById("progress-speed");
const progressEta = document.getElementById("progress-eta");

const errorMessage = document.getElementById("error-message");
const successSection = document.getElementById("success-section");
const successTitle = document.getElementById("success-title");
const fileLink = document.getElementById("file-link");

let active = false;

document.querySelectorAll(".format-option").forEach(option => {
    option.addEventListener("click", () => {
        document.querySelectorAll(".format-option").forEach(item => {
            item.classList.remove("selected");
        });

        option.classList.add("selected");
        option.querySelector("input").checked = true;
    });
});

clearBtn.addEventListener("click", () => {
    urlInput.value = "";
    urlInput.focus();
});

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");
}

function resetProgress() {
    progressSection.classList.remove("hidden");
    successSection.classList.add("hidden");
    errorMessage.classList.add("hidden");

    progressBar.style.width = "0%";
    progressPercent.textContent = "0%";
    progressTitle.textContent = "Preparing download...";
    progressSpeed.textContent = "Please wait";
    progressEta.textContent = "";
}

async function startDownload() {
    if (active) return;

    const url = urlInput.value.trim();
    const format = document.querySelector(
        'input[name="format"]:checked'
    ).value;

    if (!url) {
        showError("Please paste a YouTube URL first.");
        return;
    }

    active = true;
    downloadBtn.disabled = true;
    buttonText.textContent = "Starting...";
    resetProgress();

    try {
        const response = await fetch("/api/download", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url, format })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to start download.");
        }

        await monitorDownload(data.job_id);

    } catch (error) {
        showError(error.message);
    } finally {
        active = false;
        downloadBtn.disabled = false;
        buttonText.textContent = "Start Download";
    }
}

async function monitorDownload(jobId) {
    while (true) {
        const response = await fetch(`/api/status/${jobId}`);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to check download.");
        }

        const progress = Number(data.progress) || 0;

        progressBar.style.width = `${progress}%`;
        progressPercent.textContent = `${progress}%`;

        progressTitle.textContent =
            data.status === "processing"
                ? "Finalizing your file..."
                : data.status === "completed"
                    ? "Download completed"
                    : "Downloading your file...";

        progressSpeed.textContent = data.speed || "Processing";
        progressEta.textContent = data.eta
            ? `ETA: ${data.eta}`
            : "";

        if (data.status === "completed") {
            successSection.classList.remove("hidden");
            successTitle.textContent = data.title;
            fileLink.href = `/api/file/${jobId}`;
            progressTitle.textContent = "Ready to save!";
            return;
        }

        if (data.status === "error") {
            throw new Error(data.error || "Download failed.");
        }

        await new Promise(resolve => setTimeout(resolve, 1000));
    }
}

downloadBtn.addEventListener("click", startDownload);

urlInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
        startDownload();
    }
});
