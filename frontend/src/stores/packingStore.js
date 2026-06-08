import { defineStore } from 'pinia'
import api from '../api/client'

export const usePackingStore = defineStore('packing', {
  state: () => ({
    products: [],
    boxTypes: [],
    palletSpecs: [],
    selectedItems: [],
    packingSolutions: null,
    selectedSolutionIndex: 0,
    palletizationResult: null,
    loading: false,
    error: null,
  }),

  getters: {
    selectedSolution(state) {
      if (!state.packingSolutions || !state.packingSolutions.length) return null
      return state.packingSolutions[state.selectedSolutionIndex]
    },
  },

  actions: {
    async fetchProducts() {
      const { data } = await api.get('/products')
      this.products = data
    },

    async fetchBoxTypes() {
      const { data } = await api.get('/box-types')
      this.boxTypes = data
    },

    async fetchPalletSpecs() {
      const { data } = await api.get('/pallet-specs')
      this.palletSpecs = data
    },

    async runPacking(items, boxIds, optimizeFor) {
      this.loading = true
      this.error = null
      try {
        const { data } = await api.post('/pack', {
          items,
          available_box_ids: boxIds.length ? boxIds : null,
          optimize_for: optimizeFor,
        })
        this.packingSolutions = data.solutions
        this.selectedSolutionIndex = 0
        this.palletizationResult = null
      } catch (e) {
        this.error = e.response?.data?.detail || 'Packing failed'
      } finally {
        this.loading = false
      }
    },

    async runPalletization(palletSpecId) {
      if (!this.selectedSolution) return
      this.loading = true
      this.error = null
      try {
        const boxes = this.selectedSolution.boxes.map(b => ({
          length: b.box_dimensions[0],
          width: b.box_dimensions[1],
          height: b.box_dimensions[2],
          weight: b.total_weight,
        }))
        const { data } = await api.post('/palletize', {
          boxes,
          pallet_spec_id: palletSpecId,
        })
        this.palletizationResult = data
      } catch (e) {
        this.error = e.response?.data?.detail || 'Palletization failed'
      } finally {
        this.loading = false
      }
    },

    selectSolution(index) {
      this.selectedSolutionIndex = index
      this.palletizationResult = null
    },
  },
})
