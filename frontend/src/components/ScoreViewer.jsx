import React, { useEffect, useRef } from 'react'
import { useStore } from '../store'

export default function ScoreViewer() {
  const canvasRef = useRef(null)
  const { currentSessionId } = useStore()

  useEffect(() => {
    if (!canvasRef.current) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    
    // Set canvas size
    canvas.width = canvas.offsetWidth
    canvas.height = canvas.offsetHeight

    // Draw mock music staff
    const staffTop = 100
    const staffHeight = 60
    const lineCount = 5
    const lineSpacing = staffHeight / (lineCount - 1)

    // Background
    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    // Draw staff lines
    ctx.strokeStyle = '#333333'
    ctx.lineWidth = 1
    for (let i = 0; i < lineCount; i++) {
      const y = staffTop + i * lineSpacing
      ctx.beginPath()
      ctx.moveTo(50, y)
      ctx.lineTo(canvas.width - 50, y)
      ctx.stroke()
    }

    // Draw treble clef (simple approximation)
    ctx.fillStyle = '#333333'
    ctx.font = '48px serif'
    ctx.fillText('𝄞', 80, staffTop + 30)

    // Draw sample notes
    const notePositions = [150, 220, 280, 340, 400]
    ctx.fillStyle = '#000000'
    for (let i = 0; i < notePositions.length; i++) {
      const x = notePositions[i]
      const y = staffTop + 15 + (i % 3) * lineSpacing
      
      // Note head
      ctx.beginPath()
      ctx.ellipse(x, y, 8, 10, 0.3, 0, 2 * Math.PI)
      ctx.fill()
      
      // Note stem
      ctx.strokeStyle = '#000000'
      ctx.lineWidth = 2
      ctx.beginPath()
      ctx.moveTo(x + 8, y - 10)
      ctx.lineTo(x + 8, y - 40)
      ctx.stroke()
    }

    // Draw cursor (if session active)
    if (currentSessionId) {
      ctx.strokeStyle = '#3b82f6'
      ctx.lineWidth = 3
      ctx.beginPath()
      ctx.moveTo(100, staffTop - 20)
      ctx.lineTo(100, staffTop + staffHeight + 20)
      ctx.stroke()
    }

  }, [currentSessionId])

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm flex-1 overflow-hidden">
      <h2 className="text-lg font-bold mb-3 text-gray-900">📋 Score Viewer</h2>
      <div className="w-full h-full bg-white rounded border border-gray-300 overflow-auto">
        <canvas
          ref={canvasRef}
          className="w-full bg-white"
          style={{ minHeight: '300px' }}
        />
      </div>
      <p className="text-xs text-gray-500 mt-2">
        Upload a sheet music image to see recognized notes and difficulty level.
      </p>
    </div>
  )
}
