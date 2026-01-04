import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function getApiKey(){
  try{
    return localStorage.getItem('API_KEY') || null
  }catch(e){
    return null
  }
}

// attach API key header if present
axios.defaults.baseURL = BASE
const apiKey = getApiKey()
if(apiKey){
  axios.defaults.headers.common['x-api-key'] = apiKey
}

export function setApiKey(key){
  try{
    if(key){
      localStorage.setItem('API_KEY', key)
      axios.defaults.headers.common['x-api-key'] = key
    }else{
      localStorage.removeItem('API_KEY')
      delete axios.defaults.headers.common['x-api-key']
    }
    return true
  }catch(e){
    return false
  }
}

// Auth: JWT
export function setAuthToken(token){
  try{
    if(token){
      localStorage.setItem('AUTH_TOKEN', token)
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    }else{
      localStorage.removeItem('AUTH_TOKEN')
      delete axios.defaults.headers.common['Authorization']
    }
    return true
  }catch(e){
    return false
  }
}

// Initialize Authorization header from storage
try{
  const saved = localStorage.getItem('AUTH_TOKEN')
  if(saved){
    axios.defaults.headers.common['Authorization'] = `Bearer ${saved}`
  }
}catch(e){}

export async function login(email, password){
  const form = new URLSearchParams()
  form.append('username', email)
  form.append('password', password)
  const res = await axios.post(`/auth/token`, form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
  if(res.data?.access_token){
    setAuthToken(res.data.access_token)
  }
  return res.data
}

export async function register(email, password){
  const res = await axios.post(`/auth/register`, { email, password })
  return res.data
}

export async function getMe(){
  const res = await axios.get(`/auth/me`)
  return res.data
}

export async function logout(){
  const res = await axios.post(`/auth/logout`)
  setAuthToken(null)
  return res.data
}

// Profile functions
export async function updateProfile(profileData){
  const res = await axios.put(`/auth/me`, profileData)
  return res.data
}

export async function changePassword(currentPassword, newPassword){
  const res = await axios.put(`/auth/me/password`, {
    current_password: currentPassword,
    new_password: newPassword
  })
  return res.data
}

export async function updateAvatar(avatarUrl){
  const res = await axios.post(`/auth/me/avatar?avatar_url=${encodeURIComponent(avatarUrl)}`)
  return res.data
}

// Search functions
export async function search(query, type = 'all', sentiment = null, limit = 50){
  const params = { q: query, type, limit }
  if (sentiment) params.sentiment = sentiment
  const res = await axios.get(`/search`, { params })
  return res.data
}

export async function searchSuggestions(query){
  const res = await axios.get(`/search/suggestions`, { params: { q: query } })
  return res.data
}

// Shopping Support functions
export async function getShoppingCategories(){
  const res = await axios.get(`/shopping/categories`)
  return res.data
}

export async function getShoppingArticles(category = null, source = null, limit = 20, offset = 0){
  const params = { limit, offset }
  if (category) params.category = category
  if (source) params.source = source
  const res = await axios.get(`/shopping/articles`, { params })
  return res.data
}

export async function getShoppingArticle(articleId){
  const res = await axios.get(`/shopping/articles/${articleId}`)
  return res.data
}

export async function searchShoppingArticles(query, limit = 20, offset = 0){
  const res = await axios.get(`/shopping/articles/search`, {
    params: { q: query, limit, offset }
  })
  return res.data
}

export async function crawlShoppingArticles(category = null, limit = 20){
  const params = { limit }
  if (category) params.category = category
  const res = await axios.post(`/shopping/articles/crawl`, null, { params })
  return res.data
}

export async function sentiment(text, use_lightweight = true, engine = null){
  const payload = { text, use_lightweight }
  if(engine){ payload.engine = engine }
  const res = await axios.post(`/sentiment`, payload)
  return res.data
}

export async function summarize(text, max_len=50){
  const res = await axios.post(`/summarize`, { text, max_len })
  return res.data
}

export async function reply(text, max_len=100){
  const res = await axios.post(`/reply`, { text, max_len })
  return res.data
}

export async function keywords(texts, top_n=10){
  const res = await axios.post(`/keywords`, { texts, top_n })
  return res.data
}

export async function topics(texts, n_topics=8, top_n_terms=8){
  const res = await axios.post(`/topics`, { texts, n_topics, top_n_terms })
  return res.data
}

export async function urgency(text){
  const res = await axios.post(`/urgency`, { text })
  return res.data
}

// Advanced AI endpoints
export async function keywordsKeybert(texts, top_n=10){
  const res = await axios.post(`/keywords/keybert`, { texts, top_n })
  return res.data
}

export async function topicsBertopic(texts, n_topics=8, top_n_terms=8){
  const res = await axios.post(`/topics/bertopic`, { texts, n_topics, top_n_terms })
  return res.data
}

export async function summarizeBartpho(text, max_len=100){
  const res = await axios.post(`/summarize/bartpho`, { text, max_len })
  return res.data
}

export async function hatespeech(text){
  const res = await axios.post(`/hatespeech`, { text })
  return res.data
}

export async function sarcasm(text){
  const res = await axios.post(`/sarcasm`, { text })
  return res.data
}

// RAG endpoints
export async function ragChat(query, top_k=3, max_len=200){
  const res = await axios.post(`/rag/chat`, { query, top_k, max_len })
  return res.data
}

export async function ragSearch(query, top_k=5){
  const res = await axios.post(`/rag/search`, { query, top_k })
  return res.data
}

// Complaints
export async function getComplaints(skip=0, limit=100){
  const res = await axios.get(`/complaints?skip=${skip}&limit=${limit}`)
  return res.data
}

export async function createComplaint(user_id, text){
  const res = await axios.post(`/complaints`, { user_id, text })
  return res.data
}

export async function getComplaint(id){
  const res = await axios.get(`/complaints/${id}`)
  return res.data
}

// Status
export async function getStatus(){
  const res = await axios.get(`/status`)
  return res.data
}

export async function getHealth(){
  const res = await axios.get(`/health`)
  return res.data
}

// Shopee Product Analysis
export async function shopeeAnalyze(product_url, limit = 500, engine = 'phobert'){
  const res = await axios.post(`/shopee/analyze`, { product_url, limit, engine })
  return res.data
}

export async function getShopeeComments(item_id, shop_id = null, limit = 1000){
  const params = { limit }
  if(shop_id) params.shop_id = shop_id
  const res = await axios.get(`/shopee/${item_id}/comments`, { params })
  return res.data
}

export async function getShopeeImages(item_id, shop_id = null, limit = 1000){
  const params = { limit }
  if(shop_id) params.shop_id = shop_id
  const res = await axios.get(`/shopee/${item_id}/images`, { params })
  return res.data
}

// Platform Analysis (legacy)
export async function platformAnalyze(platform, options = {}){
  const res = await axios.post(`/platform/analyze`, { platform, ...options })
  return res.data
}

// Advanced Analysis
export async function advancedAnalysis(texts, options = {}){
  const token = localStorage.getItem('AUTH_TOKEN')
  const headers = token ? { 'Authorization': `Bearer ${token}` } : {}
  
  // Set timeout based on number of texts and features (more generous timeout)
  // Base: 10s + 1s per text, with heavy features add more time
  const hasHeavyFeatures = options.include_topics || options.include_keywords || options.use_advanced_models
  const baseTimeout = hasHeavyFeatures 
    ? Math.min(300000, 30000 + texts.length * 3000)  // 5 minutes max, 30s base + 3s per text for heavy features
    : Math.min(180000, 10000 + texts.length * 1000)  // 3 minutes max, 10s base + 1s per text for basic
  const timeout = baseTimeout
  
  const res = await axios.post(`/analysis/advanced`, { 
    texts,
    include_sentiment: options.include_sentiment !== false,
    include_topics: options.include_topics === true,  // Explicit check
    include_keywords: options.include_keywords === true,  // Explicit check
    include_urgency: options.include_urgency === true,  // Explicit check
    include_hatespeech: options.include_hatespeech === true,  // Explicit check
    include_sarcasm: options.include_sarcasm === true,  // Explicit check
    include_summary: options.include_summary === true,  // Explicit check
    n_topics: options.n_topics || 5,  // Reduced default
    top_n_keywords: options.top_n_keywords || 5,  // Reduced default
    use_advanced_models: options.use_advanced_models === true  // Explicit check
  }, {
    headers,
    timeout: timeout  // Dynamic timeout
  })
  return res.data
}

// Dashboard stats from history
export async function getDashboardStats(days = 30){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.get(`/history/dashboard`, {
    params: { days },
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

// Report generation
export async function generateReport(reportType, timeRange, template, filters = null){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.post(`/reports/generate`, {
    report_type: reportType,
    time_range: timeRange,
    template: template,
    filters: filters
  }, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data || {}
}

// Scheduled reports
export async function scheduleReport(reportType, timeRange, template, schedule, email = null, filters = null){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.post(`/reports/schedule`, {
    report_type: reportType,
    time_range: timeRange,
    template: template,
    schedule: schedule,
    email: email,
    filters: filters
  }, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data || {}
}

export async function getScheduledReports(){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.get(`/reports/schedules`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data || {}
}

export async function deleteScheduledReport(scheduleId){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.delete(`/reports/schedules/${scheduleId}`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data || {}
}

// History endpoints
export async function getSentimentHistory(skip=0, limit=100, filters={}){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  // Ensure skip and limit are numbers
  const offset = typeof skip === 'number' ? skip : (typeof skip === 'object' ? 0 : parseInt(skip) || 0)
  const limitNum = typeof limit === 'number' ? limit : (typeof limit === 'object' ? 100 : parseInt(limit) || 100)
  const params = new URLSearchParams({ offset: offset.toString(), limit: limitNum.toString() })
  
  // Add filter parameters only if they have valid values
  if(filters.engine && filters.engine !== '') {
    params.append('engine', filters.engine)
  }
  if(filters.is_positive !== undefined && filters.is_positive !== null && filters.is_positive !== '') {
    params.append('is_positive', filters.is_positive.toString())
  }
  if(filters.start_date) {
    params.append('start_date', filters.start_date)
  }
  if(filters.end_date) {
    params.append('end_date', filters.end_date)
  }
  
  const res = await axios.get(`/history/sentiment?${params.toString()}`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function getSentimentHistoryStats(days = 30){
  try {
    const res = await axios.get(`/history/sentiment/stats?days=${days}`)
    return res.data || {}
  } catch (e) {
    console.error('Error fetching sentiment history stats:', e)
    throw e
  }
}

export async function deleteSentimentHistory(historyId){
  const res = await axios.delete(`/history/sentiment/${historyId}`)
  return res.data
}

export async function clearSentimentHistory(){
  const res = await axios.delete(`/history/sentiment`)
  return res.data
}

// Activity endpoints
export async function getMyActivities(params = {}){
  const queryParams = new URLSearchParams()
  if(params.limit) queryParams.append('limit', params.limit)
  if(params.offset) queryParams.append('offset', params.offset)
  if(params.activity_type) queryParams.append('activity_type', params.activity_type)
  if(params.start_date) queryParams.append('start_date', params.start_date)
  if(params.end_date) queryParams.append('end_date', params.end_date)
  
  try {
    const res = await axios.get(`/activities/me?${queryParams.toString()}`)
    return Array.isArray(res.data) ? res.data : []
  } catch (e) {
    console.error('Error fetching activities:', e)
    throw e
  }
}

export async function getMyActivityStats(days = 30){
  try {
    const res = await axios.get(`/activities/me/stats?days=${days}`)
    return res.data || {}
  } catch (e) {
    console.error('Error fetching activity stats:', e)
    throw e
  }
}

// Product Comparison
export async function compareProducts(product_urls, limit = 500, engine = 'phobert'){
  const token = localStorage.getItem('AUTH_TOKEN')
  const headers = token ? { 'Authorization': `Bearer ${token}` } : {}
  
  const res = await axios.post(`/products/compare`, {
    product_urls,
    limit,
    engine
  }, { headers })
  return res.data
}

// Shopping Support
export async function getShoppingTips(categoryOrOptions = null, offset = 0, limit = 20, search = null){
  let category, sort_by, order
  
  if (typeof categoryOrOptions === 'object' && categoryOrOptions !== null && !Array.isArray(categoryOrOptions) && 
      (categoryOrOptions.hasOwnProperty('category') || categoryOrOptions.hasOwnProperty('limit') || 
       categoryOrOptions.hasOwnProperty('offset') || categoryOrOptions.hasOwnProperty('search') ||
       categoryOrOptions.hasOwnProperty('sort_by') || categoryOrOptions.hasOwnProperty('order'))) {
    category = categoryOrOptions.category
    offset = categoryOrOptions.offset || 0
    limit = categoryOrOptions.limit || 20
    search = categoryOrOptions.search || null
    sort_by = categoryOrOptions.sort_by || null
    order = categoryOrOptions.order || null
  } else {
    category = categoryOrOptions
    sort_by = null
    order = null
  }
  
  const params = new URLSearchParams({ offset: offset.toString(), limit: limit.toString() })
  if(category) params.append('category', category)
  if(search) params.append('search', search)
  if(sort_by) params.append('sort_by', sort_by)
  if(order) params.append('order', order)
  const res = await axios.get(`/shopping-support/tips?${params.toString()}`)
  return res.data
}

export async function getKnowledgeArticles(categoryOrOptions = null, offset = 0, limit = 20, search = null){
  let category, sort_by, order
  
  if (typeof categoryOrOptions === 'object' && categoryOrOptions !== null && !Array.isArray(categoryOrOptions) && 
      (categoryOrOptions.hasOwnProperty('category') || categoryOrOptions.hasOwnProperty('limit') || 
       categoryOrOptions.hasOwnProperty('offset') || categoryOrOptions.hasOwnProperty('search') ||
       categoryOrOptions.hasOwnProperty('sort_by') || categoryOrOptions.hasOwnProperty('order'))) {
    category = categoryOrOptions.category
    offset = categoryOrOptions.offset || 0
    limit = categoryOrOptions.limit || 20
    search = categoryOrOptions.search || null
    sort_by = categoryOrOptions.sort_by || null
    order = categoryOrOptions.order || null
  } else {
    category = categoryOrOptions
    sort_by = null
    order = null
  }
  
  const params = new URLSearchParams({ offset: offset.toString(), limit: limit.toString() })
  if(category) params.append('category', category)
  if(search) params.append('search', search)
  if(sort_by) params.append('sort_by', sort_by)
  if(order) params.append('order', order)
  const res = await axios.get(`/shopping-support/knowledge?${params.toString()}`)
  return res.data
}

export async function getTipCategories(){
  const res = await axios.get(`/shopping-support/tips/categories`)
  return res.data
}

export async function getKnowledgeCategories(){
  const res = await axios.get(`/shopping-support/knowledge/categories`)
  return res.data
}

// Shopping Support Admin (if user is admin)
export async function createShoppingTip(data){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.post(`/shopping-support/tips`, data, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function updateShoppingTip(id, data){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.put(`/shopping-support/tips/${id}`, data, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function deleteShoppingTip(id){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.delete(`/shopping-support/tips/${id}`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function createKnowledgeArticle(data){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.post(`/shopping-support/knowledge`, data, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function updateKnowledgeArticle(id, data){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.put(`/shopping-support/knowledge/${id}`, data, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function deleteKnowledgeArticle(id){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.delete(`/shopping-support/knowledge/${id}`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

// Gamification API
export async function getGamificationStats(){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.get(`/gamification/stats`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function getUserAchievements(){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.get(`/gamification/achievements`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

export async function getLeaderboard(timeRange = 'all_time', limit = 100){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) {
    throw new Error('Not authenticated')
  }
  const res = await axios.get(`/gamification/leaderboard`, {
    params: { time_range: timeRange, limit },
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })
  return res.data
}

// Gamification Actions (record user activities)
export async function recordAnalysis(analysisData = {}){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) return null // Silent fail if not authenticated
  
  try {
    await axios.post(`/gamification/actions/analysis`, analysisData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
  } catch (e) {
    console.warn('Failed to record analysis:', e)
  }
}

export async function recordComparison(comparisonData = {}){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) return null
  
  try {
    await axios.post(`/gamification/actions/comparison`, comparisonData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
  } catch (e) {
    console.warn('Failed to record comparison:', e)
  }
}

export async function recordExport(exportData = {}){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) return null
  
  try {
    await axios.post(`/gamification/actions/export`, exportData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
  } catch (e) {
    console.warn('Failed to record export:', e)
  }
}

export async function recordShare(shareData = {}){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) return null
  
  try {
    await axios.post(`/gamification/actions/share`, shareData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
  } catch (e) {
    console.warn('Failed to record share:', e)
  }
}

export async function recordLogin(){
  const token = localStorage.getItem('AUTH_TOKEN')
  if(!token) return null
  
  try {
    await axios.post(`/gamification/actions/login`, {}, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
  } catch (e) {
    console.warn('Failed to record login:', e)
  }
}

// ===== Notifications API =====
export async function getNotifications(skip = 0, limit = 50, read = null, type = null){
  const res = await axios.get(`/notifications`, {
    params: { skip, limit, read, type }
  })
  return res.data
}

export async function getUnreadCount(){
  const res = await axios.get(`/notifications/unread-count`)
  return res.data
}

export async function markNotificationAsRead(notificationId){
  const res = await axios.put(`/notifications/${notificationId}/read`)
  return res.data
}

export async function markAllNotificationsAsRead(){
  const res = await axios.put(`/notifications/read-all`)
  return res.data
}

export async function deleteNotification(notificationId){
  const res = await axios.delete(`/notifications/${notificationId}`)
  return res.data
}

export async function getNotificationPreferences(){
  const res = await axios.get(`/notifications/preferences`)
  return res.data
}

export async function updateNotificationPreferences(preferences){
  const res = await axios.put(`/notifications/preferences`, preferences)
  return res.data
}

// ===== Security API =====
export async function getSessions(){
  const res = await axios.get(`/security/sessions`)
  return res.data
}

export async function revokeSession(sessionId){
  const res = await axios.delete(`/security/sessions/${sessionId}`)
  return res.data
}

export async function revokeAllSessions(){
  const res = await axios.delete(`/security/sessions/all`)
  return res.data
}

export async function getApiKeys(){
  const res = await axios.get(`/security/api-keys`)
  return res.data
}

export async function createApiKey(name, expiresDays = null){
  const res = await axios.post(`/security/api-keys`, {
    name,
    expires_days: expiresDays
  })
  return res.data
}

export async function revokeApiKey(keyId){
  const res = await axios.delete(`/security/api-keys/${keyId}`)
  return res.data
}

export async function getSecurityEvents(skip = 0, limit = 50, eventType = null){
  const res = await axios.get(`/security/events`, {
    params: { skip, limit, event_type: eventType }
  })
  return res.data
}

// ===== Export Templates API =====
export async function getExportTemplates(skip = 0, limit = 50){
  const res = await axios.get(`/export-templates`, {
    params: { skip, limit }
  })
  return res.data
}

export async function getExportTemplate(templateId){
  const res = await axios.get(`/export-templates/${templateId}`)
  return res.data
}

export async function createExportTemplate(templateData){
  const res = await axios.post(`/export-templates`, templateData)
  return res.data
}

export async function updateExportTemplate(templateId, templateData){
  const res = await axios.put(`/export-templates/${templateId}`, templateData)
  return res.data
}

export async function deleteExportTemplate(templateId){
  const res = await axios.delete(`/export-templates/${templateId}`)
  return res.data
}

export async function getScheduledExports(skip = 0, limit = 50, enabled = null){
  const res = await axios.get(`/export-templates/scheduled`, {
    params: { skip, limit, enabled }
  })
  return res.data
}

export async function createScheduledExport(exportData){
  const res = await axios.post(`/export-templates/scheduled`, exportData)
  return res.data
}

export async function updateScheduledExport(exportId, exportData){
  const res = await axios.put(`/export-templates/scheduled/${exportId}`, exportData)
  return res.data
}

export async function deleteScheduledExport(exportId){
  const res = await axios.delete(`/export-templates/scheduled/${exportId}`)
  return res.data
}