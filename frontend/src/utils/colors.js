export function generateColors(n) {
  const colors = []
  for (let i = 0; i < n; i++) {
    const hue = (i * 137.508) % 360
    colors.push(`hsl(${hue}, 70%, 60%)`)
  }
  return colors
}

export function hslToHex(h, s, l) {
  s /= 100
  l /= 100
  const a = s * Math.min(l, 1 - l)
  const f = (n) => {
    const k = (n + h / 30) % 12
    const color = l - a * Math.max(Math.min(k - 3, 9 - k, 1), -1)
    return Math.round(255 * color).toString(16).padStart(2, '0')
  }
  return `#${f(0)}${f(8)}${f(4)}`
}
