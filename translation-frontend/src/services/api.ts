const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:5000'

export type UploadResponse = {
  text: string
}

export type PredictResponse =
  | {
      keypoints: number[][]
      status?: undefined
    }
  | {
      status: 'no_keypoints'
      keypoints?: undefined
    }

async function handleResponse<T>(response: Response): Promise<T> {
  const data = await response.json()
  if (!response.ok) {
    const message = (data && data.error) || response.statusText || 'Unknown error'
    throw new Error(message)
  }
  return data as T
}

export async function uploadAudio(blob: Blob): Promise<UploadResponse> {
  const formData = new FormData()
  formData.append('audio', blob, 'speech.webm')

  const response = await fetch(`${API_BASE_URL}/upload`, {
    method: 'POST',
    body: formData,
  })

  return handleResponse<UploadResponse>(response)
}

export async function predictFrame(imageBase64: string): Promise<PredictResponse> {
  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ image: imageBase64 }),
  })

  return handleResponse<PredictResponse>(response)
}

export async function resetConversation(): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/conversation/reset`, {
    method: 'POST',
  })
  await handleResponse<{ status: string }>(response)
}

export type FallbackMessagePayload = {
  sender: 'voice' | 'signer'
  content: string
}

export async function sendFallbackMessage(payload: FallbackMessagePayload): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/conversation/fallback-message`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
  await handleResponse<{ status: string }>(response)
}
