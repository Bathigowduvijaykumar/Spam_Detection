
async function checkSpam() {

    const message = document.getElementById("message").value.trim();

    const button = document.getElementById("checkBtn");
    const error = document.getElementById("error");

    error.textContent = "";

    if (!message) {
        error.textContent = "Please enter a message!";
        error.style.color = "#ff657c";
        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";

    try {

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Prediction failed.");
        }

        const isSpam = data.prediction === "spam";

        document.getElementById("empty").classList.add("hidden");

        document.getElementById("result").classList.remove("hidden");

        const prediction = document.getElementById("prediction");
        const icon = document.getElementById("resultIcon");

        if (isSpam) {

            prediction.textContent = "⚠ SPAM DETECTED";

            prediction.style.color = "#ff657c";

            icon.textContent = "⚠";

            icon.className = "result-icon spam-icon";

        } else {

            prediction.textContent = "✓ NOT SPAM";

            prediction.style.color = "#63e6dc";

            icon.textContent = "✓";

            icon.className = "result-icon";

        }

        document.getElementById("confidence").textContent =
            "Confidence: " + data.confidence + "%";

        document.getElementById("spamProbability").textContent =
            data.spam_probability + "%";

        document.getElementById("hamProbability").textContent =
            data.ham_probability + "%";

        const bar = document.getElementById("progressBar");

        bar.className = isSpam ? "spam" : "";

        bar.style.width = "0%";

        requestAnimationFrame(() => {
            bar.style.width = data.confidence + "%";
        });

    } catch (err) {

        error.textContent = err.message;

    } finally {

        button.disabled = false;
        button.textContent = "Analyze Message →";

    }
}
