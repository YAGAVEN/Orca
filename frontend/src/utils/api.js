export const processConsultationAudio = async (audioBlobOrFile, patientId = '') => {
  const formData = new FormData()
  // Ensure the audio is sent as 'audio_file'
  if (audioBlobOrFile instanceof Blob && !audioBlobOrFile.name) {
    formData.append('audio_file', audioBlobOrFile, 'consultation_audio.webm')
  } else {
    formData.append('audio_file', audioBlobOrFile)
  }
  
  if (patientId) {
    formData.append('patient_id', patientId)
  }

  const response = await fetch('/process-consultation', {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Failed to process consultation audio')
  }

  return response.json()
}

export const generateStructuredPrescription = async (text, patientId = '') => {
  const payload = {
    text,
    patient_id: patientId || undefined,
  }

  const response = await fetch('/text-to-structured', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Failed to generate structured prescription')
  }

  return response.json()
}

export const downloadPrescriptionPdf = async (prescriptionData, patientId = '') => {
  const payload = {
    prescription: prescriptionData,
    patient_id: patientId || undefined,
  }

  const response = await fetch('/text-to-structured/pdf', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Failed to generate PDF')
  }

  const blob = await response.blob()
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `prescription_${patientId || 'generated'}.pdf`
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}
