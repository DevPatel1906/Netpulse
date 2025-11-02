import React, { createContext, useContext, useState, useEffect } from 'react';

const SearchContext = createContext();

export const useSearch = () => {
  const context = useContext(SearchContext);
  if (!context) {
    throw new Error('useSearch must be used within a SearchProvider');
  }
  return context;
};

export const SearchProvider = ({ children }) => {
  const [lastSearch, setLastSearch] = useState('');
  const [searchHistory, setSearchHistory] = useState([]);
  const [currentKeyword, setCurrentKeyword] = useState('');

  // Load last search from localStorage on mount
  useEffect(() => {
    const savedLastSearch = localStorage.getItem('netpulse_last_search');
    const savedSearchHistory = localStorage.getItem('netpulse_search_history');
    
    if (savedLastSearch) {
      setLastSearch(savedLastSearch);
      setCurrentKeyword(savedLastSearch);
    }
    
    if (savedSearchHistory) {
      try {
        setSearchHistory(JSON.parse(savedSearchHistory));
      } catch (error) {
        console.error('Error parsing search history:', error);
        setSearchHistory([]);
      }
    }
  }, []);

  // Save last search to localStorage whenever it changes
  useEffect(() => {
    if (lastSearch) {
      localStorage.setItem('netpulse_last_search', lastSearch);
    }
  }, [lastSearch]);

  // Save search history to localStorage whenever it changes
  useEffect(() => {
    localStorage.setItem('netpulse_search_history', JSON.stringify(searchHistory));
  }, [searchHistory]);

  const updateLastSearch = (keyword) => {
    if (keyword && keyword.trim()) {
      const trimmedKeyword = keyword.trim();
      setLastSearch(trimmedKeyword);
      setCurrentKeyword(trimmedKeyword);
      
      // Add to search history (avoid duplicates)
      setSearchHistory(prev => {
        const filtered = prev.filter(item => item !== trimmedKeyword);
        return [trimmedKeyword, ...filtered].slice(0, 10); // Keep only last 10 searches
      });
    }
  };

  const clearLastSearch = () => {
    setLastSearch('');
    setCurrentKeyword('');
    localStorage.removeItem('netpulse_last_search');
  };

  const getLastSearch = () => lastSearch;

  const getSearchHistory = () => searchHistory;

  const value = {
    lastSearch,
    currentKeyword,
    searchHistory,
    updateLastSearch,
    clearLastSearch,
    getLastSearch,
    getSearchHistory,
    setCurrentKeyword
  };

  return (
    <SearchContext.Provider value={value}>
      {children}
    </SearchContext.Provider>
  );
};
