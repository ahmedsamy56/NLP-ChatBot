const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const messages = document.getElementById("messages");
const statusEl = document.getElementById("status");
const chips = document.querySelectorAll(".chip");
const voiceBtn = document.getElementById("voice-btn");
const stopVoiceBtn = document.getElementById("stop-voice-btn");

let mediaRecorder;
let audioChunks = [];
let isRecording = false;

let voices = [];
const loadVoices = () => {
  voices = window.speechSynthesis.getVoices();
};

if ("speechSynthesis" in window) {
  loadVoices();
  if (window.speechSynthesis.onvoiceschanged !== undefined) {
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }
}

const speak = (text) => {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    
    const preferredVoice = voices.find(v => 
      (v.name.includes("Google") || v.name.includes("Natural") || v.name.includes("Premium")) && 
      v.lang.startsWith("en")
    ) || voices.find(v => v.lang.startsWith("en"));

    if (preferredVoice) {
      utterance.voice = preferredVoice;
    }

    utterance.lang = "en-US";
    utterance.rate = 0.95;
    utterance.pitch = 1.0;

    utterance.onstart = () => {
      stopVoiceBtn.style.display = "flex";
    };

    utterance.onend = () => {
      stopVoiceBtn.style.display = "none";
    };

    utterance.onerror = () => {
      stopVoiceBtn.style.display = "none";
    };
    
    window.speechSynthesis.speak(utterance);
  }
};

stopVoiceBtn.addEventListener("click", () => {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    stopVoiceBtn.style.display = "none";
  }
});

const addMessage = (text, who, score = null) => {
  const messageContainer = document.createElement("div");
  messageContainer.className = `message ${who}`;
  
  const textEl = document.createElement("div");
  textEl.textContent = text;
  messageContainer.appendChild(textEl);

  if (score !== null) {
    const scoreEl = document.createElement("div");
    scoreEl.className = "confidence";
    scoreEl.textContent = `Confidence: ${(score * 100).toFixed(1)}%`;
    messageContainer.appendChild(scoreEl);
  }

  messages.appendChild(messageContainer);
  messages.scrollTop = messages.scrollHeight;
};

const setStatus = (text) => {
  statusEl.textContent = text || "";
};

const sendMessage = async (text) => {
  const trimmed = text.trim();
  if (!trimmed) {
    return;
  }

  addMessage(trimmed, "user");
  setStatus("Thinking...");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: trimmed }),
    });

    if (!response.ok) {
      const errorBody = await response.json();
      throw new Error(errorBody.detail || "Request failed");
    }

    const data = await response.json();
    addMessage(data.reply, "bot", data.score);
    speak(data.reply);
  } catch (error) {
    addMessage("Something went wrong. Please try again.", "bot");
    console.error(error);
  } finally {
    setStatus("");
  }
};

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value;
  input.value = "";
  sendMessage(text);
});

chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    sendMessage(chip.dataset.text || chip.textContent);
  });
});

// Voice Recording Logic
voiceBtn.addEventListener("click", async () => {
  if (!isRecording) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = [];

      mediaRecorder.ondataavailable = (event) => {
        audioChunks.push(event.data);
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunks, { type: "audio/wav" });
        await sendVoiceMessage(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      isRecording = true;
      voiceBtn.classList.add("recording");
      setStatus("Recording... Click again to stop.");
    } catch (err) {
      console.error("Error accessing microphone:", err);
      alert("Please allow microphone access to use voice chat.");
    }
  } else {
    mediaRecorder.stop();
    isRecording = false;
    voiceBtn.classList.remove("recording");
    setStatus("");
  }
});

const sendVoiceMessage = async (blob) => {
  const formData = new FormData();
  formData.append("audio", blob, "recording.wav");

  setStatus("Transcribing voice...");

  try {
    const response = await fetch("/voice-chat", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) throw new Error("Voice chat failed");

    const data = await response.json();
    
    addMessage(data.transcription, "user");
    
    addMessage(data.reply, "bot", data.score);
    
    speak(data.reply);
  } catch (error) {
    addMessage("Voice processing failed. Please try again.", "bot");
    console.error(error);
  } finally {
    setStatus("");
  }
};
