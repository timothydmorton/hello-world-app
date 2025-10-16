// Utility functions for testing

export const formatMessage = (message: string): string => {
  return message.toUpperCase()
}

export const isValidUrl = (url: string): boolean => {
  try {
    new URL(url)
    return true
  } catch {
    return false
  }
}

// Test the utility functions
describe('Utils', () => {
  describe('formatMessage', () => {
    it('should convert message to uppercase', () => {
      expect(formatMessage('hello world')).toBe('HELLO WORLD')
    })

    it('should handle empty string', () => {
      expect(formatMessage('')).toBe('')
    })
  })

  describe('isValidUrl', () => {
    it('should return true for valid URLs', () => {
      expect(isValidUrl('https://example.com')).toBe(true)
      expect(isValidUrl('http://localhost:3000')).toBe(true)
    })

    it('should return false for invalid URLs', () => {
      expect(isValidUrl('not-a-url')).toBe(false)
      expect(isValidUrl('')).toBe(false)
    })
  })
})
