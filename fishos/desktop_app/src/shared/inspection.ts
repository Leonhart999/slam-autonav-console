export interface InspectionPhoto {
  id: string
  name: string
  cycle: number
  index: number
  capturedAt: number | null
  uploadStatus: string
  attempts: number
  error: string
}

export interface InspectionPhotos {
  photos: InspectionPhoto[]
  uploadMode: 'configured' | 'local_only' | 'error'
}
