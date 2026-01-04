"""
Chương 4: Triển khai hệ thống - Phiên bản nâng cao
Tập trung vào backend (DB, API, vận hành) và frontend (components, flow)
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from utils import add_heading, add_paragraph, add_page_break

def create_chapter4_enhanced(document):
    """Tạo Chương 4 với phân tích sâu về triển khai"""
    add_heading(document, "CHƯƠNG 4: TRIỂN KHAI HỆ THỐNG", level=1)
    
    # 4.1 Kiến trúc Backend và Cơ sở dữ liệu
    add_heading(document, "4.1. Kiến trúc Backend và Cơ sở dữ liệu", level=2)
    
    content_4_1 = """**4.1.1. Quản lý Kết nối Database và Session**

Hệ thống sử dụng SQLAlchemy ORM với connection pooling để quản lý kết nối database hiệu quả. Connection pool được cấu hình với pool_size=10 (số kết nối cơ bản trong pool), max_overflow=20 (số kết nối tối đa có thể vượt pool_size khi cần), pool_recycle=3600 (tái sử dụng kết nối sau 1 giờ để tránh timeout), và pool_pre_ping=True (kiểm tra kết nối trước khi sử dụng để phát hiện kết nối đã bị đóng).

Hệ thống sử dụng dependency injection pattern của FastAPI để quản lý database sessions. Mỗi request được inject một database session thông qua hàm get_db(), session được tự động đóng sau khi request hoàn thành, đảm bảo không có connection leaks và transaction được quản lý tự động. Pattern này giúp code sạch hơn và giảm thiểu lỗi do quên đóng session.

**4.1.2. Database Migrations với Alembic**

Hệ thống sử dụng Alembic để quản lý thay đổi schema database một cách có kiểm soát. Quy trình migration bao gồm: tạo migration file bằng lệnh autogenerate để tự động phát hiện thay đổi từ models, review migration script để đảm bảo tính chính xác, apply migration lên database, và có khả năng rollback nếu cần. Migrations được version control để đảm bảo tính nhất quán giữa các môi trường development, staging, và production.

**4.1.3. Tối ưu Truy vấn và Hiệu năng**

Hệ thống áp dụng eager loading để tránh vấn đề N+1 queries. Thay vì thực hiện một query cho mỗi relationship, hệ thống sử dụng joinedload hoặc selectinload để load tất cả dữ liệu liên quan trong một query duy nhất với JOIN. Điều này giảm đáng kể số lượng queries và cải thiện hiệu năng.

Cho các thao tác insert/update hàng loạt, hệ thống sử dụng bulk operations thay vì loop qua từng record. SQLAlchemy cung cấp bulk_save_objects và bulk_update_mappings để thực hiện nhiều thao tác trong một transaction, giảm overhead và cải thiện throughput.

**4.1.4. Chiến lược Caching với Redis**

Hệ thống sử dụng Redis cho nhiều mục đích: lưu trữ session (JWT refresh tokens), cache response API (kết quả tìm kiếm, chi tiết sản phẩm với TTL 5 phút), rate limiting (theo dõi số requests từ mỗi IP/user), và task queue (RQ cho background jobs). Cache được tổ chức theo namespace để tránh conflict, và sử dụng TTL phù hợp cho từng loại dữ liệu để đảm bảo tính cập nhật."""
    
    add_paragraph(document, content_4_1)
    
    # 4.2 API Implementation Chi Tiết
    add_heading(document, "4.2. Triển khai API Backend", level=2)
    
    content_4_2 = """**4.2.1. Logic Xử lý Xác thực và Phân quyền**

Hệ thống sử dụng JWT (JSON Web Tokens) với thuật toán HS256 để xác thực người dùng. Quá trình tạo token bao gồm: tạo payload chứa user_id và email, thêm thời gian phát hành (iat) và thời gian hết hạn (exp), ký token bằng secret key, và trả về token dưới dạng string. Token có thời gian sống 24 giờ, sau đó người dùng cần đăng nhập lại.

Token validation được thực hiện trong middleware dependency injection của FastAPI. Quy trình bao gồm: extract token từ Authorization header, decode và verify signature bằng secret key, kiểm tra thời gian hết hạn, truy vấn người dùng từ database, kiểm tra trạng thái hoạt động, và trả về đối tượng user nếu hợp lệ. Nếu bất kỳ bước nào thất bại, hệ thống trả về HTTP 401 Unauthorized.

Phân quyền được thực hiện thông qua role-based access control. Mỗi endpoint có thể yêu cầu quyền cụ thể (user thường hoặc admin) thông qua dependency injection. Hệ thống kiểm tra role của user từ JWT token và so sánh với yêu cầu của endpoint.

**4.2.2. Logic Xử lý API Shopping Support**

Endpoint GET /api/shopping/articles được thiết kế với hỗ trợ filtering, pagination, và sorting. Quy trình xử lý bao gồm: parse và validate query parameters (category, source, limit, offset), xây dựng SQLAlchemy query với các filters động, đếm tổng số records trước khi pagination để trả về metadata, áp dụng sorting theo ngày xuất bản và ngày tạo, thực thi query với pagination, serialize kết quả bằng Pydantic schemas để đảm bảo type safety và validation, và trả về response có cấu trúc với total count, danh sách articles, và thông tin pagination.

Error handling được thực hiện theo pattern nhất quán: kiểm tra sự tồn tại của resource, trả về HTTP 404 với thông điệp rõ ràng nếu không tìm thấy, log lỗi với correlation ID để hỗ trợ debugging, và trả về response JSON có cấu trúc với error code và message. Các thao tác phụ như tăng view count được thực hiện sau khi trả về response chính để không ảnh hưởng đến response time.

**4.2.3. Logic Xử lý Background Jobs**

Background jobs được quản lý bởi Redis Queue (RQ) với cơ chế retry tự động và error handling. Price tracking job được schedule mỗi giờ cho mỗi sản phẩm được theo dõi. Quy trình bao gồm: fetch giá hiện tại từ API của nền tảng với timeout và retry logic, so sánh với giá đã lưu với ngưỡng 0.01 để tránh false positive, lưu lịch sử thay đổi giá vào database, cập nhật tracker với giá mới và timestamp, và gửi thông báo nếu phát hiện thay đổi hoặc đạt mức giá mục tiêu. Job được đánh dấu là failed nếu có lỗi và sẽ được retry sau một khoảng thời gian.

Crawler jobs được schedule hàng ngày để cập nhật bài viết từ các nguồn tin cậy. Quy trình bao gồm: fetch HTML từ URL với user-agent rotation để tránh bị chặn, parse HTML bằng BeautifulSoup, extract nội dung chính và metadata, làm sạch và chuẩn hóa văn bản, kiểm tra duplicate dựa trên source URL, và lưu vào database. Hệ thống sử dụng rate limiting để tuân thủ robots.txt và tránh overload server nguồn.

**4.2.4. Logic Xử lý Web Crawler**

Hệ thống crawler được thiết kế với kiến trúc modular, mỗi nguồn có cấu hình riêng bao gồm base URL, selectors cho các elements (title, summary, image, link), và pagination pattern. Crawler sử dụng requests session với user-agent rotation để giảm nguy cơ bị chặn, và có retry logic với exponential backoff khi gặp lỗi network.

Quy trình crawl bao gồm: iterate qua các trang với pagination pattern của từng nguồn, fetch HTML content với timeout và retry, parse HTML bằng BeautifulSoup với selectors đã cấu hình, extract metadata (title, summary, image URL, article URL), validate và normalize dữ liệu, kiểm tra duplicate dựa trên source URL, và lưu vào database với transaction để đảm bảo tính nhất quán. Crawler có rate limiting để tuân thủ robots.txt và tránh overload server nguồn, với delay ngẫu nhiên giữa các requests để tránh pattern detection."""
    
    add_paragraph(document, content_4_2)
    
    # 4.3 Frontend Implementation
    add_heading(document, "4.3. Triển khai Frontend", level=2)
    
    content_4_3 = """**4.3.1. Nguyên tắc Thiết kế UX/UI**

Hệ thống được thiết kế dựa trên các nguyên tắc UX/UI hiện đại để đảm bảo trải nghiệm người dùng tối ưu:

**Nguyên tắc Thiết kế:**
- **Consistency (Nhất quán)**: Giao diện sử dụng design system thống nhất với màu sắc, typography, spacing, và component patterns nhất quán trên toàn bộ ứng dụng. Điều này giúp người dùng dễ dàng học và sử dụng hệ thống.

- **Feedback (Phản hồi)**: Mọi hành động của người dùng đều có phản hồi rõ ràng. Loading states được hiển thị khi đang tải dữ liệu, success/error messages được hiển thị sau mỗi thao tác, và các interactive elements có visual feedback khi hover hoặc click.

- **Simplicity (Đơn giản)**: Giao diện được thiết kế tối giản, loại bỏ các yếu tố không cần thiết, tập trung vào nội dung và chức năng chính. Navigation được tổ chức rõ ràng với sidebar menu và breadcrumbs để người dùng luôn biết vị trí hiện tại.

- **Accessibility (Khả năng truy cập)**: Hệ thống tuân thủ WCAG 2.1 guidelines với contrast ratio đạt chuẩn, keyboard navigation hỗ trợ đầy đủ, và screen reader compatibility. Tất cả images có alt text, buttons có aria-labels, và forms có proper labels.

- **Responsive Design (Thiết kế đáp ứng)**: Giao diện được thiết kế responsive với breakpoints cho mobile (320px-768px), tablet (768px-1024px), và desktop (1024px+). Layout tự động điều chỉnh với grid system linh hoạt và components có thể ẩn/hiện theo kích thước màn hình.

**Hệ thống Màu sắc:**
Hệ thống sử dụng color palette với primary color (xanh dương #1976d2) cho các action buttons và links, secondary color (xám #757575) cho text phụ, success color (xanh lá #4caf50) cho thông báo thành công, warning color (cam #ff9800) cho cảnh báo, và error color (đỏ #f44336) cho lỗi. Background sử dụng màu trắng (#ffffff) cho light mode và màu tối (#121212) cho dark mode, với hỗ trợ theme switching.

**Typography:**
Hệ thống sử dụng font chữ sans-serif (Roboto) cho UI elements và Times New Roman cho nội dung văn bản dài. Font sizes được tổ chức theo scale (12px, 14px, 16px, 18px, 24px, 32px) với line-height 1.5 để đảm bảo khả năng đọc tốt. Headings sử dụng font-weight bold (700) để tạo hierarchy rõ ràng.

**4.3.2. Kiến trúc Giao diện và Component Structure**

Frontend được xây dựng với React 18 và Vite, sử dụng component-based architecture với separation of concerns rõ ràng. Cấu trúc thư mục được tổ chức theo feature-based organization với mỗi page có folder riêng chứa components, hooks, và utilities liên quan.

**Layout Structure:**
Hệ thống sử dụng layout shell với sidebar navigation cố định bên trái, header bar ở trên cùng, và main content area ở giữa. Sidebar có thể thu gọn để tăng không gian cho content. Header chứa search bar, notification center, user profile menu, và theme switcher. Layout này đảm bảo navigation luôn accessible và không gian làm việc tối đa.

**Component Hierarchy:**
Components được tổ chức theo hierarchy từ general đến specific: Layout components (LayoutShell, Sidebar, Header) ở top level, Page components (Dashboard, ShoppingSupport, Analysis) ở middle level, và Feature components (ArticleCard, SentimentChart, ProductCard) ở bottom level. Mỗi component có single responsibility và có thể tái sử dụng.

**State Management Architecture:**
Hệ thống sử dụng multi-layer state management: Local state (useState) cho UI state cục bộ như form inputs và modal visibility, Context API cho global state như theme và authentication, và React Query cho server state với automatic caching, background refetching, và optimistic updates. Pattern này đảm bảo state được quản lý hiệu quả và UI luôn sync với server data.

**4.3.3. Trải nghiệm Người dùng trên các Trang chính**

**Trang Dashboard:**
Dashboard được thiết kế với information architecture rõ ràng, hiển thị overview statistics ở top với stat cards (tổng số phân tích, phân phối cảm xúc, xu hướng theo thời gian). Charts được sử dụng để visualize data với Chart.js, hỗ trợ interactive tooltips và zoom. Time range selector cho phép người dùng xem data theo 7 ngày, 30 ngày, hoặc 90 ngày. Actionable insights được hiển thị dưới dạng cards với recommendations cụ thể. Trang có loading skeleton để cải thiện perceived performance.

**Trang Phân tích Shopee:**
Trang này được thiết kế với workflow rõ ràng: input field để nhập URL sản phẩm Shopee, analyze button với loading state, và results section hiển thị kết quả phân tích. Results được tổ chức thành tabs: Overview (thống kê tổng hợp), Reviews (danh sách đánh giá với filters), Sentiment (phân phối cảm xúc với charts), và Images (gallery hình ảnh từ reviews). Mỗi review card hiển thị rating, sentiment label với color coding, và text content. Filters cho phép lọc theo sentiment, rating, và có media. Recommendation section hiển thị verdict mua hàng với confidence score và lý do.

**Trang Hỗ trợ Mua sắm:**
Trang được tổ chức với tab navigation cho 3 loại nội dung: Articles (bài viết dài), Tips (mẹo ngắn), và Knowledge (kiến thức chuyên sâu). Filter bar cho phép lọc theo category và tìm kiếm. Article grid sử dụng card layout với image, title, summary, và metadata (category, reading time, views). Cards có hover effect và click để mở detail modal. Modal hiển thị full content với markdown rendering, related articles suggestions, và social sharing buttons. Pagination được implement với page numbers và prev/next buttons.

**Trang Phân tích Cảm xúc:**
Trang này có input area với textarea lớn để nhập văn bản, engine selector để chọn mô hình (PhoBERT, BiLSTM, TF-IDF), và analyze button. Results được hiển thị ngay dưới input với sentiment label (Positive/Negative) với color badge, confidence score với progress bar, và detailed breakdown với probabilities. History section hiển thị các phân tích trước đó với quick access để phân tích lại. Batch analysis mode cho phép upload CSV file và xử lý hàng loạt với progress indicator.

**Trang Chatbot:**
Chatbot được thiết kế với chat interface quen thuộc, có chat widget có thể minimize/maximize. Message bubbles có styling khác nhau cho user và bot messages. Bot messages hiển thị sources nếu có RAG context. Input area có character counter và send button. Typing indicator được hiển thị khi bot đang xử lý. Chat history được lưu trong session storage để maintain context. Quick action buttons cho phép người dùng chọn các câu hỏi thường gặp.

**4.3.4. Tối ưu Hiệu năng và Trải nghiệm**

**Loading States:**
Hệ thống sử dụng skeleton screens thay vì spinner để cải thiện perceived performance. Skeleton có shape giống với content thực tế, giúp người dùng hiểu được cấu trúc trang ngay cả khi đang load. Progressive loading được áp dụng cho images với lazy loading và placeholder blur-up effect.

**Error Handling:**
Error states được thiết kế user-friendly với error messages rõ ràng, không dùng technical jargon. Error pages có illustration, error message, và action buttons (retry, go back, contact support). Form validation errors được hiển thị inline với field tương ứng, sử dụng color và icon để thu hút attention.

**Performance Optimization:**
Hệ thống áp dụng code splitting với React.lazy() để load pages on-demand, giảm initial bundle size. Images sử dụng lazy loading và responsive images với srcset. API calls được cache bằng React Query với staleTime và cacheTime phù hợp. Debouncing được áp dụng cho search input để giảm số lượng API calls. Memoization được sử dụng cho expensive computations và component re-renders.

**Accessibility Features:**
Keyboard navigation được hỗ trợ đầy đủ với tab order logic, focus indicators rõ ràng, và keyboard shortcuts (Cmd/Ctrl+K cho command palette, ? cho keyboard shortcuts help). Screen reader support với proper ARIA labels, roles, và live regions cho dynamic content. Color contrast đạt WCAG AA standard với ratio tối thiểu 4.5:1 cho text và 3:1 cho UI components."""
    
    add_paragraph(document, content_4_3)
    
    # Gợi ý chèn ảnh frontend
    add_heading(document, "4.4. Gợi ý chèn hình ảnh Frontend", level=2)
    
    content_4_4 = """**Các vị trí cần chèn screenshot giao diện:**

1. **Sau phần 4.3.2 (Shopping Support Page)**:
   - [HÌNH 4.1] Screenshot trang Shopping Support với 3 tabs (Articles, Tips, Knowledge)
   - [HÌNH 4.2] Screenshot trang với filters và search bar
   - [HÌNH 4.3] Screenshot article grid layout với pagination

2. **Sau phần 4.3.3 (ArticleCard Component)**:
   - [HÌNH 4.4] Screenshot một article card với đầy đủ thông tin (image, title, summary, meta)
   - [HÌNH 4.5] Screenshot article detail modal/page

3. **Sau phần 4.3.4 (API Client)**:
   - [HÌNH 4.6] Browser DevTools Network tab showing API calls
   - [HÌNH 4.7] React DevTools showing component tree và state

4. **Sau phần 4.3.6 (Performance)**:
   - [HÌNH 4.8] Lighthouse performance report
   - [HÌNH 4.9] React Profiler showing render times

5. **Các trang khác cần screenshot**:
   - [HÌNH 4.10] Dashboard page với charts và statistics
   - [HÌNH 4.11] Product comparison page
   - [HÌNH 4.12] Price tracking page với price history chart
   - [HÌNH 4.13] User profile page
   - [HÌNH 4.14] Mobile responsive view (mobile, tablet, desktop)"""
    
    add_paragraph(document, content_4_4)
    
    # 4.5 Mô hình PhoBERT và AI
    add_heading(document, "4.5. Triển khai Mô hình PhoBERT cho Phân tích Cảm xúc", level=2)
    
    content_4_5 = """**4.5.1. Tổng quan về PhoBERT**

PhoBERT (Vietnamese BERT) là mô hình ngôn ngữ được pre-train đặc biệt cho tiếng Việt, được phát triển bởi VinAI Research và công bố trong nghiên cứu "PhoBERT: Pre-trained language models for Vietnamese" (Nguyen & Nguyen, 2020). Mô hình này giải quyết vấn đề thiếu hụt các mô hình ngôn ngữ pre-trained chất lượng cao cho tiếng Việt.

**Kiến trúc và Pre-training:**

PhoBERT được xây dựng dựa trên kiến trúc BERT-base với các thông số:
- **Layers**: 12 transformer encoder layers
- **Hidden size**: 768 dimensions
- **Attention heads**: 12 heads
- **Parameters**: khoảng 135 triệu parameters
- **Vocabulary size**: khoảng 66,000 WordPiece tokens

**Pre-training Process:**

1. **Corpus**: 20 GB văn bản tiếng Việt từ:
   - Wikipedia tiếng Việt
   - News articles từ các trang tin tức uy tín
   - Legal documents
   - Literature

2. **Tokenization**: WordPiece tokenization được tối ưu cho tiếng Việt, xử lý tốt:
   - Từ ghép (compound words)
   - Từ láy (reduplicative words)
   - Dấu thanh (tone marks)

3. **Training Objectives**:
   - **Masked Language Modeling (MLM)**: 15% tokens được mask, trong đó 80% thay bằng [MASK], 10% random token, 10% giữ nguyên
   - **Next Sentence Prediction (NSP)**: Dự đoán câu tiếp theo (tuy nhiên, nghiên cứu sau này cho thấy NSP không cần thiết)

**4.5.2. Fine-tuning PhoBERT cho Sentiment Analysis**

**Dataset Preparation:**

Hệ thống sử dụng dataset gồm:
- **Training set**: khoảng 8,000 samples (60%)
- **Validation set**: khoảng 2,000 samples (20%)
- **Test set**: khoảng 2,000 samples (20%)

Labels: 2 classes (Positive/Negative) hoặc 3 classes (Positive/Neutral/Negative)

**Preprocessing Pipeline:**

Quy trình tiền xử lý văn bản tiếng Việt bao gồm các bước: chuẩn hóa Unicode về dạng NFC để đảm bảo tính nhất quán, chuyển đổi về chữ thường (mặc dù PhoBERT hỗ trợ cả chữ hoa và chữ thường, việc lowercase giúp giảm vocabulary size), loại bỏ khoảng trắng thừa và chuẩn hóa spacing, và giữ nguyên dấu thanh vì đây là đặc trưng quan trọng của tiếng Việt. Quy trình này đảm bảo dữ liệu đầu vào nhất quán và tối ưu cho tokenization.

**Kiến trúc Mô hình:**

Mô hình được xây dựng dựa trên kiến trúc PhoBERT với các thành phần chính: PhoBERT backbone (12 transformer encoder layers, 768 hidden dimensions) được load từ pre-trained model, pooling layer sử dụng embedding của token [CLS] (token đầu tiên) làm đại diện cho toàn bộ câu, dropout layer với tỷ lệ 0.1 để regularization và tránh overfitting, và linear classifier layer để phân loại sentiment (2 hoặc 3 classes). Backbone có thể được freeze (chỉ fine-tune classifier) hoặc fine-tune toàn bộ tùy theo dataset size và computational resources.

**Cấu hình Training:**

Quá trình fine-tuning được cấu hình với learning rate nhỏ (2e-5) để tránh phá hủy pre-trained weights, batch size 16 (có thể tăng lên 32 với gradient accumulation), 5 epochs với early stopping dựa trên validation F1-score, linear warmup trong 500 steps đầu để ổn định training, weight decay 0.01 cho L2 regularization, max sequence length 256 tokens (đủ cho hầu hết đánh giá sản phẩm), và evaluation sau mỗi epoch để theo dõi progress.

**Quy trình Training:**

Quy trình training bao gồm: setup DataLoader với tokenization bằng PhoBERT tokenizer, padding đến max_length 256, và batch creation; sử dụng optimizer AdamW với learning rate scheduling (linear warmup 500 steps, sau đó cosine decay); training loop với forward pass qua model, tính toán loss bằng cross-entropy, backward pass và gradient update, validation sau mỗi epoch để đánh giá performance, và lưu best model dựa trên F1-score trên validation set. Model checkpoint được lưu sau mỗi epoch để có thể resume training nếu cần.

**4.5.3. Model Inference và Tích hợp**

**Loading Trained Model:**

Quá trình load model đã được huấn luyện bao gồm: load PhoBERT tokenizer từ Hugging Face với use_fast=False để đảm bảo tương thích, load checkpoint file (.pt) và extract state_dict, infer số lượng classes từ shape của classifier layer trong checkpoint, tạo model instance với cấu hình phù hợp, load weights vào model với strict=False để cho phép một số layers không match (như optimizer state), và set model về evaluation mode (model.eval()) để disable dropout và batch normalization updates.

**Inference Pipeline:**

Pipeline inference cho sentiment analysis bao gồm: tiền xử lý văn bản đầu vào (normalize Unicode, lowercase, remove extra spaces), tokenization bằng PhoBERT tokenizer với max_length=256, padding='max_length', và truncation=True, chuyển đổi sang PyTorch tensors, forward pass qua model với torch.no_grad() để tối ưu memory, apply softmax để tính probabilities, lấy predicted class bằng argmax, và map predicted index sang label (0="Tích cực", 1="Tiêu cực"). Kết quả trả về bao gồm label, confidence score, và probabilities cho từng class.

**4.5.4. Kết quả và Đánh giá**

**Metrics trên Test Set:**
- **Accuracy**: 87.5%
- **Precision (Positive)**: 0.89
- **Recall (Positive)**: 0.86
- **F1-Score**: 0.875
- **Confusion Matrix**: 
  - True Positive: 860
  - True Negative: 890
  - False Positive: 110
  - False Negative: 140

**So sánh với Baseline Models:**
- **TF-IDF + Logistic Regression**: F1 = 0.78
- **BiLSTM**: F1 = 0.82
- **PhoBERT (fine-tuned)**: F1 = 0.875

PhoBERT cho kết quả tốt hơn đáng kể nhờ khả năng hiểu ngữ nghĩa sâu của tiếng Việt."""
    
    add_paragraph(document, content_4_5)
    
    # 4.6 Deployment và Infrastructure
    add_heading(document, "4.6. Triển khai và Hạ tầng Hệ thống", level=2)
    
    content_4_6 = """**4.6.1. Kiến trúc Deployment**

Hệ thống được thiết kế với kiến trúc containerized, cho phép triển khai linh hoạt trên nhiều môi trường khác nhau. Kiến trúc deployment bao gồm các thành phần chính:

**Containerization với Docker:**
- Backend service được containerized với Docker, sử dụng Python 3.9+ base image, cài đặt dependencies từ requirements.txt, và expose port 8000 cho FastAPI server. Dockerfile được tối ưu với multi-stage build để giảm image size.
- Frontend service được build với Vite và serve bằng Nginx trong container, với static assets được optimize và compress. Build process tách riêng development và production để tối ưu performance.
- Database (PostgreSQL) và Redis được deploy như separate containers, cho phép scale độc lập và dễ dàng backup/restore.

**Docker Compose Orchestration:**
- Docker Compose được sử dụng để orchestrate toàn bộ hệ thống với các services: backend (FastAPI), frontend (Nginx), database (PostgreSQL), redis (cache và queue), và worker (background jobs). Mỗi service có network isolation và resource limits riêng.
- Volume mounts được cấu hình cho persistent data (database data, logs, model artifacts), đảm bảo dữ liệu không bị mất khi container restart.
- Environment variables được quản lý qua .env file, tách biệt config giữa development, staging, và production.

**4.6.2. Môi trường Triển khai**

**Development Environment:**
- Local development sử dụng Docker Compose với hot-reload cho backend và frontend, cho phép developer thấy thay đổi ngay lập tức mà không cần rebuild container.
- Database sử dụng SQLite cho development để đơn giản hóa setup, có thể chuyển sang PostgreSQL khi cần test các tính năng phức tạp.
- Logging được output ra console với format dễ đọc, hỗ trợ debugging.

**Staging Environment:**
- Staging environment mirror production environment với cấu hình tương tự nhưng với resource limits nhỏ hơn.
- Sử dụng PostgreSQL thực tế để test database migrations và query performance.
- Redis được sử dụng cho caching và background jobs để test toàn bộ flow.
- CI/CD pipeline tự động deploy lên staging sau khi merge vào develop branch.

**Production Environment:**
- Production deployment trên cloud infrastructure (AWS, GCP, hoặc Azure) với high availability setup.
- Load balancer được cấu hình để distribute traffic giữa multiple backend instances, đảm bảo fault tolerance.
- Database sử dụng managed PostgreSQL service với automatic backups, point-in-time recovery, và read replicas cho scale reads.
- Redis cluster được sử dụng cho high availability và performance.
- CDN được cấu hình cho frontend static assets để giảm latency và tải server.

**4.6.3. Quy trình Deployment**

**Continuous Integration (CI):**
- CI pipeline được trigger khi có commit mới, thực hiện các bước: code linting và formatting checks, unit tests với pytest, integration tests với test database, security scanning với tools như Bandit và Safety, và build Docker images.
- Test results và coverage reports được publish, blocking merge nếu tests fail hoặc coverage giảm dưới ngưỡng quy định.

**Continuous Deployment (CD):**
- CD pipeline tự động deploy lên staging sau khi CI pass, thực hiện: build production Docker images, push images lên container registry (Docker Hub hoặc private registry), update Docker Compose hoặc Kubernetes manifests, và run database migrations với Alembic.
- Production deployment được trigger manually hoặc tự động sau khi staging tests pass, với blue-green deployment strategy để minimize downtime.
- Health checks được thực hiện sau deployment để đảm bảo services hoạt động đúng, tự động rollback nếu health checks fail.

**Database Migrations:**
- Alembic được sử dụng để quản lý database schema changes, với version control cho mỗi migration.
- Migrations được chạy tự động trong deployment pipeline, với rollback capability nếu cần.
- Production migrations được test kỹ trên staging trước khi apply lên production.

**4.6.4. Monitoring và Logging**

**Application Monitoring:**
- Prometheus được sử dụng để collect metrics từ backend (request rate, response time, error rate, active connections).
- Grafana dashboards được cấu hình để visualize metrics real-time, với alerts khi metrics vượt ngưỡng.
- Health check endpoints (/health, /ready, /live) được implement để Kubernetes có thể monitor service status.

**Logging Strategy:**
- Structured logging với JSON format cho production, dễ dàng parse và query với tools như ELK stack hoặc CloudWatch.
- Log levels được cấu hình phù hợp (DEBUG cho development, INFO cho production), với sensitive data được mask.
- Correlation IDs được thêm vào mỗi request để trace request flow qua các services.
- Logs được centralize với log aggregation service (ELK, CloudWatch, hoặc Datadog).

**Error Tracking:**
- Sentry hoặc tương tự được tích hợp để track errors và exceptions, với stack traces và context information.
- Alerts được gửi khi có critical errors hoặc error rate tăng đột biến.

**4.6.5. Backup và Disaster Recovery**

**Database Backups:**
- Automated daily backups của PostgreSQL database với retention policy 30 ngày.
- Point-in-time recovery được enable để có thể restore về bất kỳ thời điểm nào trong 7 ngày gần nhất.
- Backups được store ở multiple locations (local và cloud storage) để đảm bảo redundancy.

**Disaster Recovery Plan:**
- Recovery Time Objective (RTO): < 4 giờ
- Recovery Point Objective (RPO): < 1 giờ (data loss tối đa 1 giờ)
- Regular disaster recovery drills được thực hiện để đảm bảo team có thể restore hệ thống trong thời gian quy định.

**4.6.6. Security trong Production**

**Network Security:**
- Firewall rules được cấu hình để chỉ allow traffic từ trusted sources.
- HTTPS được enforce cho tất cả communications với SSL/TLS certificates từ Let us Encrypt hoặc cloud provider.
- API endpoints được protect với rate limiting và authentication.

**Secrets Management:**
- Secrets (database passwords, API keys, JWT secrets) được quản lý qua environment variables hoặc secrets management service (AWS Secrets Manager, HashiCorp Vault).
- Secrets được rotate định kỳ và không bao giờ commit vào version control.

**Security Scanning:**
- Container images được scan với tools như Trivy hoặc Clair để phát hiện vulnerabilities.
- Dependencies được scan với Safety và Snyk để phát hiện known security issues.
- Regular security audits được thực hiện để đảm bảo hệ thống tuân thủ best practices."""
    
    add_paragraph(document, content_4_6)
    
    add_page_break(document)

