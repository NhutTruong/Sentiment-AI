import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { search, searchSuggestions } from '../api'
import { useDebounce } from '../hooks/useDebounce'

export default function SearchBar() {
  const [query, setQuery] = useState('')
  const [suggestions, setSuggestions] = useState([])
  const [showSuggestions, setShowSuggestions] = useState(false)
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const inputRef = useRef(null)
  const suggestionsRef = useRef(null)
  
  // Debounce search query (300ms delay)
  const debouncedQuery = useDebounce(query, 300)

  useEffect(() => {
    // Focus search on Ctrl/Cmd + /
    const handleKeyDown = (e) => {
      const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0
      const modifier = isMac ? e.metaKey : e.ctrlKey
      
      if (modifier && e.key === '/') {
        e.preventDefault()
        inputRef.current?.focus()
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  // Load suggestions when debounced query changes
  useEffect(() => {
    if (debouncedQuery.length >= 2) {
      loadSuggestions()
    } else {
      setSuggestions([])
      setShowSuggestions(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [debouncedQuery])

  async function loadSuggestions() {
    try {
      const res = await searchSuggestions(query)
      setSuggestions(res.suggestions || [])
      setShowSuggestions(true)
    } catch (e) {
      // Ignore errors
    }
  }

  function handleSubmit(e) {
    e.preventDefault()
    if (query.trim()) {
      navigate(`/search?q=${encodeURIComponent(query.trim())}`)
      setShowSuggestions(false)
      setQuery('')
    }
  }

  function handleSuggestionClick(suggestion) {
    setQuery(suggestion)
    navigate(`/search?q=${encodeURIComponent(suggestion)}`)
    setShowSuggestions(false)
  }

  useEffect(() => {
    function handleClickOutside(event) {
      if (
        suggestionsRef.current &&
        !suggestionsRef.current.contains(event.target) &&
        inputRef.current &&
        !inputRef.current.contains(event.target)
      ) {
        setShowSuggestions(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <div className="search-bar-container">
      <form onSubmit={handleSubmit} className="search-bar-form">
        <div className="search-bar-input-wrapper">
          <span className="search-icon">🔍</span>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onFocus={() => query.length >= 2 && setShowSuggestions(true)}
            placeholder="Tìm kiếm... (Ctrl+/)"
            className="search-bar-input"
          />
          {query && (
            <button
              type="button"
              onClick={() => {
                setQuery('')
                setSuggestions([])
                setShowSuggestions(false)
              }}
              className="search-bar-clear"
            >
              ✕
            </button>
          )}
        </div>
      </form>

      {showSuggestions && suggestions.length > 0 && (
        <div ref={suggestionsRef} className="search-suggestions">
          {suggestions.map((suggestion, idx) => (
            <div
              key={idx}
              className="search-suggestion-item"
              onClick={() => handleSuggestionClick(suggestion)}
            >
              <span className="suggestion-icon">💡</span>
              <span className="suggestion-text">{suggestion}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

