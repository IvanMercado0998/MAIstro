import { create } from 'zustand'

export const useStore = create((set) => ({
  // Session state
  isSessionActive: false,
  currentSessionId: null,
  currentSheetId: null,
  tempo: 120,
  
  // Audio/Music state
  currentFrequency: 0,
  confidence: 0,
  expectedFrequency: 440,
  centDiff: 0,
  
  // Feedback state
  feedback: null,
  mistakes: [],
  mistakesCount: 0,
  
  // UI state
  showMetronome: true,
  showFeedback: true,
  
  // Actions
  setSessionActive: (active) => set({ isSessionActive: active }),
  setSessionId: (id) => set({ currentSessionId: id }),
  setSheetId: (id) => set({ currentSheetId: id }),
  setTempo: (tempo) => set({ tempo }),
  
  setCurrentFrequency: (freq) => set({ currentFrequency: freq }),
  setConfidence: (conf) => set({ confidence: conf }),
  setExpectedFrequency: (freq) => set({ expectedFrequency: freq }),
  setCentDiff: (diff) => set({ centDiff: diff }),
  
  setFeedback: (fb) => set({ feedback: fb }),
  addMistake: (mistake) => set((state) => ({
    mistakes: [...state.mistakes, mistake],
    mistakesCount: state.mistakesCount + 1,
  })),
  clearMistakes: () => set({ mistakes: [], mistakesCount: 0 }),
  
  setShowMetronome: (show) => set({ showMetronome: show }),
  setShowFeedback: (show) => set({ showFeedback: show }),
}))
