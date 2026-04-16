# Jarvis AI Assistant

Código personalizado del asistente Jarvis de Pablo Garay.

## Estructura

```
jarvis/
├── README.md
├── scripts/
│   ├── kokoro_tts.py          # Wrapper local de Kokoro TTS
│   ├── kokoro_tts_server.py    # Servidor HTTP para Kokoro (puerto 18800)
│   └── whisper_stt_server.py   # Servidor STT con Whisper (puerto 18801)
├── zulip/
│   └── (configuraciones de Zulip)
└── (más código se añadirá)
```

## Servicios

- **Kokoro TTS**: Servidor HTTP en puerto 18800 (OpenAI-compatible /v1/audio/speech)
- **Whisper STT**: Servidor HTTP en puerto 18801 (transcripción de audio)
- **Zulip**: Servidor de chat en https://zulip.avintair.com

## Uso

Consultar la documentación en cada script.