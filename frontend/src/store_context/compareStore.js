import { create } from 'zustand'
import { persist } from 'zustand/middleware'

const useCompareStore = create(
  persist(
    (set, get) => ({
      // State
      selectedColleges: [],
      isComparing: false,
      comparisonData: null,

      // Actions
      addToCompare: (college) => {
        const { selectedColleges } = get()
        
        // Check if already added
        if (selectedColleges.find(c => c.id === college.id)) {
          return { success: false, message: 'College already added to comparison' }
        }
        
        // Check maximum limit
        if (selectedColleges.length >= 4) {
          return { success: false, message: 'Maximum 4 colleges can be compared' }
        }
        
        set({
          selectedColleges: [...selectedColleges, college]
        })
        
        return { success: true, message: 'College added to comparison' }
      },

      removeFromCompare: (collegeId) => {
        set((state) => ({
          selectedColleges: state.selectedColleges.filter(c => c.id !== collegeId)
        }))
      },

      clearComparison: () => {
        set({
          selectedColleges: [],
          comparisonData: null,
          isComparing: false
        })
      },

      setComparisonData: (data) => {
        set({
          comparisonData: data,
          isComparing: true
        })
      },

      setComparing: (comparing) => {
        set({ isComparing: comparing })
      },

      // Helper functions
      isCollegeSelected: (collegeId) => {
        const { selectedColleges } = get()
        return selectedColleges.some(c => c.id === collegeId)
      },

      getSelectedCount: () => {
        const { selectedColleges } = get()
        return selectedColleges.length
      },

      canAddMore: () => {
        const { selectedColleges } = get()
        return selectedColleges.length < 4
      },

      canCompare: () => {
        const { selectedColleges } = get()
        return selectedColleges.length >= 2
      }
    }),
    {
      name: 'compare-storage',
      partialize: (state) => ({
        selectedColleges: state.selectedColleges
      })
    }
  )
)

export default useCompareStore