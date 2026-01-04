import React, { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { 
  getShoppingCategories, 
  getShoppingArticles, 
  getShoppingArticle, 
  searchShoppingArticles, 
  crawlShoppingArticles,
  getShoppingTips,
  getTipCategories,
  getKnowledgeArticles,
  getKnowledgeCategories
} from '../api'
import { useToast } from '../components/Toast'
import Skeleton from '../components/Skeleton'
import ErrorBoundary from '../components/ErrorBoundary'
import { 
  estimateReadingTime, 
  formatReadingTime, 
  shareToSocial,
  highlightSearchTerms,
  extractTags
} from '../utils/shoppingUtils'

export default function ShoppingSupport() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [activeTab, setActiveTab] = useState(searchParams.get('tab') || 'articles') // 'articles', 'tips', 'knowledge'
  
  // Common states
  const [categories, setCategories] = useState([])
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get('category') || 'all')
  const [searchQuery, setSearchQuery] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const itemsPerPage = 12
  const { showToast } = useToast()

  // Articles states (crawled)
  const [articles, setArticles] = useState([])
  const [articlesTotal, setArticlesTotal] = useState(0)
  const [crawling, setCrawling] = useState(false)
  
  // Tips states
  const [tips, setTips] = useState([])
  const [tipsTotal, setTipsTotal] = useState(0)
  const [tipCategories, setTipCategories] = useState([])
  
  // Knowledge states
  const [knowledgeArticles, setKnowledgeArticles] = useState([])
  const [knowledgeTotal, setKnowledgeTotal] = useState(0)
  const [knowledgeCategories, setKnowledgeCategories] = useState([])
  
  // Detail modal states
  const [selectedItem, setSelectedItem] = useState(null)
  const [loadingItem, setLoadingItem] = useState(false)
  const [relatedArticles, setRelatedArticles] = useState([])
  const [loadingRelated, setLoadingRelated] = useState(false)
  const [copiedLink, setCopiedLink] = useState(false)

  useEffect(() => {
    loadCategories()
    loadTipCategories()
    loadKnowledgeCategories()
  }, [])

  useEffect(() => {
    loadContent()
  }, [activeTab, selectedCategory, currentPage, searchQuery])

  async function loadCategories() {
    try {
      const data = await getShoppingCategories()
      setCategories(data.categories || [])
    } catch (e) {
      console.error('Error loading categories:', e)
      setCategories([])
    }
  }

  async function loadTipCategories() {
    try {
      const data = await getTipCategories()
      setTipCategories(data.categories || [])
    } catch (e) {
      console.error('Error loading tip categories:', e)
      setTipCategories([])
    }
  }

  async function loadKnowledgeCategories() {
    try {
      const data = await getKnowledgeCategories()
      setKnowledgeCategories(data.categories || [])
    } catch (e) {
      console.error('Error loading knowledge categories:', e)
      setKnowledgeCategories([])
    }
  }

  async function loadContent() {
    setLoading(true)
    try {
      const offset = (currentPage - 1) * itemsPerPage
      const category = selectedCategory === 'all' ? null : selectedCategory
      
      if (activeTab === 'articles') {
        if (searchQuery.trim()) {
          const data = await searchShoppingArticles(searchQuery.trim(), itemsPerPage, offset)
          setArticles(data.articles || [])
          setArticlesTotal(data.total || 0)
        } else {
          const data = await getShoppingArticles(category, null, itemsPerPage, offset)
          setArticles(data.articles || [])
          setArticlesTotal(data.total || 0)
        }
      } else if (activeTab === 'tips') {
        const options = {
          category: category,
          offset: offset,
          limit: itemsPerPage,
          search: searchQuery.trim() || null,
          sort_by: 'priority',
          order: 'desc'
        }
        const data = await getShoppingTips(options)
        setTips(data.tips || [])
        setTipsTotal(data.total || 0)
      } else if (activeTab === 'knowledge') {
        const options = {
          category: category,
          offset: offset,
          limit: itemsPerPage,
          search: searchQuery.trim() || null,
          sort_by: 'created_at',
          order: 'desc'
        }
        const data = await getKnowledgeArticles(options)
        setKnowledgeArticles(data.articles || [])
        setKnowledgeTotal(data.total || 0)
      }
    } catch (e) {
      console.error('Error loading content:', e)
      showToast('Lỗi khi tải nội dung', 'error')
    } finally {
      setLoading(false)
    }
  }

  async function handleSearch(e) {
    e.preventDefault()
    setCurrentPage(1)
    loadContent()
  }

  async function handleCrawl() {
    setCrawling(true)
    try {
      const category = selectedCategory === 'all' ? null : selectedCategory
      const result = await crawlShoppingArticles(category, 20)
      showToast(`Đã crawl ${result.saved} bài viết mới`, 'success')
      if (activeTab === 'articles') {
        loadContent()
      }
    } catch (e) {
      console.error('Error crawling articles:', e)
      showToast('Lỗi khi crawl bài viết', 'error')
    } finally {
      setCrawling(false)
    }
  }

  async function handleItemClick(item, type) {
    setLoadingItem(true)
    setLoadingRelated(true)
    try {
      let fullItem
      if (type === 'article') {
        fullItem = await getShoppingArticle(item.id)
        setSelectedItem({ ...fullItem, type: 'article' })
      } else {
        fullItem = item
        setSelectedItem({ ...item, type })
      }
      
      // Load related articles based on category
      await loadRelatedArticles(fullItem, type)
    } catch (e) {
      console.error('Error loading item:', e)
      showToast('Lỗi khi tải chi tiết', 'error')
    } finally {
      setLoadingItem(false)
      setLoadingRelated(false)
    }
  }

  async function loadRelatedArticles(item, type) {
    try {
      const category = item.category
      const currentId = item.id
      const limit = 3

      if (type === 'tips') {
        const options = {
          category: category,
          offset: 0,
          limit: limit + 1,
          sort_by: 'priority',
          order: 'desc'
        }
        const data = await getShoppingTips(options)
        const filtered = (data.tips || []).filter(tip => tip.id !== currentId).slice(0, limit)
        setRelatedArticles(filtered.map(tip => ({ ...tip, type: 'tip' })))
      } else if (type === 'knowledge') {
        const options = {
          category: category,
          offset: 0,
          limit: limit + 1,
          sort_by: 'created_at',
          order: 'desc'
        }
        const data = await getKnowledgeArticles(options)
        const filtered = (data.articles || []).filter(article => article.id !== currentId).slice(0, limit)
        setRelatedArticles(filtered.map(article => ({ ...article, type: 'knowledge' })))
      } else {
        const data = await getShoppingArticles(category, null, limit + 1, 0)
        const filtered = (data.articles || []).filter(article => article.id !== currentId).slice(0, limit)
        setRelatedArticles(filtered.map(article => ({ ...article, type: 'article' })))
      }
    } catch (e) {
      console.error('Error loading related articles:', e)
      setRelatedArticles([])
    }
  }

  function handleShare(platform) {
    if (!selectedItem) return
    
    const shareUrl = selectedItem.source_url || window.location.href
    const shareTitle = selectedItem.title
    
    if (platform === 'copy') {
      navigator.clipboard.writeText(shareUrl).then(() => {
        setCopiedLink(true)
        showToast('Đã sao chép link!', 'success')
        setTimeout(() => setCopiedLink(false), 2000)
      }).catch(() => {
        showToast('Không thể sao chép link', 'error')
      })
    } else {
      shareToSocial(platform, { title: shareTitle, url: shareUrl })
    }
  }

  function handleCategoryChange(category) {
    setSelectedCategory(category)
    setCurrentPage(1)
    setSearchQuery('')
    setSearchParams({ tab: activeTab, category })
  }

  function handleTabChange(tab) {
    setActiveTab(tab)
    setCurrentPage(1)
    setSearchQuery('')
    setSelectedCategory('all')
    setSearchParams({ tab, category: 'all' })
  }

  function handleCloseModal() {
    setSelectedItem(null)
    setRelatedArticles([])
    setCopiedLink(false)
  }

  const getCurrentCategories = () => {
    if (activeTab === 'tips') return tipCategories
    if (activeTab === 'knowledge') return knowledgeCategories
    return categories
  }

  const getTotal = () => {
    if (activeTab === 'articles') return articlesTotal
    if (activeTab === 'tips') return tipsTotal
    return knowledgeTotal
  }

  const getCurrentItems = () => {
    if (activeTab === 'articles') return articles
    if (activeTab === 'tips') return tips
    return knowledgeArticles
  }

  const totalPages = Math.ceil(getTotal() / itemsPerPage)

  return (
    <ErrorBoundary>
      <div className="shopping-support-page-modern">
        {/* Header */}
        <div className="shopping-header-modern">
          <div className="shopping-header-content">
            <h1 className="shopping-title-modern">
              <span className="shopping-icon">🛍️</span>
              Hỗ Trợ Mua Sắm
            </h1>
            <p className="shopping-subtitle-modern">
              Khám phá các bài viết, mẹo vặt, review và case-study từ các nguồn uy tín về mua sắm, thời trang, công nghệ và nhiều hơn nữa
            </p>
          </div>
        </div>

        {/* Tabs */}
        <div className="shopping-tabs-modern">
          <button
            className={`shopping-tab-modern ${activeTab === 'articles' ? 'active' : ''}`}
            onClick={() => handleTabChange('articles')}
          >
            📰 Bài Viết
          </button>
          <button
            className={`shopping-tab-modern ${activeTab === 'tips' ? 'active' : ''}`}
            onClick={() => handleTabChange('tips')}
          >
            💡 Mẹo Vặt
          </button>
          <button
            className={`shopping-tab-modern ${activeTab === 'knowledge' ? 'active' : ''}`}
            onClick={() => handleTabChange('knowledge')}
          >
            📚 Kiến Thức & Review
          </button>
        </div>

        {/* Search and Filters */}
        <div className="shopping-filters-modern">
          <form onSubmit={handleSearch} className="shopping-search-form-modern">
            <div className="search-input-wrapper">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Tìm kiếm..."
                className="shopping-search-input-modern"
              />
              <button type="submit" className="search-btn-modern">
                🔍 Tìm kiếm
              </button>
            </div>
          </form>

          <div className="shopping-categories-modern">
            <button
              className={`category-btn-modern ${selectedCategory === 'all' ? 'active' : ''}`}
              onClick={() => handleCategoryChange('all')}
            >
              Tất cả
            </button>
            {getCurrentCategories().map((cat) => {
              // Handle different category formats
              const catId = typeof cat === 'string' ? cat : (cat.id || cat.name || cat)
              const catName = typeof cat === 'string' ? cat : (cat.name || cat.id || cat)
              const catKey = typeof cat === 'string' ? cat : (cat.id || cat.name || JSON.stringify(cat))
              
              return (
                <button
                  key={catKey}
                  className={`category-btn-modern ${selectedCategory === catId ? 'active' : ''}`}
                  onClick={() => handleCategoryChange(catId)}
                >
                  {catName}
                </button>
              )
            })}
          </div>

          {activeTab === 'articles' && (
            <div className="shopping-actions-modern">
              <button
                onClick={handleCrawl}
                disabled={crawling}
                className={`btn-secondary-modern ${crawling ? 'loading' : ''}`}
              >
                {crawling ? '⏳ Đang crawl...' : '🔄 Crawl bài viết mới'}
              </button>
            </div>
          )}
        </div>

        {/* Content List */}
        {loading ? (
          <div className="shopping-loading-modern">
            <Skeleton count={6} height={200} />
          </div>
        ) : getCurrentItems().length === 0 ? (
          <div className="empty-state-modern">
            <div className="empty-icon">📭</div>
            <h2>Không tìm thấy nội dung nào</h2>
            <p>Thử chọn danh mục khác hoặc tìm kiếm với từ khóa khác</p>
          </div>
        ) : (
          <>
            <div className="shopping-results-info-modern">
              Tìm thấy <strong>{getTotal()}</strong> {activeTab === 'articles' ? 'bài viết' : activeTab === 'tips' ? 'mẹo vặt' : 'bài viết kiến thức'}
            </div>

            {activeTab === 'articles' && (
              <div className="shopping-articles-grid-modern">
                {articles.map((article) => (
                  <div
                    key={article.id}
                    className="shopping-article-card-modern"
                    onClick={() => handleItemClick(article, 'article')}
                  >
                    {article.image_url && (
                      <div className="article-image-wrapper-modern">
                        <img 
                          src={article.image_url} 
                          alt={article.title} 
                          className="article-image-modern"
                          onError={(e) => {
                            e.target.style.display = 'none'
                          }}
                        />
                      </div>
                    )}
                    <div className="article-content-modern">
                      <div className="article-meta-modern">
                        <span className="article-category-modern">
                          {article.category_name || article.category}
                        </span>
                        <span className="article-source-modern">{article.source}</span>
                      </div>
                      <h3 className="article-title-modern">{article.title}</h3>
                      {article.summary && (
                        <p className="article-summary-modern">
                          {article.summary.length > 150 
                            ? article.summary.substring(0, 150) + '...' 
                            : article.summary}
                        </p>
                      )}
                      <div className="article-footer-modern">
                        <div className="article-footer-left">
                          <span className="article-date-modern">
                            {article.published_date
                              ? new Date(article.published_date).toLocaleDateString('vi-VN')
                              : article.created_at
                              ? new Date(article.created_at).toLocaleDateString('vi-VN')
                              : 'N/A'}
                          </span>
                          {article.content && (
                            <span className="article-reading-time-modern">
                              ⏱️ {formatReadingTime(estimateReadingTime(article.content))}
                            </span>
                          )}
                        </div>
                        <span className="article-views-modern">
                          👁️ {article.view_count || 0}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'tips' && (
              <div className="shopping-tips-grid-modern">
                {tips.map((tip) => (
                  <div
                    key={tip.id}
                    className="shopping-tip-card-modern"
                    onClick={() => handleItemClick(tip, 'tip')}
                  >
                    <div className="tip-icon-modern">{tip.icon || '💡'}</div>
                    <div className="tip-content-modern">
                      <div className="tip-category-modern">{tip.category}</div>
                      <h3 className="tip-title-modern">{tip.title}</h3>
                      <p className="tip-content-text-modern">
                        {tip.content.length > 200 
                          ? tip.content.substring(0, 200) + '...' 
                          : tip.content}
                      </p>
                      <div className="tip-footer-modern">
                        <span className="tip-reading-time-modern">
                          ⏱️ {formatReadingTime(estimateReadingTime(tip.content))}
                        </span>
                        <span className="tip-views-modern">👁️ {tip.view_count || 0}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'knowledge' && (
              <div className="shopping-articles-grid-modern">
                {knowledgeArticles.map((article) => (
                  <div
                    key={article.id}
                    className="shopping-article-card-modern"
                    onClick={() => handleItemClick(article, 'knowledge')}
                  >
                    {article.image_url && (
                      <div className="article-image-wrapper-modern">
                        <img 
                          src={article.image_url} 
                          alt={article.title} 
                          className="article-image-modern"
                          onError={(e) => {
                            e.target.style.display = 'none'
                          }}
                        />
                      </div>
                    )}
                    {article.is_featured && (
                      <div className="featured-badge-modern">⭐ Nổi bật</div>
                    )}
                    <div className="article-content-modern">
                      <div className="article-meta-modern">
                        <span className="article-category-modern">{article.category}</span>
                        <span className="article-type-modern">{article.article_type}</span>
                      </div>
                      <h3 className="article-title-modern">{article.title}</h3>
                      {article.summary && (
                        <p className="article-summary-modern">
                          {article.summary.length > 150 
                            ? article.summary.substring(0, 150) + '...' 
                            : article.summary}
                        </p>
                      )}
                      <div className="article-footer-modern">
                        <div className="article-footer-left">
                          {article.author && (
                            <span className="article-author-modern">✍️ {article.author}</span>
                          )}
                          {article.content && (
                            <span className="article-reading-time-modern">
                              ⏱️ {formatReadingTime(estimateReadingTime(article.content))}
                            </span>
                          )}
                        </div>
                        <span className="article-views-modern">
                          👁️ {article.view_count || 0} ❤️ {article.like_count || 0}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="pagination-modern">
                <button
                  onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                  className="pagination-btn-modern"
                >
                  ← Trước
                </button>
                <span className="pagination-info-modern">
                  Trang {currentPage} / {totalPages}
                </span>
                <button
                  onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                  disabled={currentPage === totalPages}
                  className="pagination-btn-modern"
                >
                  Sau →
                </button>
              </div>
            )}
          </>
        )}

        {/* Detail Modal */}
        {selectedItem && (
          <div className="article-modal-overlay-modern" onClick={handleCloseModal}>
            <div className="article-modal-content-modern" onClick={(e) => e.stopPropagation()}>
              <button className="article-modal-close-modern" onClick={handleCloseModal}>✕</button>
              
              {loadingItem ? (
                <div className="article-modal-loading">
                  <Skeleton count={3} height={100} />
                </div>
              ) : (
                <>
                  {selectedItem.image_url && (
                    <img 
                      src={selectedItem.image_url} 
                      alt={selectedItem.title} 
                      className="article-modal-image-modern"
                      onError={(e) => {
                        e.target.style.display = 'none'
                      }}
                    />
                  )}
                  
                  <div className="article-modal-header-modern">
                    <div className="article-modal-meta-modern">
                      <span className="article-modal-category-modern">
                        {selectedItem.category}
                      </span>
                      {selectedItem.type === 'article' && (
                        <span className="article-modal-source-modern">
                          {selectedItem.source}
                        </span>
                      )}
                      {selectedItem.type === 'knowledge' && selectedItem.article_type && (
                        <span className="article-modal-type-modern">
                          {selectedItem.article_type}
                        </span>
                      )}
                      {(selectedItem.published_date || selectedItem.created_at) && (
                        <span className="article-modal-date-modern">
                          {selectedItem.published_date
                            ? new Date(selectedItem.published_date).toLocaleDateString('vi-VN')
                            : selectedItem.created_at
                            ? new Date(selectedItem.created_at).toLocaleDateString('vi-VN')
                            : 'N/A'}
                        </span>
                      )}
                      {selectedItem.content && (
                        <span className="article-modal-reading-time-modern">
                          ⏱️ {formatReadingTime(estimateReadingTime(selectedItem.content))}
                        </span>
                      )}
                    </div>
                    <h2 className="article-modal-title-modern">{selectedItem.title}</h2>
                  </div>

                  <div className="article-modal-body-modern">
                    {selectedItem.type === 'tip' && selectedItem.icon && (
                      <div className="tip-modal-icon-modern">{selectedItem.icon}</div>
                    )}
                    
                    {selectedItem.summary && (
                      <div className="article-modal-summary-modern">
                        <strong>Tóm tắt:</strong> {selectedItem.summary}
                      </div>
                    )}
                    
                    {selectedItem.content && (
                      <div className="article-modal-content-text-modern">
                        {selectedItem.content.split('\n').map((para, idx) => (
                          para.trim() && <p key={idx}>{para}</p>
                        ))}
                      </div>
                    )}

                    {selectedItem.type === 'knowledge' && selectedItem.author && (
                      <div className="article-modal-author-modern">
                        <strong>Tác giả:</strong> {selectedItem.author}
                      </div>
                    )}

                    {/* Share Buttons */}
                    <div className="article-modal-share-modern">
                      <div className="share-label">Chia sẻ:</div>
                      <div className="share-buttons-modern">
                        <button
                          onClick={() => handleShare('facebook')}
                          className="share-btn-modern share-facebook"
                          title="Chia sẻ lên Facebook"
                        >
                          📘 Facebook
                        </button>
                        <button
                          onClick={() => handleShare('twitter')}
                          className="share-btn-modern share-twitter"
                          title="Chia sẻ lên Twitter"
                        >
                          🐦 Twitter
                        </button>
                        <button
                          onClick={() => handleShare('linkedin')}
                          className="share-btn-modern share-linkedin"
                          title="Chia sẻ lên LinkedIn"
                        >
                          💼 LinkedIn
                        </button>
                        <button
                          onClick={() => handleShare('copy')}
                          className={`share-btn-modern share-copy ${copiedLink ? 'copied' : ''}`}
                          title="Sao chép link"
                        >
                          {copiedLink ? '✓ Đã copy' : '🔗 Copy Link'}
                        </button>
                      </div>
                    </div>

                    {/* Related Articles */}
                    {relatedArticles.length > 0 && (
                      <div className="article-modal-related-modern">
                        <h3 className="related-title-modern">📚 Bài viết liên quan</h3>
                        {loadingRelated ? (
                          <div className="related-loading">
                            <Skeleton count={3} height={120} />
                          </div>
                        ) : (
                          <div className="related-articles-grid-modern">
                            {relatedArticles.map((related) => (
                              <div
                                key={related.id}
                                className="related-article-card-modern"
                                onClick={() => {
                                  handleCloseModal()
                                  setTimeout(() => handleItemClick(related, related.type), 100)
                                }}
                              >
                                {related.image_url && (
                                  <div className="related-article-image-modern">
                                    <img 
                                      src={related.image_url} 
                                      alt={related.title}
                                      onError={(e) => e.target.style.display = 'none'}
                                    />
                                  </div>
                                )}
                                <div className="related-article-content-modern">
                                  <div className="related-article-category-modern">{related.category}</div>
                                  <h4 className="related-article-title-modern">{related.title}</h4>
                                  {(related.summary || related.content) && (
                                    <p className="related-article-summary-modern">
                                      {((related.summary || related.content) || '').length > 80 
                                        ? (related.summary || related.content).substring(0, 80) + '...' 
                                        : (related.summary || related.content)}
                                    </p>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}

                    <div className="article-modal-footer-modern">
                      {selectedItem.source_url && (
                        <a
                          href={selectedItem.source_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="btn-primary-modern"
                        >
                          Đọc bài gốc →
                        </a>
                      )}
                    </div>
                  </div>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </ErrorBoundary>
  )
}
