import { onMounted, onBeforeUnmount, ref, shallowRef } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

export function useThreeScene(containerRef) {
  const scene = shallowRef(null)
  const camera = shallowRef(null)
  const renderer = shallowRef(null)
  const controls = shallowRef(null)
  let animationId = null
  let resizeObserver = null

  function init() {
    const container = containerRef.value
    if (!container) return

    const width = container.clientWidth
    const height = container.clientHeight || 400

    scene.value = new THREE.Scene()
    scene.value.background = new THREE.Color(0xf0f0f0)

    camera.value = new THREE.PerspectiveCamera(45, width / height, 1, 10000)
    camera.value.position.set(800, 600, 800)

    renderer.value = new THREE.WebGLRenderer({ antialias: true })
    renderer.value.setSize(width, height)
    renderer.value.setPixelRatio(window.devicePixelRatio)
    container.appendChild(renderer.value.domElement)

    controls.value = new OrbitControls(camera.value, renderer.value.domElement)
    controls.value.enableDamping = true
    controls.value.dampingFactor = 0.1

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
    scene.value.add(ambientLight)

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8)
    dirLight.position.set(500, 800, 500)
    scene.value.add(dirLight)

    const gridHelper = new THREE.GridHelper(2000, 20, 0xcccccc, 0xe0e0e0)
    scene.value.add(gridHelper)

    resizeObserver = new ResizeObserver(() => {
      const w = container.clientWidth
      const h = container.clientHeight || 400
      camera.value.aspect = w / h
      camera.value.updateProjectionMatrix()
      renderer.value.setSize(w, h)
    })
    resizeObserver.observe(container)

    animate()
  }

  function animate() {
    animationId = requestAnimationFrame(animate)
    controls.value?.update()
    renderer.value?.render(scene.value, camera.value)
  }

  function addBox(position, dimensions, color, opacity = 0.85) {
    const [x, y, z] = position
    const [l, w, h] = dimensions

    const geometry = new THREE.BoxGeometry(l, h, w)
    const material = new THREE.MeshPhongMaterial({
      color: new THREE.Color(color),
      transparent: true,
      opacity,
    })
    const mesh = new THREE.Mesh(geometry, material)
    mesh.position.set(x + l / 2, z + h / 2, y + w / 2)
    scene.value.add(mesh)

    const edges = new THREE.EdgesGeometry(geometry)
    const lineMaterial = new THREE.LineBasicMaterial({ color: 0x333333, linewidth: 1 })
    const wireframe = new THREE.LineSegments(edges, lineMaterial)
    wireframe.position.copy(mesh.position)
    scene.value.add(wireframe)

    return mesh
  }

  function addWireframeBox(position, dimensions, color = 0x333333) {
    const [x, y, z] = position
    const [l, w, h] = dimensions

    const geometry = new THREE.BoxGeometry(l, h, w)
    const edges = new THREE.EdgesGeometry(geometry)
    const material = new THREE.LineBasicMaterial({ color, linewidth: 2 })
    const wireframe = new THREE.LineSegments(edges, material)
    wireframe.position.set(x + l / 2, z + h / 2, y + w / 2)
    scene.value.add(wireframe)
    return wireframe
  }

  function clearScene() {
    if (!scene.value) return
    const toRemove = []
    scene.value.traverse((child) => {
      if (child.isMesh || child.isLineSegments) {
        if (!(child instanceof THREE.GridHelper)) {
          toRemove.push(child)
        }
      }
    })
    toRemove.forEach((obj) => {
      scene.value.remove(obj)
      obj.geometry?.dispose()
      obj.material?.dispose()
    })
  }

  function fitCamera(targetSize) {
    if (!camera.value) return
    const dist = targetSize * 2.5
    camera.value.position.set(dist * 0.8, dist * 0.6, dist * 0.8)
    camera.value.lookAt(targetSize * 0.3, targetSize * 0.2, targetSize * 0.3)
    controls.value?.target.set(targetSize * 0.3, targetSize * 0.2, targetSize * 0.3)
  }

  function dispose() {
    if (animationId) cancelAnimationFrame(animationId)
    if (resizeObserver) resizeObserver.disconnect()
    if (renderer.value) {
      renderer.value.dispose()
      renderer.value.domElement.remove()
    }
    controls.value?.dispose()
  }

  onMounted(init)
  onBeforeUnmount(dispose)

  return { scene, camera, renderer, controls, addBox, addWireframeBox, clearScene, fitCamera, dispose }
}
