import React, { useState, useEffect, useRef } from 'react'
import * as Tone from 'tone'
import { useStore } from '../store'

export default function Metronome() {
  const { isSessionActive, tempo, setTempo } = useStore()
  const [isPlaying, setIsPlaying] = useState(false)
  const synthRef = useRef(null)
  const oscillatorRef = useRef(null)

  useEffect(() => {
    // Initialize Tone.js synth
    synthRef.current = new Tone.Synth({
      oscillator: { type: 'triangle' },
      envelope: { attack: 0.005, decay: 0.1, sustain: 0, release: 0.1 },
    }).toDestination()
  }, [])

  const playClick = () => {
    if (synthRef.current) {
      synthRef.current.triggerAttackRelease('C4', '0.1')
    }
  }

  const startMetronome = async () => {
    await Tone.start()
    setIsPlaying(true)

    const beatInterval = (60 / tempo) * 1000 // milliseconds
    
    const metronomeLoop = setInterval(() => {
      playClick()
    }, beatInterval)

    return () => clearInterval(metronomeLoop)
  }

  const stopMetronome = () => {
    setIsPlaying(false)
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h2 className="text-lg font-bold mb-4 text-gray-900">🎼 Metronome</h2>
      
      <div className="space-y-4">
        {/* Tempo Display */}
        <div className="text-center">
          <p className="text-sm text-gray-600">Tempo (BPM)</p>
          <p className="text-4xl font-bold text-primary">{tempo}</p>
        </div>

        {/* Tempo Control */}
        <div>
          <input
            type="range"
            min="40"
            max="200"
            value={tempo}
            onChange={(e) => setTempo(parseInt(e.target.value))}
            disabled={isPlaying}
            className="w-full"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>40</span>
            <span>120</span>
            <span>200</span>
          </div>
        </div>

        {/* Play Button */}
        <button
          onClick={isPlaying ? stopMetronome : startMetronome}
          disabled={!isSessionActive}
          className={`w-full py-3 rounded-lg font-bold text-white transition ${
            isPlaying
              ? 'bg-red-500 hover:bg-red-600'
              : 'bg-green-500 hover:bg-green-600 disabled:bg-gray-300'
          }`}
        >
          {isPlaying ? '⏸️ Stop' : '▶️ Start'}
        </button>

        {/* Visual Feedback */}
        {isPlaying && (
          <div className="flex justify-center gap-1">
            <div className="w-3 h-3 bg-primary rounded-full animate-pulse"></div>
            <div className="w-3 h-3 bg-gray-300 rounded-full"></div>
            <div className="w-3 h-3 bg-gray-300 rounded-full"></div>
            <div className="w-3 h-3 bg-gray-300 rounded-full"></div>
          </div>
        )}
      </div>
    </div>
  )
}
