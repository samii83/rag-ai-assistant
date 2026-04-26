const API_URL = "http://localhost:8000";

// DOM Elements
const fileInput = document.getElementById("fileInput");
const uploadBtnNav = document.getElementById("uploadBtnNav");
const fileNameDisplay = document.getElementById("fileNameDisplay");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const chatContainer = document.getElementById("chatContainer");
const toast = document.getElementById("toast");

// State
let documentUploaded = false;
let isUploading = false;
let isQuerying = false;
let chatMessages = [];

// ===== INITIALIZATION =====
function init() {
    loadChatHistory();
    loadUploadState();
    loadSettings();
    renderChat();
    updateInputPlaceholder();
    checkOllamaStatus();
}

async function checkOllamaStatus() {
    const dot = document.getElementById("ollamaStatusDot");
    const statusDiv = document.getElementById("ollamaStatus");
    try {
        const response = await fetch(`${API_URL}/ollama-status`);
        const data = await response.json();
        if (response.ok && data.available) {
            dot.classList.add("connected");
            statusDiv.title = "Ollama connected";
        } else {
            dot.classList.remove("connected");
            statusDiv.title = "Ollama connection failed";
        }
    } catch (error) {
        dot.classList.remove("connected");
        statusDiv.title = "Ollama not available";
    }
}

function updateInputPlaceholder() {
    if (!documentUploaded) {
        messageInput.placeholder = "Upload a PDF to start asking questions...";
    } else {
        messageInput.placeholder = "Ask a question about your PDF...";
    }
}

// ===== STORAGE MANAGEMENT =====
function saveChatHistory() {
    localStorage.setItem("chatMessages", JSON.stringify(chatMessages));
}

function loadChatHistory() {
    const saved = localStorage.getItem("chatMessages");
    chatMessages = saved ? JSON.parse(saved) : [];
    // If we have chat messages, a document was uploaded
    if (chatMessages.length > 0) {
        documentUploaded = true;
    }
}

function saveUploadState(fileName) {
    localStorage.setItem("uploadedFileName", fileName);
    localStorage.setItem("documentUploaded", "true");
}

function loadUploadState() {
    const saved = localStorage.getItem("documentUploaded");
    const fileName = localStorage.getItem("uploadedFileName");
    if (saved === "true" && fileName) {
        documentUploaded = true;
        fileNameDisplay.textContent = `✓ ${fileName}`;
        fileNameDisplay.classList.add("active");
    }
}

function clearUploadState() {
    localStorage.removeItem("uploadedFileName");
    localStorage.removeItem("documentUploaded");
    documentUploaded = false;
    fileNameDisplay.textContent = "No PDF loaded";
    fileNameDisplay.classList.remove("active");
}

function clearChatHistory() {
    chatMessages = [];
    saveChatHistory();
}

// ===== TOAST NOTIFICATIONS =====
function showToast(message, type = "success", duration = 3000) {
    toast.textContent = message;
    toast.className = `toast ${type}`;

    // Force reflow
    toast.offsetHeight;

    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, duration);
}

// ===== FILE UPLOAD =====
uploadBtnNav.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", handleFileUpload);

async function handleFileUpload() {
    if (isUploading) return;

    const file = fileInput.files[0];
    if (!file) return;

    // Validate file type
    if (!file.name.endsWith(".pdf")) {
        addSystemMessage("❌ Invalid file type. Please select a PDF file.");
        fileInput.value = "";
        return;
    }

    // Validate file size (max 50MB)
    const maxSize = 50 * 1024 * 1024; // 50MB
    if (file.size > maxSize) {
        addSystemMessage(`❌ File too large. Maximum size is 50MB. Your file is ${(file.size / 1024 / 1024).toFixed(1)}MB.`);
        fileInput.value = "";
        return;
    }

    isUploading = true;
    messageInput.disabled = true;
    uploadBtnNav.disabled = true;
    uploadBtnNav.classList.add("loading");
    fileNameDisplay.textContent = `⏳ Processing...`;
    fileNameDisplay.classList.add("loading");

    try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch(`${API_URL}/upload`, {
            method: "POST",
            body: formData,
        });
        const data = await response.json();

        if (response.ok) {
            documentUploaded = true;
            fileNameDisplay.textContent = `✓ ${file.name}`;
            fileNameDisplay.classList.remove("loading");
            fileNameDisplay.classList.add("active");

            // Save upload state
            saveUploadState(file.name);

            // Clear chat and reset for new document
            clearChatHistory();
            renderChat();

            // Enable message input
            messageInput.disabled = false;
            sendBtn.disabled = false;
            updateInputPlaceholder();

            // Show success message
            addSystemMessage(`✅ Successfully loaded "${file.name}". Ready to answer your questions!`);
            messageInput.focus();
        } else {
            // Upload failed
            documentUploaded = false;
            fileInput.value = "";
            fileNameDisplay.textContent = "No PDF loaded";
            fileNameDisplay.classList.remove("loading", "active");
            clearUploadState();
            const errorMsg = data.detail || "Unknown error occurred";
            addSystemMessage(`❌ Upload failed: ${errorMsg}`);
        }
    } catch (error) {
        console.error("Upload error:", error);
        documentUploaded = false;
        fileInput.value = "";
        fileNameDisplay.textContent = "No PDF loaded";
        fileNameDisplay.classList.remove("loading", "active");
        clearUploadState();
        addSystemMessage("❌ Connection error. Is the backend server running on http://localhost:8000?");
    } finally {
        isUploading = false;
        uploadBtnNav.disabled = false;
        uploadBtnNav.classList.remove("loading");
    }
}

// ===== MESSAGE HANDLING =====
function addSystemMessage(text) {
    chatMessages.push({ text, type: "system", timestamp: Date.now() });
    saveChatHistory();
    renderChat();
}

function addMessage(text, type) {
    chatMessages.push({ text, type, timestamp: Date.now() });
    saveChatHistory();
    renderChat();
    scrollToBottom();
}

function renderChat() {
    // Clear container
    chatContainer.innerHTML = "";

    // Show empty state if no messages and no document loaded
    if (chatMessages.length === 0 && !documentUploaded) {
        chatContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">💬</div>
                <div class="empty-state-text">Upload a PDF and start asking questions</div>
            </div>
        `;
        return;
    }

    // Render messages
    chatMessages.forEach((msg) => {
        const messageDiv = document.createElement("div");
        messageDiv.className = `message ${msg.type}`;

        // Center system messages
        if (msg.type === "system") {
            messageDiv.style.justifyContent = "center";
        }

        const contentDiv = document.createElement("div");
        contentDiv.className = "message-content";

        // Show typing indicator for loading messages
        if (msg.loading) {
            contentDiv.classList.add("loading");
            contentDiv.innerHTML = `
                <div style="font-size: 14px; color: #a0a0b0; display: flex; align-items: center; gap: 8px;">
                    <span>Thinking</span>
                    <div class="typing-indicator">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                </div>
            `;
        } else {
            contentDiv.textContent = msg.text;

            // Show model info for assistant messages
            if (msg.modelInfo && msg.type === "assistant") {
                const modelBadge = document.createElement("div");
                modelBadge.className = "message-model-info";
                modelBadge.textContent = msg.modelInfo;
                contentDiv.appendChild(modelBadge);
            }
        }

        messageDiv.appendChild(contentDiv);
        chatContainer.appendChild(messageDiv);
    });

    scrollToBottom();
}

function scrollToBottom() {
    setTimeout(() => {
        chatContainer.scrollTo({
            top: chatContainer.scrollHeight,
            behavior: 'smooth'
        });
    }, 0);
}

// ===== QUERY HANDLING =====
sendBtn.addEventListener("click", handleSend);

messageInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleSend();
    }
});

async function handleSend() {
    if (isQuerying) return;

    const query = messageInput.value.trim();
    if (!query) return;

    if (!documentUploaded) {
        addSystemMessage("📄 Please upload a PDF first before asking questions.");
        return;
    }

    // Add user message immediately (optimistic update)
    addMessage(query, "user");
    messageInput.value = "";
    messageInput.style.height = "auto";

    // Disable input during query
    sendBtn.disabled = true;
    messageInput.disabled = true;
    messageInput.placeholder = "Thinking...";
    isQuerying = true;

    // Add loading message with typing indicator
    chatMessages.push({
        text: "",
        type: "assistant",
        loading: true,
        timestamp: Date.now()
    });
    renderChat();

    try {
        const url = new URL(`${API_URL}/query`);
        url.searchParams.append('q', query);
        const mode = settings.answerModel === 'llm' ? 'ollama' : (settings.answerModel || 'retrieval');
        url.searchParams.append('mode', mode);
        if (mode === 'ollama') {
            url.searchParams.append('model', settings.ollamaModel || 'phi3');
        }

        const response = await fetch(url.toString());
        const data = await response.json();

        if (response.ok && data.answer) {
            const answeredBy = mode === 'ollama' ? `Ollama (${settings.ollamaModel || 'phi3'})` : 'Retrieval';

            // Replace loading message with actual response
            chatMessages[chatMessages.length - 1] = {
                text: data.answer,
                type: "assistant",
                modelInfo: `Answered by: ${answeredBy}`,
                timestamp: Date.now(),
            };
        } else {
            // Show error as assistant message
            const errorMsg = data.detail || "Failed to get response. Please try again.";
            chatMessages[chatMessages.length - 1] = {
                text: `❌ ${errorMsg}`,
                type: "assistant",
                timestamp: Date.now(),
            };
        }
    } catch (error) {
        console.error("Query error:", error);
        chatMessages[chatMessages.length - 1] = {
            text: "❌ Connection error. Is the backend server running on http://localhost:8000?",
            type: "assistant",
            timestamp: Date.now(),
        };
    } finally {
        // Always cleanup state and re-enable input
        isQuerying = false;
        saveChatHistory();
        renderChat();
        sendBtn.disabled = false;
        messageInput.disabled = false;
        updateInputPlaceholder();
        messageInput.focus();
    }
}

// ===== AUTO-EXPAND TEXTAREA =====
messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";
    messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + "px";
});

// ===== INIT =====
window.addEventListener("load", init);
