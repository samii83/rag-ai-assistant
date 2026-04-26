// Settings State
let settings = {
    embeddingModel: "all-MiniLM-L6-v2",
    answerModel: "llm",
    ollamaModel: "phi3"
};

// DOM Elements
const settingsBtn = document.getElementById("settingsBtn");
const settingsModal = document.getElementById("settingsModal");
const settingsClose = document.getElementById("settingsClose");
const embeddingModelSelect = document.getElementById("embeddingModelSelect");
const answerModelSelect = document.getElementById("answerModelSelect");
const ollamaModelSelect = document.getElementById("ollamaModelSelect");
const ollamaModelGroup = document.getElementById("ollamaModelGroup");
const answerModelDesc = document.getElementById("answerModelDesc");
const modelDisplay = document.getElementById("modelDisplay");

// ===== SETTINGS MANAGEMENT =====
function saveSettings() {
    localStorage.setItem("ragSettings", JSON.stringify(settings));
}

function loadSettings() {
    const saved = localStorage.getItem("ragSettings");
    if (saved) {
        try {
            const parsed = JSON.parse(saved);
            settings = { ...settings, ...parsed };
        } catch (e) {
            console.warn("Failed to parse saved settings, using defaults");
        }
    }
    updateSettingsUI();
}

function updateSettingsUI() {
    embeddingModelSelect.value = settings.embeddingModel;
    answerModelSelect.value = settings.answerModel;
    if (settings.ollamaModel) {
        ollamaModelSelect.value = settings.ollamaModel;
    }
    updateModelDescriptions();
    updateModelDisplay();
    highlightCurrentSelections();
}

function updateModelDescriptions() {
    if (answerModelSelect.value === 'retrieval') {
        answerModelDesc.textContent = "Retrieval → fast, less intelligent";
        ollamaModelGroup.style.display = "none";
    } else {
        answerModelDesc.textContent = "Ollama → slower, better answers";
        ollamaModelGroup.style.display = "block";
    }
}

function updateModelDisplay() {
    const answerName = settings.answerModel === 'retrieval' ? 'Retrieval' : `Ollama (${settings.ollamaModel})`;
    modelDisplay.textContent = `Mode: ${answerName}`;
}

function highlightCurrentSelections() {
    // Remove current-selection class from all selects
    document.querySelectorAll('.settings-select').forEach(select => {
        select.classList.remove('current-selection');
    });

    // Add current-selection class to currently selected options
    if (embeddingModelSelect.value === settings.embeddingModel) {
        embeddingModelSelect.classList.add('current-selection');
    }
    if (answerModelSelect.value === settings.answerModel) {
        answerModelSelect.classList.add('current-selection');
    }
    if (settings.answerModel === 'llm' && ollamaModelSelect.value === settings.ollamaModel) {
        ollamaModelSelect.classList.add('current-selection');
    }
}

// ===== SETTINGS SELECTORS =====
embeddingModelSelect.addEventListener("change", (e) => {
    const oldValue = settings.embeddingModel;
    settings.embeddingModel = e.target.value;
    saveSettings();
    highlightCurrentSelections();
    showToast("Embedding model updated successfully!");
});

answerModelSelect.addEventListener("change", (e) => {
    settings.answerModel = e.target.value;
    saveSettings();
    updateModelDescriptions();
    updateModelDisplay();
    highlightCurrentSelections();
    showToast("Answer mode updated successfully!");
});

ollamaModelSelect.addEventListener("change", (e) => {
    settings.ollamaModel = e.target.value;
    saveSettings();
    updateModelDisplay();
    highlightCurrentSelections();
    showToast("Ollama model updated successfully!");
});

// ===== SETTINGS MODAL =====
settingsBtn.addEventListener("click", () => {
    settingsModal.classList.add("active");
    highlightCurrentSelections();
});

settingsClose.addEventListener("click", () => {
    settingsModal.classList.remove("active");
});

settingsModal.addEventListener("click", (e) => {
    if (e.target === settingsModal) {
        settingsModal.classList.remove("active");
    }
});

// Close modal on Escape key
document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && settingsModal.classList.contains("active")) {
        settingsModal.classList.remove("active");
    }
});
