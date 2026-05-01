import React from 'react'
import { useStore } from '../store'

export default function Header() {
  const { isSessionActive, currentSessionId } = useStore()

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-primary">🎵 MAIstro</h1>
          <p className="text-sm text-gray-600">AI-Powered Music Practice Assistant</p>
        </div>
        
        <div className="flex items-center gap-4">
          {isSessionActive && (
            <div className="px-4 py-2 bg-green-50 border border-green-200 rounded-lg">
              <p className="text-sm font-medium text-green-800">
                Session Active
              </p>
              <p className="text-xs text-green-700 font-mono">
                {currentSessionId?.substring(0, 8)}...
              </p>
            </div>
          )}
          
          <div className="text-right">
            <p className="text-sm text-gray-600">Raspberry Pi 5 Ready</p>
            <p className="text-xs text-gray-500">Real-time audio processing</p>
          </div>
        </div>
      </div>
    </header>
  )
}
