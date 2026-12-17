
// ==========================================
// CONTENTAI - FRONTEND JAVASCRIPT
// ==========================================

const API_URL = "http://127.0.0.1:8000";

let generatedData = null;
let activeTab = "article";


// DOM ELEMENTS
const contentForm = document.getElementById("contentForm");

const topicInput = document.getElementById("topic");

const generateBtn = document.getElementById("generateBtn");

const charCount = document.getElementById("charCount");

const progressSection = document.getElementById("progressSection");

const progressMessage = document.getElementById("progressMessage");

const progressFill = document.getElementById("progressFill");

const progressPercent = document.getElementById("progressPercent");

const resultsSection = document.getElementById("results");

const resultContent = document.getElementById("resultContent");

const resultTitle = document.getElementById("resultTitle");

const errorMessage = document.getElementById("errorMessage");

const errorText = document.getElementById("errorText");


// AGENT CONFIGURATION
const agents = [
    {
        id: "agent-research",
        key: "research",
        name: "Research Agent"
    },
    {
        id: "agent-strategist",
        key: "strategy",
        name: "Content Strategist"
    },
    {
        id: "agent-writer",
        key: "article",
        name: "Content Writer"
    },
    {
        id: "agent-editor",
        key: "editing",
        name: "Editor & Fact-Checker"
    },
    {
        id: "agent-seo",
        key: "seo",
        name: "SEO Agent"
    }
];


// RESULT TAB CONFIGURATION
const tabNames = {
    article: "Final Article",
    research: "Research Findings",
    strategy: "Content Strategy",
    editing: "Editorial Review",
    seo: "SEO Optimization"
};


// CHARACTER COUNTER
topicInput.addEventListener("input", () => {

    charCount.textContent = `${topicInput.value.length} / 300`;

});


// UPDATE AGENT STATUS
function updateAgentStatus(index, status) {

    const agent = agents[index];

    const card = document.getElementById(agent.id);

    if (!card) return;

    const statusElement = card.querySelector(".agent-status");

    card.classList.remove("running", "completed");

    if (status === "running") {

        card.classList.add("running");

        statusElement.textContent = "Working...";

    }

    else if (status === "completed") {

        card.classList.add("completed");

        statusElement.textContent = "Completed";

    }

    else {

        statusElement.textContent = "Waiting";

    }

}


// RESET AGENTS
function resetAgents() {

    agents.forEach((agent, index) => {

        updateAgentStatus(index, "waiting");

    });

}


// PROGRESS UPDATE
function updateProgress(percent, message) {

    progressFill.style.width = `${percent}%`;

    progressPercent.textContent = `${percent}% Complete`;

    progressMessage.textContent = message;

}


// ERROR DISPLAY
function showError(message) {

    errorMessage.classList.remove("hidden");

    errorText.textContent = message;

}

function hideError() {

    errorMessage.classList.add("hidden");

    errorText.textContent = "";

}


// GENERATE CONTENT
contentForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const topic = topicInput.value.trim();

    const audience = document.getElementById("audience").value;

    const tone = document.getElementById("tone").value;


    // VALIDATION
    if (topic.length < 3) {

        showError("Please enter a topic containing at least 3 characters.");

        return;

    }


    hideError();

    resultsSection.classList.add("hidden");

    progressSection.classList.remove("hidden");

    generateBtn.disabled = true;

    generateBtn.innerHTML = `
        <i class="fa-solid fa-spinner fa-spin"></i>
        <span>Generating Content...</span>
    `;


    resetAgents();

    updateProgress(5, "Connecting to the AI system...");


    try {

        // Check backend health
        const healthResponse = await fetch(`${API_URL}/health`);

        if (!healthResponse.ok) {

            throw new Error("Backend server is not responding.");

        }


        updateProgress(10, "Starting your AI agent team...");


        // Send request to FastAPI
        const response = await fetch(`${API_URL}/api/generate`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                topic: topic,

                audience: audience,

                tone: tone

            })

        });


        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                errorData.detail || "Content generation failed."
            );

        }


        // Get generated result
        
const data = await response.json();

// Verify backend response
if (data.status !== "success") {
    throw new Error(data.message || "Generation was unsuccessful.");
}

// Verify all five agent outputs
const requiredKeys = [
    "research",
    "strategy",
    "article",
    "editing",
    "seo"
];

const missing = requiredKeys.filter(
    key => !String(data[key] || "").trim()
);

if (missing.length > 0) {
    throw new Error(
        "Missing agent results: " + missing.join(", ")
    );
}

generatedData = data;

console.log("All five agent outputs received:", data);



        // Mark agents completed after successful response
        agents.forEach((agent, index) => {

            updateAgentStatus(index, "completed");

        });


        updateProgress(100, "All five AI agents completed successfully!");


        // Display final results
        displayResult("article");


        resultsSection.classList.remove("hidden");


        setTimeout(() => {

            resultsSection.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        }, 200);


    }

    catch (error) {

        console.error("Generation Error:", error);

        showError(
            error.message || "Something went wrong. Please try again."
        );

        updateProgress(0, "Content generation failed.");

    }

    finally {

        generateBtn.disabled = false;

        generateBtn.innerHTML = `
            <i class="fa-solid fa-wand-magic-sparkles"></i>
            <span>Generate Article</span>
            <i class="fa-solid fa-arrow-right"></i>
        `;

    }

});


// DISPLAY RESULT
function displayResult(tab) {

    if (!generatedData) return;

    activeTab = tab;

    const content = generatedData[tab];

    resultTitle.textContent = tabNames[tab];

    resultContent.textContent = content || "No content available.";


    // Update active tab
    document.querySelectorAll(".result-tab").forEach(button => {

        button.classList.toggle(
            "active",
            button.dataset.tab === tab
        );

    });

}


// TAB CLICK EVENTS
document.querySelectorAll(".result-tab").forEach(button => {

    button.addEventListener("click", () => {

        displayResult(button.dataset.tab);

    });

});


// COPY CONTENT
document.getElementById("copyBtn").addEventListener("click", async () => {

    if (!generatedData) return;

    const content = generatedData[activeTab] || "";

    try {

        await navigator.clipboard.writeText(content);

        const button = document.getElementById("copyBtn");

        button.innerHTML = `
            <i class="fa-solid fa-check"></i>
            Copied!
        `;

        setTimeout(() => {

            button.innerHTML = `
                <i class="fa-regular fa-copy"></i>
                Copy
            `;

        }, 2000);

    }

    catch (error) {

        showError("Unable to copy content. Please try again.");

    }

});


// DOWNLOAD FINAL REPORT
document.getElementById("downloadBtn").addEventListener("click", () => {

    if (!generatedData) return;

    const report = generatedData.report_markdown;

    if (!report) {

        showError("Final report is not available.");

        return;

    }

    const blob = new Blob(
        [report],
        { type: "text/markdown;charset=utf-8" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    const safeTopic = generatedData.topic
        .replace(/[^a-z0-9]+/gi, "-")
        .replace(/^-|-$/g, "")
        .toLowerCase();

    link.href = url;

    link.download = `${safeTopic || "content"}-report.md`;

    document.body.appendChild(link);

    link.click();

    link.remove();

    URL.revokeObjectURL(url);

});


// SIDEBAR NAVIGATION
document.querySelectorAll(".nav-item").forEach(link => {

    link.addEventListener("click", () => {

        document.querySelectorAll(".nav-item").forEach(item => {

            item.classList.remove("active");

        });

        link.classList.add("active");

    });

});


// INITIAL STATE
resetAgents();

console.log("ContentAI Frontend initialized successfully.");
