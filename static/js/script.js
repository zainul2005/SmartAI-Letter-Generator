
const form = document.getElementById("letterForm");
const generateBtn = document.getElementById("generateBtn");
const loading = document.getElementById("loading");
const resultSection = document.getElementById("resultSection");
const letterOutput = document.getElementById("letterOutput");
const errorMessage = document.getElementById("errorMessage");
const categoryInput = document.getElementById("category");
const durationField = document.getElementById("durationField");
const leaveFields = document.getElementById("leaveFields");
const leaveDaysInput = document.getElementById("leaveDays");
const singleLeaveDateField = document.getElementById("singleLeaveDateField");
const leaveDateInput = document.getElementById("leaveDate");
const leaveDateRangeFields = document.getElementById("leaveDateRangeFields");
const leaveStartDateInput = document.getElementById("leaveStartDate");
const leaveEndDateInput = document.getElementById("leaveEndDate");

function updateDateFields() {
    const isLeaveLetter = categoryInput.value === "Leave Letter";
    const isSingleDay = leaveDaysInput.value === "1";

    durationField.hidden = isLeaveLetter;
    leaveFields.hidden = !isLeaveLetter;
    singleLeaveDateField.hidden = !isLeaveLetter || !isSingleDay;
    leaveDateRangeFields.hidden = !isLeaveLetter || isSingleDay;

    leaveDaysInput.required = isLeaveLetter;
    leaveDateInput.required = isLeaveLetter && isSingleDay;
    leaveStartDateInput.required = isLeaveLetter && !isSingleDay;
    leaveEndDateInput.required = isLeaveLetter && !isSingleDay;
}

categoryInput.addEventListener("change", updateDateFields);
leaveDaysInput.addEventListener("input", updateDateFields);
updateDateFields();

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    errorMessage.textContent = "";
    resultSection.hidden = true;
    loading.hidden = false;
    generateBtn.disabled = true;
    generateBtn.textContent = "Generating...";

    const formData = {
        category: categoryInput.value,
        name: document.getElementById("name").value.trim(),
        recipient: document.getElementById("recipient").value.trim(),
        reason: document.getElementById("reason").value.trim(),
        duration: document.getElementById("duration").value.trim(),
        leave_days: leaveDaysInput.value,
        leave_date: leaveDateInput.value,
        leave_start_date: leaveStartDateInput.value,
        leave_end_date: leaveEndDateInput.value,
        tone: document.getElementById("tone").value,
        language: document.getElementById("language").value
    };

    const controller = new AbortController();
    const requestTimeout = setTimeout(() => controller.abort(), 65000);

    try {
        const response = await fetch("/api/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(formData),
            signal: controller.signal
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        letterOutput.value = data.letter;
        resultSection.hidden = false;

        resultSection.scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        errorMessage.textContent = error.name === "AbortError"
            ? "The request timed out. Please try again."
            : error.message;

    } finally {
        clearTimeout(requestTimeout);
        loading.hidden = true;
        generateBtn.disabled = false;
        generateBtn.textContent = "Generate Letter with AI";
    }
});

document.getElementById("copyBtn").addEventListener("click", async function() {
    try {
        await navigator.clipboard.writeText(letterOutput.value);
        this.textContent = "Copied!";
        setTimeout(() => this.textContent = "Copy Letter", 1500);
    } catch {
        errorMessage.textContent = "Unable to copy. Please select and copy manually.";
    }
});

document.getElementById("downloadBtn").addEventListener("click", function() {
    const blob = new Blob(
        [letterOutput.value],
        { type: "text/plain;charset=utf-8" }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "Generated-Letter.txt";
    link.click();

    URL.revokeObjectURL(url);
});
