export type TMKeypoint = {
  part: string
  position: { x: number; y: number }
  score: number
}

export type TMPose = {
  keypoints: TMKeypoint[]
}

export type TMPrediction = {
  className: string
  probability: number
}

export interface TMPoseModel {
  estimatePose(
    input: HTMLVideoElement | HTMLCanvasElement
  ): Promise<{ pose: TMPose | null; posenetOutput: unknown }>

  predict(posenetOutput: unknown): Promise<TMPrediction[]>

  getTotalClasses(): number
}

export type TMPoseModule = {
  load(modelUrl: string, metadataUrl: string): Promise<TMPoseModel>
}

declare global {
  interface Window {
    tmPose?: TMPoseModule
  }
}

export {}
