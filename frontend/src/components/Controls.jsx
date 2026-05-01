import React, { useRef } from 'react'
import { useStore } from '../store'
import { uploadSheet } from '../api/client'

export default function Controls({ onStart, onEnd, isActive, isLoading }) {
  const fileInputRef = useRef(null)
  const { setSheetId } = useStore()

  const handleUploadSheet = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    try {
      const response = await uploadSheet(file)
      setSheetId(response.sheet_id)
      alert(`Sheet uploaded! Difficulty: ${(response.difficulty_score * 100).toFixed(0)}%`)
    } catch (err) {
      alert('Failed to upload sheet: ' + err.message)
    }
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h2 className="text-xl font-bold mb-4 text-gray-900">Practice Controls</h2>
      
      <div className="flex flex-col gap-3">
        {/* Upload Sheet Button */}
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={isLoading}
          className="px-4 py-2 bg-blue-100 text-blue-700 rounded-lg font-medium hover:bg-blue-200 disabled:opacity-50 transition"
        >
          📄 Upload Sheet Music
        </button>
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*,.png,.jpg,.jpeg"
          onChange={handleUploadSheet}
          className="hidden"
        />

        {/* Start/End Session */}
        {!isActive ? (
          <button
            onClick={onStart}
            disabled={isLoading}
            className="px-4 py-2 bg-green-500 text-white rounded-lg font-medium hover:bg-green-600 disabled:opacity-50 transition"
          >
            ▶️ Start Practice
          </button>
        ) : (
          <button
            onClick={onEnd}
            disabled={isLoading}
            className="px-4 py-2 bg-red-500 text-white rounded-lg font-medium hover:bg-red-600 disabled:opacity-50 transition"
          >
            ⏹️ End Practice
          </button>
        )}

        {/* Settings */}
        <details className="mt-4">
          <summary className="cursor-pointer font-medium text-gray-700 hover:text-gray-900">
            ⚙️ Settings
          </summary>
          <div className="mt-3 space-y-3 pt-3 border-t border-gray-200">
            <label className="flex items-center gap-2">
              <input type="checkbox" defaultChecked className="rounded" />
              <span className="text-sm text-gray-700">Enable Metronome</span>
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" defaultChecked className="rounded" />
              <span className="text-sm text-gray-700">Real-time Feedback</span>
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" className="rounded" />
              <span className="text-sm text-gray-700">Record Session</span>
            </label>
          </div>
        </details>
      </div>
    </div>
  )
}
