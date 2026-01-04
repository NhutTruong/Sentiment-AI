// Export utilities for various formats

export function exportToPDF(data, filename = 'report') {
  // This would require a PDF library like jsPDF
  // For now, we'll use a simple approach
  alert('Tính năng export PDF đang được phát triển. Vui lòng sử dụng Excel hoặc JSON.')
}

export async function exportToExcel(data, filename = 'report') {
  if (!window.XLSX) {
    await new Promise((resolve, reject) => {
      const s = document.createElement('script')
      s.src = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js'
      s.onload = resolve
      s.onerror = reject
      document.body.appendChild(s)
    })
  }

  const ws = window.XLSX.utils.json_to_sheet(data)
  const wb = window.XLSX.utils.book_new()
  window.XLSX.utils.book_append_sheet(wb, ws, 'Data')
  window.XLSX.writeFile(wb, `${filename}_${Date.now()}.xlsx`)
}

export function exportToJSON(data, filename = 'report') {
  const json = JSON.stringify(data, null, 2)
  const blob = new Blob([json], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${filename}_${Date.now()}.json`
  a.click()
  URL.revokeObjectURL(url)
}

export function exportToCSV(data, filename = 'report') {
  if (!data || !Array.isArray(data) || data.length === 0) {
    throw new Error('Dữ liệu không hợp lệ để export CSV')
  }

  const headers = Object.keys(data[0])
  const rows = data.map(row => 
    headers.map(header => {
      const value = row[header]
      if (value === null || value === undefined) return ''
      if (typeof value === 'object') return JSON.stringify(value)
      return String(value).replace(/"/g, '""')
    })
  )

  const csv = [
    headers.map(h => `"${h}"`).join(','),
    ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
  ].join('\n')

  const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${filename}_${Date.now()}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

