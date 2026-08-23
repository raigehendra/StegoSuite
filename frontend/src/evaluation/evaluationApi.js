import API_BASE_URL from "../config";
const BASE_URL = API_BASE_URL;

async function parseResponse(response) {
  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detail = data?.detail || "Evaluation failed.";
    throw new Error(detail);
  }

  return data;
}

export async function evaluateImage(originalFile, stegoFile) {
  const formData = new FormData();
  formData.append("original_image", originalFile);
  formData.append("stego_image", stegoFile);

  const response = await fetch(`${BASE_URL}/evaluate/image`, {
    method: "POST",
    body: formData,
  });

  return parseResponse(response);
}

export async function evaluateImageComparison(originalFile, dwtStegoFile, message) {
  const formData = new FormData();
  formData.append("original_image", originalFile);
  formData.append("dwt_stego_image", dwtStegoFile);
  formData.append("message", message);

  const response = await fetch(`${BASE_URL}/evaluate/image/compare`, {
    method: "POST",
    body: formData,
  });

  return parseResponse(response);
}

export async function evaluateAudio(originalFile, stegoFile) {
  const formData = new FormData();
  formData.append("original_audio", originalFile);
  formData.append("stego_audio", stegoFile);

  const response = await fetch(`${BASE_URL}/evaluate/audio`, {
    method: "POST",
    body: formData,
  });

  return parseResponse(response);
}

export async function evaluateMessage(originalMessage, extractedMessage) {
  const response = await fetch(`${BASE_URL}/evaluate/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      original_message: originalMessage,
      extracted_message: extractedMessage,
    }),
  });

  return parseResponse(response);
}
