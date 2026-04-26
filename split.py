import re
import os

with open('temp_all.js', 'r', encoding='utf-8') as f:
    js = f.read()

settings_js = """// Settings State
let settings = {
    embeddingModel: "all-MiniLM-L6-v2",
    answerModel: "llm",
    ollamaModel: "phi3"
};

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
}
"""

app_js = re.sub(r'// Settings State\s+let settings = \{.*?\};\s*', '', js, flags=re.DOTALL)
app_js = re.sub(r'function saveSettings\(\) \{.*?\}\s*', '', app_js, flags=re.DOTALL)
app_js = re.sub(r'function loadSettings\(\) \{.*?\n    \}\n\}\s*', '', app_js, flags=re.DOTALL)

with open('settings.js', 'w', encoding='utf-8') as f:
    f.write(settings_js)

with open('app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)

os.remove('temp_all.js')
