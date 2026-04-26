# 🧠 Ollama Setup Guide (Local LLM Integration)

This project supports local Large Language Models (LLMs) using Ollama.

---

## 📦 What is Ollama?

Ollama lets you run LLMs locally on your machine without cloud APIs.

---

## ⚙️ Installation

Download and install Ollama:

👉 https://ollama.com

---

## 🚀 Start Ollama Server

Open a terminal and run:

```bash
ollama serve
```

This starts the local server at:

```
http://localhost:11434
```

⚠️ Keep this terminal running.

---

## 📥 Download a Model

Recommended models:

### Lightweight (fast)

```bash
ollama pull phi3
```

### Better quality (slower)

```bash
ollama pull mistral
```

---

## ▶️ Test the Model

Run:

```bash
ollama run phi3
```

Then type:

```
hello
```

If it responds → setup is working ✅

---

## 🔌 API Endpoint Used in Project

Backend connects to:

```
POST http://localhost:11434/api/generate
```

Example request:

```json
{
  "model": "phi3",
  "prompt": "Explain this document",
  "stream": false
}
```

---

## ⚠️ Troubleshooting

### ❌ Ollama not responding

Run:

```bash
ollama serve
```

---

### ❌ Model not found

Run:

```bash
ollama pull phi3
```

---

### ❌ Slow performance

Use:

```
phi3
```

instead of:

```
mistral
```

---

## ✅ Final Setup Checklist

* [ ] Ollama installed
* [ ] Server running
* [ ] Model downloaded
* [ ] Backend connected

---

## 🧠 Notes

* All models run locally (no API keys required)
* Performance depends on your system
* Recommended for development and demos

---
