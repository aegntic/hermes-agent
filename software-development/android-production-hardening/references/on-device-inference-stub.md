# On-Device Inference Stub Pattern (Matching Cloud Schema)

## Purpose

Provide a local inference path that returns identical `LuxeAction` shape as cloud LLM, enabling offline/air-gapped operation and privacy-first mode. Real implementation loads quantized model (TFLite/GGUF/llama.cpp); stub matches schema for UI parity.

## Schema Contract (Must Match Cloud)

```json
{
  "action": "respond|schedule|escalate|log|handoff|decline",
  "confidence": 0.0-1.0,
  "reason": "string",
  "details": {},
  "sovereignty_handoff": {
    "level": "ai|human|full_handoff",
    "reason": "string"
  }
}
```

## Kotlin Implementation

```kotlin
object OnDeviceLuxe {
    private var modelLoaded = false

    fun loadModel() {
        if (!modelLoaded) {
            // Real: load .tflite via Interpreter, or .gguf via LlamaAndroid
            // val interpreter = Interpreter(FileUtil.loadMappedFile(context, "luxe_model.tflite"))
            // val llama = LlamaContext(...).loadModel("luxe_model.gguf")
            modelLoaded = true
        }
    }

    fun infer(inquiry: String): LuxeAction {
        loadModel()
        
        // Real implementation:
        // val prompt = LUXE_PROMPT + "\n\nInquiry: $inquiry\nJSON:"
        // val output = runInference(prompt)
        // return LuxeCore.enforceJson(output) ?: fallbackHandoff(inquiry)
        
        // Stub: same decision logic as cloud LuxeCore.decide()
        val lower = inquiry.lowercase()
        return when {
            "urgent" in lower || "asap" in lower || "last minute" in lower -> LuxeAction(
                "escalate", 0.85, "High urgency detected (on-device) - graceful sovereignty handoff",
                mapOf("suggested" to "human review"),
                mapOf("level" to "human", "reason" to "Urgency threshold crossed")
            )
            "vague" in lower || "maybe" in lower || inquiry.length < 40 -> LuxeAction(
                "respond", 0.65, "Vague inquiry (on-device) - propose clarifying framing",
                mapOf("template" to "Thank you for reaching out. To coordinate effectively, could you share..."),
                mapOf("level" to "ai", "reason" to "Sufficient for initial response")
            )
            "schedule" in lower || "time" in lower || "meet" in lower -> LuxeAction(
                "schedule", 0.92, "Clear scheduling intent (on-device)",
                mapOf("proposed" to listOf("tomorrow 14:00", "friday 11:00")),
                mapOf("level" to "ai", "reason" to "Direct coordination value high")
            )
            "pushy" in lower || "now" in lower || "demand" in lower -> LuxeAction(
                "decline", 0.78, "Tone indicates low professional fit (on-device) - protect calendar sovereignty",
                emptyMap(),
                mapOf("level" to "human", "reason" to "Boundary enforcement")
            )
            else -> LuxeAction(
                "respond", 0.88, "Standard professional inquiry (on-device) - craft elegant reply",
                mapOf("tone" to "calm premium"),
                mapOf("level" to "ai", "reason" to "Low risk, high autonomy")
            )
        }
    }
}
```

## Real Model Integration Options

| Approach | Library | Model Format | Notes |
|----------|---------|--------------|-------|
| TFLite | `org.tensorflow:tensorflow-lite` | `.tflite` | Best for small models (<50MB), GPU delegate available |
| MediaPipe LLM Inference | `com.google.mediapipe:tasks-genai` | `.task` | Built-in tokenizer, optimized for mobile |
| llama.cpp Android | `com.github.ggml-org:llama-android` | `.gguf` | Full LLM, 2B-7B params, slower but flexible |
| ONNX Runtime | `com.microsoft.onnxruntime:onnxruntime-android` | `.onnx` | Cross-platform, good for exported PyTorch models |

## UI Toggle

```kotlin
// In LuxeThresholdApp
var useOnDevice by remember { mutableStateOf(false) }

// TopAppBar action
TextButton(onClick = { useOnDevice = !useOnDevice }) {
    Text(if (useOnDevice) "On-Device" else "Cloud", color = pearl)
}

// Processing
val action = LuxeCore.decide(inquiry.text, useOnDevice)
val logEntry = "Inquiry ${inq.id}: ${action.action} (conf=${action.confidence}) ${if (useOnDevice) "(on-device)" else ""}"
```

## Verification

- [ ] `useOnDevice = true` → same `LuxeAction` shape as `false`
- [ ] JSON schema validation passes for both paths
- [ ] Sovereignty handoff triggers correctly on both paths
- [ ] Log shows "(on-device)" suffix for traceability
- [ ] No crash on first load (model loading async in real impl)