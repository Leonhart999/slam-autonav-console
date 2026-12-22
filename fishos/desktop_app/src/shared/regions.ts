import type { MapFrame } from './mapping'

export type Point = [number, number]
export type ParkingPose = { x: number; y: number; yaw: number }
export interface Region {
  id: string
  name: string
  polygon: Point[]
  target: ParkingPose | null
  kind?: 'work' | 'keepout' | 'speed'
  speedPercent?: number
}
export interface MapEntry {
  path: string
  name: string
  modified: number
}
export interface RegionDocument {
  path: string
  regionsPath: string
  mapRevision: string
  revision: string
  mapSignature: string
  frame: MapFrame
  regions: Region[]
  issues: string[]
}
export type RegionSave = Pick<RegionDocument, 'path' | 'mapRevision' | 'revision' | 'regions'>
export type RegionMode = 'pan' | 'draw' | 'edit' | 'target'
