import { ref, computed } from 'vue'

export function useAnimation(totalLayers) {
  const currentLayer = ref(totalLayers.value)
  const isPlaying = ref(false)
  const speed = ref(1000)
  let intervalId = null

  function play() {
    if (isPlaying.value) return
    isPlaying.value = true
    currentLayer.value = 0
    intervalId = setInterval(() => {
      if (currentLayer.value < totalLayers.value) {
        currentLayer.value++
      } else {
        pause()
      }
    }, speed.value)
  }

  function pause() {
    isPlaying.value = false
    if (intervalId) {
      clearInterval(intervalId)
      intervalId = null
    }
  }

  function reset() {
    pause()
    currentLayer.value = totalLayers.value
  }

  function setLayer(layer) {
    currentLayer.value = layer
  }

  function cleanup() {
    pause()
  }

  return { currentLayer, isPlaying, speed, play, pause, reset, setLayer, cleanup }
}
