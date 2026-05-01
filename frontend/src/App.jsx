import React, { useState, useEffect } from 'react'
import { useStore } from './store'
import Header from './components/Header'
import Controls from './components/Controls'
import ScoreViewer from './components/ScoreViewer'
import Metronome from './components/Metronome'
import FeedbackOverlay from './components/FeedbackOverlay'
import { startSession, endSession } from './api/client'

export default function App() {
  const {
    isSessionActive,
    currentSessionId,
    setSessionActive,
    setSessionId,
    setFeedback,
  } = useStore()

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleStartSession = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await startSession({
        tempo: 120,
        enable_metronome: true,
        enable_feedback: true,
      })
      setSessionId(response.session_id)
      setSessionActive(true)
    } catch (err) {
      setError(err.message)
      console.error('Failed to start session:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleEndSession = async () => {
    setLoading(true)
    try {
      await endSession(currentSessionId)
      setSessionActive(false)
      setSessionId(null)
      setFeedback(null)
    } catch (err) {
      setError(err.message)
      console.error('Failed to end session:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="w-full h-screen flex flex-col bg-gray-50">
      <Header />
      
      <main className="flex-1 flex flex-col md:flex-row gap-4 p-4 overflow-hidden">
        {/* Left panel: Score viewer and controls */}
        <div className="flex-1 flex flex-col gap-4 min-w-0">
          <ScoreViewer />
          <Controls 
            onStart={handleStartSession}
            onEnd={handleEndSession}
            isActive={isSessionActive}
            isLoading={loading}
          />
        </div>

        {/* Right panel: Metronome and feedback */}
        <div className="w-full md:w-80 flex flex-col gap-4">
          <Metronome />
          <FeedbackOverlay />
        </div>
      </main>

      {error && (
        <div className="fixed bottom-4 right-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}
    </div>
  )
}
