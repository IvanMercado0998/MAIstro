import React, { useEffect } from 'react'
import { useStore } from '../store'

export default function FeedbackOverlay() {
  const {
    isSessionActive,
    currentFrequency,
    confidence,
    expectedFrequency,
    centDiff,
    mistakes,
    mistakesCount,
  } = useStore()

  // Determine feedback color based on cent difference
  const getStatusColor = () => {
    const absDiff = Math.abs(centDiff)
    if (absDiff < 20) return 'text-green-600'
    if (absDiff < 50) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getStatusBg = () => {
    const absDiff = Math.abs(centDiff)
    if (absDiff < 20) return 'bg-green-50 border-green-200'
    if (absDiff < 50) return 'bg-yellow-50 border-yellow-200'
    return 'bg-red-50 border-red-200'
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h2 className="text-lg font-bold mb-4 text-gray-900">🎯 Real-time Feedback</h2>
      
      {!isSessionActive ? (
        <div className="text-center text-gray-500 py-8">
          <p>Start a practice session to see feedback</p>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Frequency Display */}
          <div className={`rounded-lg border p-4 ${getStatusBg()}`}>
            <p className="text-sm text-gray-600 mb-1">Current Frequency</p>
            <p className={`text-3xl font-bold ${getStatusColor()}`}>
              {currentFrequency.toFixed(1)} Hz
            </p>
            <p className="text-xs text-gray-600 mt-2">
              Expected: {expectedFrequency.toFixed(1)} Hz
            </p>
          </div>

          {/* Cent Difference */}
          <div>
            <p className="text-sm text-gray-600 mb-2">Pitch Accuracy</p>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="h-2 bg-primary rounded-full transition-all"
                  style={{
                    width: `${Math.max(0, 100 - Math.abs(centDiff) * 2)}%`,
                  }}
                />
              </div>
              <span className={`text-sm font-bold ${getStatusColor()}`}>
                {centDiff > 0 ? '+' : ''}{centDiff.toFixed(0)}¢
              </span>
            </div>
          </div>

          {/* Confidence */}
          <div>
            <p className="text-sm text-gray-600 mb-2">Confidence</p>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="h-2 bg-primary rounded-full transition-all"
                  style={{ width: `${confidence * 100}%` }}
                />
              </div>
              <span className="text-sm font-bold text-gray-700">
                {(confidence * 100).toFixed(0)}%
              </span>
            </div>
          </div>

          {/* Mistakes Count */}
          <div className="pt-2 border-t border-gray-200">
            <p className="text-sm text-gray-600 mb-2">Mistakes Detected</p>
            <p className="text-2xl font-bold text-red-600">{mistakesCount}</p>
          </div>

          {/* Recent Mistakes */}
          {mistakes.length > 0 && (
            <div className="pt-2 border-t border-gray-200">
              <p className="text-sm text-gray-600 mb-2">Recent Issues</p>
              <div className="space-y-1 max-h-32 overflow-y-auto">
                {mistakes.slice(-3).map((mistake, i) => (
                  <div key={i} className="text-xs bg-red-50 p-2 rounded text-red-700">
                    Note {mistake.note_index}: {mistake.message}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
