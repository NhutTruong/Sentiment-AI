// Validation utilities

export function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return re.test(email)
}

export function validateURL(url) {
  try {
    new URL(url)
    return true
  } catch {
    return false
  }
}

export function validateShopeeURL(url) {
  return url.includes('shopee.vn') || url.includes('shopee.com')
}

export function validateText(text, minLength = 1, maxLength = 10000) {
  if (!text || typeof text !== 'string') return false
  const trimmed = text.trim()
  return trimmed.length >= minLength && trimmed.length <= maxLength
}

export function validateNumber(value, min = 0, max = 1000) {
  const num = Number(value)
  return !isNaN(num) && num >= min && num <= max
}

export function getValidationError(field, value, rules) {
  if (rules.required && (!value || (typeof value === 'string' && !value.trim()))) {
    return `${field} là bắt buộc`
  }

  if (rules.minLength && value && value.length < rules.minLength) {
    return `${field} phải có ít nhất ${rules.minLength} ký tự`
  }

  if (rules.maxLength && value && value.length > rules.maxLength) {
    return `${field} không được vượt quá ${rules.maxLength} ký tự`
  }

  if (rules.email && value && !validateEmail(value)) {
    return `${field} không hợp lệ`
  }

  if (rules.url && value && !validateURL(value)) {
    return `${field} phải là URL hợp lệ`
  }

  if (rules.shopeeUrl && value && !validateShopeeURL(value)) {
    return `${field} phải là URL Shopee hợp lệ`
  }

  if (rules.number && value !== undefined && !validateNumber(value, rules.min, rules.max)) {
    return `${field} phải là số từ ${rules.min} đến ${rules.max}`
  }

  return null
}

export function validateForm(formData, schema) {
  const errors = {}
  let isValid = true

  for (const [field, value] of Object.entries(formData)) {
    if (schema[field]) {
      const error = getValidationError(field, value, schema[field])
      if (error) {
        errors[field] = error
        isValid = false
      }
    }
  }

  return { isValid, errors }
}

