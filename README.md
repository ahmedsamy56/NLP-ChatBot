# First Aid Chatbot 🚑

An AI-powered First Aid Chatbot that helps users get quick emergency guidance through text and voice interaction.

The system uses:

* **SVC (Support Vector Classifier)** for intent classification.
* **FastAPI** for backend API development.
* **Whisper Large V3 Turbo** for speech-to-text transcription.
* **HTML & CSS** for the user interface.
* **Text-to-Speech (TTS)** for voice responses.

## Features 

* Ask first aid questions using text or voice.
* Convert user speech into text using Whisper AI.
* Predict the correct first aid response using a trained SVC model.
* Respond with both text and generated voice.
* Simple and responsive web interface.

## Technologies Used 

* Python
* FastAPI
* Whisper Large V3 Turbo
* HTML
* CSS
* JavaScript

## How It Works ⚙️

1. The user records or types a first aid question.
2. Whisper converts speech into text.
3. The chatbot processes the input using the trained SVC model.
4. The system selects the best matching response.
5. The chatbot replies with text and voice output.

