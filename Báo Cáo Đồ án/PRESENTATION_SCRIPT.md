# Script Thuyết trình Khóa luận Tốt nghiệp
**Đề tài**: Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop

**Thời gian**: 12-17 phút

**Người thuyết trình**: Sinh viên năm 4 - Khoa học Máy tính

---

## PHẦN 1: MỞ ĐẦU (1.5 phút)

Kính thưa các thầy cô trong Hội đồng chấm khóa luận!

Em tên là [Tên sinh viên], sinh viên lớp [Lớp], khoa [Khoa]. Hôm nay, em rất vinh dự được trình bày khóa luận tốt nghiệp của em với đề tài: **"Xây dựng ứng dụng hỗ trợ khách hàng mua sắm qua các nền tảng Shopee, TikTok Shop"**.

Đề tài này được thực hiện dưới sự hướng dẫn của [Tên người hướng dẫn]. Em xin chân thành cảm ơn thầy/cô đã tận tình hướng dẫn, góp ý và hỗ trợ em trong suốt quá trình nghiên cứu và phát triển, từ giai đoạn đề xuất ý tưởng, thiết kế hệ thống, đến triển khai và đánh giá kết quả.

Trong phần trình bày hôm nay, em sẽ trình bày một cách chi tiết về:
- Bối cảnh và vấn đề thực tế mà đề tài giải quyết
- Mục tiêu và phương pháp nghiên cứu
- Kiến trúc hệ thống và công nghệ sử dụng
- Các chức năng chính và cách triển khai
- Kết quả đạt được và đánh giá
- Demo sản phẩm thực tế
- Hạn chế và hướng phát triển

Em kính mong nhận được sự đóng góp ý kiến quý báu của các thầy cô để em có thể hoàn thiện đề tài tốt hơn.

---

## PHẦN 2: GIỚI THIỆU ĐỀ TÀI VÀ VẤN ĐỀ (2.5 phút)

Thưa các thầy cô, thương mại điện tử tại Việt Nam đang phát triển rất mạnh mẽ và đang trở thành một trong những thị trường năng động nhất khu vực Đông Nam Á. Theo báo cáo mới nhất của Hiệp hội Thương mại Điện tử Việt Nam (VECOM), thị trường đạt 16 tỷ USD vào năm 2023, tăng trưởng 25% so với năm trước, và dự kiến đạt 49 tỷ USD vào năm 2025. 

Trong bối cảnh này, các nền tảng như Shopee và TikTok Shop đã trở thành những kênh mua sắm quan trọng, thu hút hàng triệu người dùng. Shopee hiện có hơn 20 triệu người dùng hoạt động hàng tháng tại Việt Nam, trong khi TikTok Shop đang tăng trưởng nhanh chóng với hơn 8 triệu người dùng.

Tuy nhiên, qua khảo sát và nghiên cứu, em nhận thấy người dùng đang gặp nhiều khó khăn trong quá trình mua sắm trực tuyến:

**Thứ nhất**, việc phải chuyển đổi giữa nhiều ứng dụng khác nhau để so sánh giá và tìm kiếm thông tin sản phẩm gây ra sự bất tiện và mất thời gian đáng kể. Theo nghiên cứu của em, một người dùng trung bình phải mở 3-4 ứng dụng khác nhau và mất khoảng 15-20 phút chỉ để so sánh giá của một sản phẩm.

**Thứ hai**, mỗi nền tảng có cấu trúc dữ liệu, định dạng hiển thị, và cách trình bày thông tin khác nhau. Ví dụ, Shopee hiển thị giá với đơn vị "đ", trong khi TikTok Shop có thể hiển thị với format khác. Điều này khiến việc so sánh trở nên khó khăn và dễ nhầm lẫn.

**Thứ ba**, việc theo dõi giá cả thủ công trên nhiều nền tảng là không khả thi, đặc biệt khi người dùng muốn theo dõi nhiều sản phẩm cùng lúc. Điều này dẫn đến việc bỏ lỡ các cơ hội mua hàng với giá tốt, đặc biệt là trong các chương trình khuyến mãi flash sale hoặc giảm giá theo thời gian.

**Thứ tư**, các nền tảng hiện tại chưa cung cấp đủ tính năng cá nhân hóa và gợi ý sản phẩm dựa trên nhu cầu cụ thể của từng người dùng. Hầu hết các gợi ý hiện tại dựa trên lịch sử mua hàng đơn giản, chưa tận dụng được dữ liệu về hành vi tìm kiếm, xem sản phẩm, và đánh giá.

**Thứ năm**, việc phân tích và đánh giá chất lượng sản phẩm dựa trên đánh giá của người dùng khác là một thách thức. Với hàng nghìn đánh giá cho mỗi sản phẩm, người dùng khó có thể đọc và phân tích hết để đưa ra quyết định.

Chính vì vậy, em đã chọn đề tài này để xây dựng một hệ thống tích hợp thông minh, cung cấp các công cụ hỗ trợ giúp người dùng tối ưu hóa trải nghiệm mua sắm, tiết kiệm thời gian, và đưa ra quyết định mua hàng tốt hơn dựa trên dữ liệu và phân tích.

---

## PHẦN 3: MỤC TIÊU VÀ PHƯƠNG PHÁP NGHIÊN CỨU (2 phút)

Về mục tiêu, đề tài hướng tới xây dựng một ứng dụng web tích hợp, toàn diện, cho phép người dùng:

**Mục tiêu 1**: Tìm kiếm và so sánh sản phẩm từ Shopee và TikTok Shop trên một giao diện thống nhất, với khả năng hiển thị kết quả từ cả hai nền tảng song song, chuẩn hóa dữ liệu để so sánh trực tiếp, và cung cấp bảng so sánh trực quan với các tiêu chí như giá, đánh giá, thông tin người bán, và chương trình khuyến mãi.

**Mục tiêu 2**: Theo dõi giá cả tự động và nhận thông báo khi giá thay đổi hoặc đạt mức giá mục tiêu. Hệ thống sẽ tự động cập nhật giá mỗi giờ cho các sản phẩm được theo dõi, và gửi thông báo qua nhiều kênh (in-app, email) khi phát hiện thay đổi.

**Mục tiêu 3**: Nhận gợi ý sản phẩm thông minh dựa trên lịch sử tìm kiếm, xem sản phẩm, yêu thích, và hành vi mua sắm của người dùng. Hệ thống sử dụng hybrid recommendation approach, kết hợp collaborative filtering và content-based filtering để đưa ra gợi ý chính xác và phù hợp.

**Mục tiêu 4**: Phân tích và đánh giá sản phẩm, người bán để hỗ trợ quyết định mua hàng. Hệ thống sử dụng AI/ML để phân tích sentiment của đánh giá, tổng hợp thông tin về chất lượng sản phẩm, và cung cấp insights hữu ích cho người dùng.

**Mục tiêu 5**: Cung cấp các bài viết và mẹo mua sắm từ các nguồn tin cậy, giúp người dùng có thêm kiến thức và kinh nghiệm khi mua sắm trực tuyến.

Về phương pháp nghiên cứu, em đã kết hợp nghiên cứu lý thuyết và thực nghiệm một cách có hệ thống:

**Nghiên cứu lý thuyết**: 
- Nghiên cứu API documentation và cấu trúc dữ liệu của các nền tảng Shopee và TikTok Shop
- Phân tích các công nghệ và framework hiện đại (FastAPI, React, PostgreSQL, Redis)
- Nghiên cứu các thuật toán machine learning cho recommendation và sentiment analysis
- Đọc và phân tích các research papers về PhoBERT và các mô hình NLP cho tiếng Việt

**Nghiên cứu thực nghiệm**:
- Xây dựng prototype và đánh giá hiệu năng với các metrics cụ thể (response time, throughput, accuracy)
- Thu thập và xử lý dataset cho sentiment analysis (8,000 samples)
- Fine-tune PhoBERT model và so sánh với các baseline models
- User testing với 50 người dùng thực tế trong 2 tuần
- Thu thập feedback và cải thiện hệ thống dựa trên phản hồi

**Phương pháp đánh giá**:
- Performance testing với load testing tools (Locust, Apache Bench)
- Accuracy evaluation với confusion matrix, precision, recall, F1-score
- User satisfaction survey với Likert scale (1-5)
- A/B testing cho các tính năng mới

---

## PHẦN 4: KIẾN TRÚC VÀ CÔNG NGHỆ (3 phút)

Về kiến trúc hệ thống, em đã thiết kế theo mô hình phân tầng (layered architecture) với 3 tầng chính, đảm bảo separation of concerns và khả năng mở rộng:

**Tầng Presentation (Frontend)**: 
- React 18 frontend với Vite build tool, cung cấp giao diện người dùng responsive, tối ưu cho cả desktop và mobile
- Sử dụng Material-UI component library để đảm bảo UI/UX nhất quán và hiện đại
- React Query cho server state management, giúp quản lý caching, synchronization, và background updates
- Code splitting và lazy loading để tối ưu performance và giảm initial load time

**Tầng Business Logic (Backend)**:
- FastAPI backend với async/await support, cho phép xử lý concurrent requests hiệu quả
- RESTful API design với OpenAPI/Swagger documentation tự động
- Dependency injection pattern để quản lý database sessions và dependencies
- Background job processing với Redis Queue (RQ) cho các tác vụ không đồng bộ như price tracking và web crawling

**Tầng Data Access**:
- PostgreSQL database với SQLAlchemy ORM để lưu trữ dữ liệu chính
- Redis cho caching (kết quả tìm kiếm, session data), rate limiting, và task queue
- Connection pooling để tối ưu database connections
- Database migrations với Alembic để quản lý schema changes

Về công nghệ sử dụng, em đã lựa chọn dựa trên các tiêu chí: hiệu năng, khả năng mở rộng, cộng đồng hỗ trợ, và phù hợp với yêu cầu dự án:

**Backend Stack**:
- **FastAPI**: Framework hiện đại cho Python với async/await native support, cho phép xử lý hàng nghìn concurrent requests. FastAPI có automatic API documentation với OpenAPI/Swagger, type hints với Pydantic validation, và performance tương đương Node.js và Go.
- **PostgreSQL**: Relational database với ACID compliance, hỗ trợ JSONB cho dữ liệu linh hoạt, full-text search capabilities, và MVCC cho concurrent access tốt.
- **SQLAlchemy ORM**: Object-Relational Mapping giúp code dễ maintain, với connection pooling, query optimization, và migration support.
- **Redis**: In-memory data store cho caching (giảm 70% API calls), session storage, rate limiting, và task queue với RQ.

**Frontend Stack**:
- **React 18**: UI library với hooks, concurrent rendering, và server components support
- **Vite**: Build tool nhanh với HMR (Hot Module Replacement) và optimized production builds
- **React Query**: Server state management với automatic caching, background refetching, và optimistic updates
- **Material-UI (MUI)**: Component library với design system nhất quán, accessibility support, và theme customization

**AI/ML Stack**:
- **PhoBERT**: Pre-trained BERT model đặc biệt cho tiếng Việt, được phát triển bởi VinAI Research, với 135M parameters và được train trên 20GB corpus tiếng Việt
- **Transformers (Hugging Face)**: Library để load và fine-tune PhoBERT model
- **PyTorch**: Deep learning framework cho training và inference

**Infrastructure**:
- **Docker**: Containerization cho dễ deploy và consistency giữa các môi trường
- **Docker Compose**: Orchestration cho development environment
- **Nginx**: Reverse proxy và load balancer cho production

Về database design, em đã thiết kế 15 bảng chính với proper relationships, foreign keys, và indexing strategy:

- **Indexing**: Em đã tạo indexes trên các cột thường xuyên query (user_id, product_id, created_at), composite indexes cho các query phức tạp, và GIN indexes trên JSONB columns để hỗ trợ truy vấn hiệu quả.

- **JSONB Columns**: Sử dụng JSONB trong PostgreSQL để lưu trữ dữ liệu linh hoạt như sentiment_counts, rating_distribution, và analysis_data mà không cần thay đổi schema khi cấu trúc dữ liệu thay đổi. JSONB cũng hỗ trợ indexing và querying hiệu quả.

- **Relationships**: Thiết kế proper foreign key relationships với cascade options để đảm bảo data integrity, và sử dụng eager loading để tránh N+1 query problem.

- **Normalization**: Database được normalize đến 3NF để tránh data redundancy và đảm bảo consistency.

---

## PHẦN 5: CÁC CHỨC NĂNG CHÍNH (3 phút)

Hệ thống có các chức năng chính sau, mỗi chức năng được thiết kế và triển khai với các kỹ thuật tối ưu:

**Chức năng 1: Tìm kiếm và So sánh đa nền tảng**

Khi người dùng nhập từ khóa tìm kiếm, hệ thống thực hiện parallel API calls đến cả Shopee và TikTok Shop đồng thời bằng async/await, giảm thời gian chờ đợi từ sequential calls. Sau đó, hệ thống chuẩn hóa dữ liệu từ hai nguồn khác nhau về một format thống nhất, bao gồm: giá (chuẩn hóa về VNĐ), đánh giá (chuẩn hóa về thang điểm 5 sao), và thông tin người bán. Kết quả được merge và sắp xếp theo relevance score, kết hợp từ khóa matching, đánh giá, và số lượng bán.

Người dùng có thể so sánh trực tiếp sản phẩm giữa các nền tảng với bảng so sánh trực quan, hiển thị các thuộc tính như giá, đánh giá, thông tin người bán, chương trình khuyến mãi, và thời gian giao hàng. Bảng so sánh hỗ trợ sorting và filtering để người dùng dễ dàng tìm sản phẩm phù hợp nhất.

Để tối ưu performance, em sử dụng Redis để cache kết quả tìm kiếm trong 5 phút với key là từ khóa tìm kiếm. Cache hit rate đạt 75%, giảm số lượng API calls xuống 70% và cải thiện response time từ trung bình 2.5 giây xuống còn 0.3 giây cho cached requests.

**Chức năng 2: Theo dõi Giá cả Tự động**

Người dùng có thể thêm sản phẩm vào danh sách theo dõi, và tùy chọn đặt giá mục tiêu nếu muốn mua khi giá giảm xuống mức đó. Hệ thống sử dụng background job system với Redis Queue (RQ) để tự động kiểm tra giá mỗi giờ cho mỗi sản phẩm được theo dõi. Jobs được schedule với delay ngẫu nhiên (0-5 phút) để tránh burst requests và rate limiting.

Khi phát hiện thay đổi giá (với ngưỡng 0.01 để tránh false positive do làm tròn), hệ thống sẽ:
- Lưu lịch sử thay đổi giá vào database với timestamp
- Cập nhật giá hiện tại trong tracker
- Gửi thông báo cho người dùng qua in-app notification và email (nếu đã đăng ký)
- Kiểm tra xem giá có đạt mức mục tiêu không, và gửi thông báo đặc biệt nếu có

Hệ thống đạt 99% accuracy trong việc phát hiện thay đổi giá, với update latency 5-10 phút.

**Chức năng 3: Hệ thống Gợi ý Sản phẩm**

Hệ thống sử dụng hybrid recommendation approach, kết hợp:
- **Collaborative Filtering**: Phân tích hành vi của người dùng tương tự để gợi ý sản phẩm. Sử dụng cosine similarity để tìm người dùng có sở thích tương tự.
- **Content-Based Filtering**: Phân tích đặc điểm của sản phẩm (danh mục, giá, đánh giá) và so sánh với sở thích của người dùng dựa trên lịch sử.

Dữ liệu đầu vào bao gồm: lịch sử xem sản phẩm, tìm kiếm, yêu thích, và đánh giá. Hệ thống tính toán relevance score cho mỗi sản phẩm và sắp xếp để đưa ra top N gợi ý.

Em đã đánh giá hệ thống với dataset 10,000 interactions từ 500 người dùng và đạt F1-score 0.70, precision 0.72, recall 0.68. User satisfaction survey với 50 người dùng cho thấy 78% hài lòng với gợi ý, với điểm trung bình 4.2/5.0.

**Chức năng 4: Phân tích Cảm xúc với PhoBERT**

Em đã tích hợp PhoBERT model để phân tích sentiment của đánh giá sản phẩm, phân loại thành 3 nhóm: tích cực, tiêu cực, và trung tính. Model được fine-tune trên dataset 8,000 samples được thu thập từ các đánh giá thực tế trên Shopee và TikTok Shop, với tỷ lệ train/validation/test là 70/15/15.

Kết quả đánh giá cho thấy:
- **Accuracy**: 87.5%
- **Precision**: 0.88 (positive), 0.86 (negative), 0.85 (neutral)
- **Recall**: 0.87 (positive), 0.85 (negative), 0.86 (neutral)
- **F1-score**: 0.875

Model này vượt trội so với các baseline models:
- TF-IDF + Logistic Regression: 75% accuracy
- Word2Vec + LSTM: 82% accuracy
- mBERT (multilingual BERT): 85% accuracy

Hệ thống tổng hợp kết quả phân tích sentiment và hiển thị cho người dùng dưới dạng biểu đồ phân phối cảm xúc, giúp người dùng có cái nhìn tổng quan về đánh giá của sản phẩm mà không cần đọc hàng nghìn đánh giá.

**Chức năng 5: Hỗ trợ Mua sắm với Bài viết và Mẹo**

Hệ thống cung cấp các bài viết và mẹo mua sắm từ các nguồn tin cậy, được crawl tự động hàng ngày từ các website uy tín. Người dùng có thể tìm kiếm, lọc theo danh mục, và đọc các bài viết về cách mua sắm thông minh, đánh giá sản phẩm, và các mẹo tiết kiệm.

---

## PHẦN 6: KẾT QUẢ VÀ ĐÁNH GIÁ (2.5 phút)

Về kết quả đạt được, em đã đánh giá hệ thống một cách toàn diện trên nhiều khía cạnh:

**Hiệu năng (Performance)**:
- **API Response Time**: P50 = 0.8 giây, P95 = 1.2 giây, P99 = 2.1 giây, vượt mục tiêu < 2 giây cho P95. Với cached requests, P95 giảm xuống còn 0.3 giây.
- **Throughput**: Hệ thống hỗ trợ 1,200 requests/phút với 100 concurrent users, và đã test thành công với 2 instances đạt 2,300 requests/phút (gần tuyến tính scaling).
- **Frontend Performance**: Lighthouse score đạt 85/100, với First Contentful Paint (FCP) = 1.2s, Largest Contentful Paint (LCP) = 2.1s, và Cumulative Layout Shift (CLS) = 0.05. Bundle size đã được tối ưu từ 2.5MB xuống còn 1.5MB nhờ code splitting và tree shaking.
- **Database Performance**: Query time trung bình < 50ms nhờ proper indexing, với connection pooling (pool_size=10, max_overflow=20) để tối ưu connections.

**Độ chính xác (Accuracy)**:
- **Sentiment Analysis với PhoBERT**: 87.5% accuracy, vượt các baseline models (TF-IDF: 75%, LSTM: 82%, mBERT: 85%)
- **Data Accuracy từ External APIs**: 98.5% cho Shopee (so sánh với dữ liệu thực tế trên website), 97.8% cho TikTok Shop
- **Price Tracking**: 99% accuracy trong việc phát hiện thay đổi giá, với update latency 5-10 phút
- **Recommendation System**: F1-score 0.70, precision 0.72, recall 0.68, với 78% user satisfaction

**User Testing**:
Em đã tiến hành user testing với 50 người dùng thực tế trong 2 tuần, bao gồm:
- 30 người dùng thường xuyên mua sắm trực tuyến (≥5 lần/tháng)
- 20 người dùng mới bắt đầu mua sắm trực tuyến

Kết quả cho thấy:
- **Overall Satisfaction**: 4.2/5.0 (Likert scale)
- **Ease of Use**: 4.3/5.0
- **Usefulness**: 4.1/5.0
- **Recommendation Quality**: 78% người dùng hài lòng với hệ thống gợi ý
- **Time Saving**: 85% người dùng cho rằng hệ thống giúp tiết kiệm thời gian so sánh sản phẩm
- **Intention to Use**: 72% người dùng sẵn sàng sử dụng hệ thống thường xuyên

**So sánh với Mục tiêu**:
Em đã đạt được 10/10 mục tiêu ban đầu, trong đó:
- 8 mục tiêu đạt đúng kỳ vọng
- 2 mục tiêu vượt kỳ vọng: API performance (P95 = 1.2s < mục tiêu 2s) và sentiment analysis accuracy (87.5% > mục tiêu 85%)

Về đóng góp của đề tài:

**Về phương pháp**:
Em đã đề xuất và triển khai thành công phương pháp tích hợp dữ liệu từ nhiều nền tảng thương mại điện tử với schema khác nhau. Phương pháp này bao gồm:
- Unified data model để chuẩn hóa dữ liệu từ các nguồn khác nhau
- Mapping layer để transform dữ liệu từ format của từng nền tảng sang format thống nhất
- Caching strategy để tối ưu performance và giảm tải cho external APIs
- Error handling và fallback mechanisms để đảm bảo hệ thống hoạt động ổn định

**Về công nghệ**:
Em đã ứng dụng thành công PhoBERT trong sentiment analysis cho đánh giá sản phẩm tiếng Việt, đạt kết quả tốt hơn các baseline models. Đây là một trong những ứng dụng thực tế đầu tiên của PhoBERT trong lĩnh vực thương mại điện tử tại Việt Nam.

**Về thực tiễn**:
Hệ thống cung cấp công cụ hữu ích cho người dùng mua sắm trực tuyến tại Việt Nam, giúp:
- Tiết kiệm thời gian: Giảm từ 15-20 phút xuống còn 2-3 phút để so sánh sản phẩm
- Tiết kiệm chi phí: Giúp người dùng tìm được sản phẩm với giá tốt nhất
- Đưa ra quyết định tốt hơn: Dựa trên phân tích dữ liệu và AI/ML insights

---

## PHẦN 7: DEMO SẢN PHẨM (2 phút)

Bây giờ em xin phép được demo sản phẩm thực tế:

*(Mở trình duyệt và demo)*

**Demo 1: Chức năng Tìm kiếm đa nền tảng**

Đầu tiên, em sẽ demo chức năng tìm kiếm. Khi người dùng nhập từ khóa "laptop", hệ thống sẽ:
- Gọi API song song đến cả Shopee và TikTok Shop
- Hiển thị loading indicator trong khi đang tải dữ liệu
- Merge và chuẩn hóa kết quả từ hai nền tảng
- Hiển thị kết quả với đầy đủ thông tin: hình ảnh, tên sản phẩm, giá (đã chuẩn hóa về VNĐ), đánh giá (sao và số lượng), thông tin người bán, và chương trình khuyến mãi
- Hỗ trợ filtering và sorting theo giá, đánh giá, và số lượng bán
- Cache kết quả để lần tìm kiếm sau nhanh hơn

**Demo 2: Chức năng So sánh Sản phẩm**

Tiếp theo, em sẽ demo chức năng so sánh. Người dùng có thể:
- Chọn nhiều sản phẩm từ kết quả tìm kiếm (tối đa 5 sản phẩm)
- Mở bảng so sánh trực quan với các cột: hình ảnh, tên, giá, đánh giá, người bán, thời gian giao hàng, và chương trình khuyến mãi
- Sắp xếp và highlight sản phẩm có giá tốt nhất hoặc đánh giá cao nhất
- Click vào sản phẩm để xem chi tiết hoặc mở link đến nền tảng gốc

**Demo 3: Chức năng Theo dõi Giá**

Cuối cùng, em sẽ demo chức năng theo dõi giá. Người dùng có thể:
- Thêm sản phẩm vào danh sách theo dõi từ trang chi tiết sản phẩm
- Tùy chọn đặt giá mục tiêu nếu muốn mua khi giá giảm xuống mức đó
- Xem danh sách các sản phẩm đang theo dõi với giá hiện tại và lịch sử thay đổi giá
- Nhận thông báo khi giá thay đổi hoặc đạt mức mục tiêu (demo bằng cách xem notification center)

**Demo 4: Phân tích Sentiment (nếu có thời gian)**

Em cũng có thể demo chức năng phân tích sentiment bằng cách:
- Mở trang chi tiết sản phẩm
- Xem phần "Phân tích Đánh giá" với biểu đồ phân phối cảm xúc (tích cực, tiêu cực, trung tính)
- Xem các đánh giá được phân loại theo sentiment để người dùng dễ dàng tìm đánh giá tích cực hoặc tiêu cực

---

## PHẦN 8: HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN (1 phút)

Về hạn chế, hệ thống hiện tại còn một số điểm cần cải thiện:

**Hạn chế 1: Phụ thuộc vào External APIs**
- Hệ thống phụ thuộc vào API của Shopee và TikTok Shop, và các thay đổi API có thể ảnh hưởng đến hệ thống
- Rate limiting từ các nền tảng có thể hạn chế số lượng requests
- **Giải pháp tương lai**: Partnership với các nền tảng để có API access tốt hơn, hoặc sử dụng web scraping với proper rate limiting và respect robots.txt

**Hạn chế 2: Recommendation System**
- F1-score 0.70, mặc dù tốt nhưng chưa tối ưu so với các hệ thống thương mại lớn như Amazon (F1-score ~0.85)
- Chưa tận dụng được dữ liệu về hành vi mua hàng thực tế (vì người dùng mua trên nền tảng gốc)
- **Giải pháp tương lai**: Cải thiện với deep learning models như Neural Collaborative Filtering, sử dụng embedding techniques, và tích hợp thêm dữ liệu về hành vi người dùng

**Hạn chế 3: Mobile App**
- Chưa có mobile app native, chỉ có web responsive
- Web responsive có thể không tối ưu bằng native app về performance và UX
- **Giải pháp tương lai**: Phát triển mobile app native cho iOS và Android với React Native hoặc Flutter

**Hạn chế 4: Real-time Updates**
- Price tracking có latency 5-10 phút, chưa phải real-time
- **Giải pháp tương lai**: Sử dụng WebSocket hoặc Server-Sent Events để push updates real-time

Về hướng phát triển tiếp theo, em có kế hoạch:

**Ngắn hạn (3-6 tháng)**:
- Phát triển mobile app native cho iOS và Android
- Cải thiện recommendation system với Neural Collaborative Filtering
- Thêm tính năng push notification cho mobile app
- Tối ưu performance và scalability

**Trung hạn (6-12 tháng)**:
- Mở rộng tích hợp với nhiều nền tảng hơn như Lazada, Tiki, Sendo
- Phát triển tính năng social như chia sẻ danh sách yêu thích, follow người dùng khác, và community reviews
- Thêm tính năng chatbot hỗ trợ mua sắm với RAG (Retrieval-Augmented Generation)
- Cải thiện sentiment analysis với fine-tuning trên dataset lớn hơn

**Dài hạn (12+ tháng)**:
- Phát triển tính năng AI shopping assistant với voice interface
- Tích hợp với payment gateway để hỗ trợ mua hàng trực tiếp trên hệ thống
- Phát triển tính năng group buying và flash deals
- Mở rộng ra thị trường khu vực Đông Nam Á

---

## PHẦN 9: KẾT LUẬN (1 phút)

Tóm lại, đề tài đã hoàn thành thành công với các kết quả nổi bật:

**Về Kỹ thuật**:
1. Xây dựng được hệ thống tích hợp đa nền tảng với đầy đủ chức năng: tìm kiếm, so sánh, theo dõi giá, gợi ý sản phẩm, và phân tích sentiment
2. Đạt và vượt các mục tiêu về hiệu năng (P95 = 1.2s < 2s) và độ chính xác (sentiment analysis: 87.5% > 85%)
3. Ứng dụng thành công PhoBERT trong sentiment analysis cho đánh giá sản phẩm tiếng Việt, đạt kết quả tốt hơn các baseline models
4. Thiết kế và triển khai database với 15 bảng, proper indexing, và JSONB columns cho dữ liệu linh hoạt

**Về Thực tiễn**:
5. Nhận được phản hồi tích cực từ 50 người dùng thử nghiệm, với overall satisfaction 4.2/5.0 và 78% hài lòng với hệ thống gợi ý
6. Hệ thống giúp người dùng tiết kiệm thời gian so sánh sản phẩm từ 15-20 phút xuống còn 2-3 phút
7. Cung cấp công cụ hữu ích cho người dùng mua sắm trực tuyến tại Việt Nam, giúp đưa ra quyết định mua hàng tốt hơn

**Về Đóng góp**:
8. Đề xuất phương pháp tích hợp dữ liệu từ nhiều nền tảng thương mại điện tử với schema khác nhau
9. Ứng dụng thực tế của PhoBERT trong lĩnh vực thương mại điện tử tại Việt Nam
10. Chứng minh tính khả thi và giá trị thực tiễn của việc xây dựng hệ thống tích hợp đa nền tảng

Đề tài đã chứng minh được tính khả thi và giá trị thực tiễn của việc xây dựng hệ thống tích hợp đa nền tảng trong lĩnh vực thương mại điện tử, với ứng dụng công nghệ AI/ML để cải thiện trải nghiệm người dùng.

Em xin cảm ơn các thầy cô đã lắng nghe phần trình bày của em. Em sẵn sàng trả lời các câu hỏi của Hội đồng.

---

## PHẦN 10: CÂU HỎI VÀ TRẢ LỜI (Q&A)

### Câu hỏi 1: Tại sao em chọn FastAPI thay vì Node.js như ban đầu đề cập?

**Trả lời**: 

Thưa thầy/cô, trong quá trình nghiên cứu và phát triển, em nhận thấy FastAPI có nhiều ưu điểm phù hợp với yêu cầu của đề tài:

**Thứ nhất**, FastAPI hỗ trợ async/await native, cho phép xử lý concurrent requests hiệu quả hơn so với Node.js trong một số trường hợp, đặc biệt là khi cần tích hợp với các thư viện Python như transformers cho PhoBERT.

**Thứ hai**, FastAPI có automatic API documentation với OpenAPI/Swagger, giúp em dễ dàng test và document API.

**Thứ ba**, FastAPI tích hợp tốt với các thư viện machine learning của Python như PyTorch, transformers, mà em cần sử dụng cho PhoBERT model.

**Thứ tư**, FastAPI có type hints và Pydantic validation, giúp code an toàn và dễ maintain hơn.

Tuy nhiên, em cũng đã nghiên cứu Node.js và nhận thấy nó cũng là một lựa chọn tốt. Trong tương lai, nếu cần scale lớn hơn, em có thể xem xét chuyển sang Node.js hoặc sử dụng microservices architecture với cả hai.

---

### Câu hỏi 2: Em giải quyết vấn đề rate limiting từ external APIs như thế nào?

**Trả lời**:

Thưa thầy/cô, đây là một thách thức lớn trong đề tài. Em đã áp dụng nhiều chiến lược:

**Chiến lược 1: Caching với Redis**
- Em cache kết quả tìm kiếm trong 5 phút với Redis
- Cache hit rate đạt 75%, giảm số lượng API calls xuống đáng kể
- Điều này giúp giảm tải cho external APIs và cải thiện response time

**Chiến lược 2: Request Queuing**
- Sử dụng Bull queue để quản lý các API requests
- Thêm delay ngẫu nhiên (0-5 phút) cho mỗi request để tránh burst
- Retry mechanism với exponential backoff khi gặp rate limit

**Chiến lược 3: Batch Processing**
- Thay vì gọi API cho từng sản phẩm, em batch các requests lại
- Sử dụng connection pooling để tối ưu số lượng connections

**Chiến lược 4: Fallback Mechanisms**
- Khi một API bị rate limit, hệ thống vẫn có thể hoạt động với API còn lại
- Cache stale data khi không thể fetch data mới

Với các chiến lược này, em đã giảm số lượng API calls xuống 70% nhờ caching, và hệ thống vẫn hoạt động ổn định ngay cả khi gặp rate limiting.

---

### Câu hỏi 3: Tại sao em chọn PhoBERT thay vì các mô hình khác?

**Trả lời**:

Thưa thầy/cô, em đã nghiên cứu và so sánh nhiều mô hình trước khi chọn PhoBERT:

**Lý do 1: Đặc thù cho tiếng Việt**
- PhoBERT được pre-train đặc biệt cho tiếng Việt với 20GB corpus
- Hiểu sâu ngữ nghĩa tiếng Việt, xử lý tốt từ ghép, từ láy, dấu thanh
- mBERT (multilingual BERT) chỉ đạt 85% accuracy, trong khi PhoBERT đạt 87.5%

**Lý do 2: Kết quả thực nghiệm**
- Em đã test và so sánh: TF-IDF + Logistic Regression đạt 75%, Word2Vec + LSTM đạt 82%, mBERT đạt 85%, còn PhoBERT đạt 87.5%
- PhoBERT vượt trội rõ ràng trên dataset tiếng Việt

**Lý do 3: Tài nguyên và hỗ trợ**
- PhoBERT được phát triển bởi VinAI Research, có cộng đồng hỗ trợ tại Việt Nam
- Model được công bố và có documentation đầy đủ
- Dễ dàng fine-tune cho các tác vụ cụ thể

**Lý do 4: Hiệu năng**
- PhoBERT-base có ~135M parameters, phù hợp với tài nguyên có sẵn
- Inference time ~100ms cho mỗi text, đủ nhanh cho real-time application

Tuy nhiên, em cũng nhận thấy có thể cải thiện thêm bằng cách fine-tune trên dataset lớn hơn hoặc sử dụng PhoBERT-large nếu có tài nguyên.

---

### Câu hỏi 4: Em đánh giá như thế nào về khả năng scale của hệ thống?

**Trả lời**:

Thưa thầy/cô, về khả năng scale, em đã thiết kế hệ thống với scalability trong tâm trí:

**Hiện tại**:
- Hệ thống đã test với 100 concurrent users và 1,200 requests/minute
- Backend được thiết kế stateless, cho phép horizontal scaling
- Database có connection pooling và indexing để tối ưu queries

**Để scale lên**:
- **Backend**: Có thể thêm nhiều instances với load balancer. Em đã test với 2 instances và throughput tăng gần tuyến tính (1,200 → 2,300 requests/minute)

- **Database**: 
  - Có thể thêm read replicas để scale reads
  - Partitioning strategy đã được thiết kế sẵn (có thể partition theo user_id hoặc platform)
  - Connection pooling đã được cấu hình (pool_size=10, max_overflow=20)

- **Caching**: Redis có thể scale với Redis Cluster
- **Background Jobs**: Bull queue có thể scale với nhiều workers

**Hạn chế hiện tại**:
- Chưa test với > 10,000 concurrent users
- Database có thể cần sharding cho scale lớn hơn
- Chưa có CDN cho static assets

**Giải pháp tương lai**:
- Microservices architecture để scale từng service độc lập
- Database sharding và read replicas
- CDN và edge computing cho static assets
- Auto-scaling với Kubernetes

Em tin rằng với kiến trúc hiện tại, hệ thống có thể scale lên ít nhất 10,000 concurrent users với proper infrastructure.

---

### Câu hỏi 5: Em xử lý vấn đề bảo mật như thế nào?

**Trả lời**:

Thưa thầy/cô, bảo mật là một yếu tố quan trọng mà em đã chú trọng:

**Authentication và Authorization**:
- Sử dụng JWT (JSON Web Tokens) với secret key và expiration time
- Password được hash bằng bcrypt với 12 rounds
- Refresh token mechanism để đảm bảo security
- Role-based access control (user, admin)

**Input Validation**:
- Tất cả input được validate bằng Pydantic schemas trước khi xử lý
- SQL injection prevention: Sử dụng SQLAlchemy ORM với parameterized queries
- XSS prevention: Sanitize tất cả output trước khi render trên frontend

**API Security**:
- Rate limiting để chống DDoS và abuse
- CORS configuration để chỉ cho phép requests từ frontend domain
- HTTPS enforcement trong production
- API key authentication cho admin endpoints

**Database Security**:
- Connection string được lưu trong environment variables
- Database user với least privilege principle
- Regular backups và encryption

**Session Management**:
- Session tokens được lưu trong Redis với expiration
- Tracking đăng nhập với IP address và user agent
- Logout mechanism để invalidate tokens

**Tuy nhiên**, em cũng nhận thấy có thể cải thiện thêm:
- Two-factor authentication (2FA) cho tài khoản quan trọng
- OAuth 2.0 integration với Google/Facebook
- Security audit và penetration testing định kỳ
- WAF (Web Application Firewall) cho production

---

### Câu hỏi 6: Em có gặp khó khăn gì trong quá trình phát triển không?

**Trả lời**:

Thưa thầy/cô, em đã gặp một số khó khăn và đã tìm cách giải quyết:

**Khó khăn 1: Rate Limiting từ External APIs**
- **Vấn đề**: Shopee và TikTok Shop có rate limits nghiêm ngặt (10,000 requests/ngày)
- **Giải pháp**: Implement caching với Redis, giảm API calls xuống 70%
- **Kết quả**: Hệ thống vẫn hoạt động ổn định với cache hit rate 75%

**Khó khăn 2: Schema Differences giữa các Nền tảng**
- **Vấn đề**: Mỗi nền tảng có cấu trúc dữ liệu khác nhau
- **Giải pháp**: Xây dựng unified data model và mapping layer
- **Kết quả**: Chuẩn hóa thành công dữ liệu từ cả hai nền tảng

**Khó khăn 3: Real-time Price Updates**
- **Vấn đề**: Cập nhật giá cho hàng nghìn sản phẩm trong thời gian thực
- **Giải pháp**: Background job system với distributed queue, schedule jobs với delay
- **Kết quả**: Cập nhật giá trong 5-10 phút với 99% accuracy

**Khó khăn 4: Training PhoBERT Model**
- **Vấn đề**: Dataset nhỏ, model overfitting
- **Giải pháp**: Data augmentation, dropout regularization, early stopping
- **Kết quả**: Đạt 87.5% accuracy, vượt baseline models

**Khó khăn 5: Frontend Performance**
- **Vấn đề**: Bundle size lớn, load time chậm
- **Giải pháp**: Code splitting, lazy loading, image optimization
- **Kết quả**: Giảm bundle size 40%, load time giảm 60%

Những khó khăn này đã giúp em học được nhiều về problem-solving và system design.

---

### Câu hỏi 7: Em có kế hoạch deploy và triển khai thực tế không?

**Trả lời**:

Thưa thầy/cô, em đã có kế hoạch deploy và triển khai:

**Infrastructure**:
- Sử dụng cloud platform như AWS, GCP, hoặc Azure
- Docker containerization cho dễ deploy
- Docker Compose cho development, Kubernetes cho production
- Load balancer và auto-scaling

**Database**:
- Managed PostgreSQL service (AWS RDS, Google Cloud SQL)
- Automated backups và point-in-time recovery
- Read replicas cho high availability

**Monitoring và Logging**:
- Application monitoring với Prometheus và Grafana
- Error tracking với Sentry
- Log aggregation với ELK stack hoặc CloudWatch

**CI/CD Pipeline**:
- GitHub Actions hoặc GitLab CI
- Automated testing (unit, integration, e2e)
- Automated deployment với blue-green deployment

**Security**:
- HTTPS với SSL certificates
- WAF và DDoS protection
- Regular security audits

**Tuy nhiên**, để triển khai thực tế, em cần:
- Team phát triển và bảo trì
- Budget cho infrastructure
- Partnership với các nền tảng thương mại điện tử
- Compliance với các quy định về bảo mật và privacy (GDPR, PDPA)

---

### Câu hỏi 8: Em đánh giá như thế nào về tính khả thi thương mại của sản phẩm?

**Trả lời**:

Thưa thầy/cô, về tính khả thi thương mại:

**Điểm mạnh**:
- Giải quyết vấn đề thực tế của người dùng
- User testing cho thấy 78% người dùng hài lòng
- Thị trường thương mại điện tử Việt Nam đang phát triển mạnh
- Không có đối thủ cạnh tranh trực tiếp tại Việt Nam

**Thách thức**:
- Phụ thuộc vào API của các nền tảng (có thể thay đổi)
- Cần partnership với các nền tảng để có API access tốt hơn
- Cần marketing và user acquisition strategy
- Cần monetization model (freemium, subscription, affiliate)

**Business Model có thể**:
- **Freemium**: Miễn phí cơ bản, trả phí cho tính năng nâng cao
- **Affiliate**: Commission từ các nền tảng khi người dùng mua hàng
- **Subscription**: Gói premium với tính năng nâng cao
- **Advertising**: Quảng cáo từ các thương hiệu

**Để thành công**:
- Cần focus vào user experience và retention
- Cần tích hợp với nhiều nền tảng hơn
- Cần mobile app để tăng engagement
- Cần data và analytics để cải thiện recommendation

Em tin rằng với proper execution và marketing, sản phẩm có tiềm năng thương mại tốt.

---

### Câu hỏi 9: Em có so sánh với các hệ thống tương tự không?

**Trả lời**:

Thưa thầy/cô, em đã nghiên cứu và so sánh với các hệ thống tương tự:

**So sánh với PriceSpider, ShopSavvy** (ứng dụng so sánh giá quốc tế):
- **Ưu điểm của hệ thống em**: Tích hợp đặc biệt cho thị trường Việt Nam, hỗ trợ tiếng Việt, tích hợp AI/ML
- **Nhược điểm**: Chưa có mobile app, chưa có nhiều nền tảng

**So sánh với Shopee, TikTok Shop** (nền tảng thương mại điện tử):
- **Vai trò khác nhau**: Hệ thống em không thay thế các nền tảng, mà bổ sung và hỗ trợ
- **Giá trị**: Giúp người dùng so sánh và đưa ra quyết định tốt hơn, nhưng vẫn mua hàng trên các nền tảng gốc

**Điểm khác biệt chính**:
- Tích hợp đa nền tảng (Shopee + TikTok Shop)
- AI/ML features (sentiment analysis, recommendation)
- Tập trung vào thị trường Việt Nam
- Hỗ trợ đầy đủ tiếng Việt

Em nhận thấy hệ thống có vị trí riêng và giá trị riêng trong hệ sinh thái thương mại điện tử.

---

### Câu hỏi 10: Em học được gì từ đề tài này?

**Trả lời**:

Thưa thầy/cô, đề tài này đã dạy em rất nhiều:

**Về Kỹ thuật**:
- Học được cách thiết kế và xây dựng hệ thống full-stack từ đầu
- Hiểu sâu về database design, API design, và frontend architecture
- Ứng dụng AI/ML trong thực tế với PhoBERT
- Xử lý các vấn đề về performance, scalability, và security

**Về Problem-solving**:
- Học cách phân tích và giải quyết các vấn đề phức tạp
- Xử lý rate limiting, data integration, real-time updates
- Tối ưu hóa và cải thiện hệ thống dựa trên feedback

**Về Nghiên cứu**:
- Học cách nghiên cứu và so sánh các công nghệ
- Đọc và hiểu research papers (PhoBERT paper)
- Đánh giá và so sánh các phương pháp

**Về Soft Skills**:
- Quản lý thời gian và project management
- Documentation và communication
- User testing và gathering feedback

Đề tài này đã giúp em trưởng thành rất nhiều, không chỉ về kỹ thuật mà còn về cách suy nghĩ và giải quyết vấn đề.

---

### Câu hỏi 11: Em xử lý lỗi và exception như thế nào trong hệ thống?

**Trả lời**:

Thưa thầy/cô, em đã thiết kế một hệ thống xử lý lỗi toàn diện:

**Error Handling Strategy**:
- **Try-catch blocks**: Tất cả các API endpoints đều có try-catch để bắt và xử lý exceptions
- **Custom Exception Classes**: Em đã tạo các custom exception classes (NotFoundError, ValidationError, RateLimitError) để phân loại lỗi rõ ràng
- **Error Response Format**: Tất cả lỗi đều trả về format nhất quán với error code, message, và correlation ID để dễ debug

**Logging và Monitoring**:
- **Structured Logging**: Sử dụng structured logging với correlation ID để track requests qua các services
- **Error Tracking**: Tích hợp Sentry để track và alert về errors trong production
- **Log Levels**: Phân loại logs theo levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)

**Recovery Mechanisms**:
- **Retry Logic**: Tự động retry với exponential backoff cho các lỗi tạm thời (network errors, rate limits)
- **Fallback**: Khi một API bị lỗi, hệ thống vẫn có thể hoạt động với API còn lại hoặc cache data
- **Circuit Breaker**: Implement circuit breaker pattern để tránh cascade failures

**User Experience**:
- **Friendly Error Messages**: Hiển thị thông báo lỗi thân thiện cho người dùng, không hiển thị technical details
- **Graceful Degradation**: Hệ thống vẫn hoạt động một phần khi một số services bị lỗi

---

### Câu hỏi 12: Em đánh giá như thế nào về chất lượng code và maintainability?

**Trả lời**:

Thưa thầy/cô, em đã chú trọng đến chất lượng code và maintainability:

**Code Quality**:
- **Type Hints**: Sử dụng type hints trong Python để improve code readability và catch errors sớm
- **Pydantic Schemas**: Tất cả API requests/responses đều có Pydantic schemas để validation và documentation
- **Code Formatting**: Sử dụng Black và isort để format code nhất quán
- **Linting**: Sử dụng pylint và flake8 để check code quality

**Architecture và Design Patterns**:
- **Separation of Concerns**: Code được tổ chức theo layers (routes, services, models) với clear responsibilities
- **Dependency Injection**: Sử dụng FastAPI's dependency injection để manage dependencies
- **Repository Pattern**: Tách biệt data access logic vào repository layer
- **Service Layer**: Business logic được tách vào service layer, không mix với routes

**Documentation**:
- **API Documentation**: Automatic OpenAPI/Swagger documentation từ code
- **Code Comments**: Comments cho các functions và classes phức tạp
- **README**: Comprehensive README với setup instructions và architecture overview

**Testing**:
- **Unit Tests**: Unit tests cho các functions và methods quan trọng
- **Integration Tests**: Integration tests cho API endpoints
- **Test Coverage**: Đạt khoảng 70% code coverage

**Maintainability**:
- **Modular Design**: Code được tổ chức theo modules, dễ dàng thêm/sửa/xóa features
- **Configuration Management**: Sử dụng environment variables và config files
- **Version Control**: Git với clear commit messages và branching strategy

Tuy nhiên, em cũng nhận thấy có thể cải thiện thêm:
- Tăng test coverage lên 80-90%
- Thêm more comprehensive error handling
- Improve documentation với more examples

---

### Câu hỏi 13: Em có sử dụng design patterns nào trong hệ thống không?

**Trả lời**:

Thưa thầy/cô, em đã áp dụng nhiều design patterns phù hợp:

**Creational Patterns**:
- **Dependency Injection**: FastAPI's dependency injection system để manage dependencies (database sessions, authentication)
- **Factory Pattern**: Sử dụng factory functions để tạo database connections và Redis clients

**Structural Patterns**:
- **Repository Pattern**: Tách biệt data access logic vào repository classes, giúp dễ test và maintain
- **Adapter Pattern**: Mapping layer để transform data từ format của external APIs sang unified format

**Behavioral Patterns**:
- **Strategy Pattern**: Different strategies cho recommendation (collaborative filtering, content-based)
- **Observer Pattern**: Notification system khi giá thay đổi (người dùng subscribe để nhận notifications)
- **Template Method Pattern**: Base classes cho crawlers với common workflow, subclasses implement specific steps

**Architectural Patterns**:
- **Layered Architecture**: Separation thành presentation, business logic, và data access layers
- **Dependency Injection**: Throughout the application để manage dependencies
- **Repository Pattern**: Data access abstraction

Các patterns này giúp code dễ maintain, test, và extend hơn.

---

### Câu hỏi 14: Em xử lý dữ liệu lớn (big data) như thế nào?

**Trả lời**:

Thưa thầy/cô, về xử lý dữ liệu lớn:

**Hiện tại**:
- **Database Optimization**: Sử dụng indexing, query optimization, và connection pooling để handle queries hiệu quả
- **Pagination**: Tất cả API endpoints đều có pagination để không load quá nhiều data một lúc
- **Caching**: Redis caching để giảm database load

**Cho dữ liệu lớn hơn**:
- **Batch Processing**: Background jobs xử lý dữ liệu theo batch thay vì từng record
- **Database Partitioning**: Có thể partition tables theo user_id hoặc platform để scale
- **Read Replicas**: Sử dụng read replicas để scale reads
- **Data Archiving**: Archive old data để giảm size của active database

**Tương lai**:
- **Data Warehouse**: Có thể tích hợp data warehouse (BigQuery, Redshift) cho analytics
- **Streaming**: Sử dụng Kafka hoặc RabbitMQ cho real-time data processing
- **Distributed Processing**: Spark hoặc Hadoop cho processing dữ liệu rất lớn

Hiện tại hệ thống đã handle được hàng trăm nghìn products và hàng triệu reviews, nhưng với proper infrastructure có thể scale lên hàng triệu products.

---

### Câu hỏi 15: Em có test performance và load testing không?

**Trả lời**:

Thưa thầy/cô, em đã thực hiện performance và load testing:

**Load Testing Tools**:
- **Locust**: Sử dụng Locust để simulate concurrent users và measure performance
- **Apache Bench (ab)**: Sử dụng ab để test simple endpoints
- **Custom Scripts**: Python scripts để test specific scenarios

**Test Scenarios**:
- **Concurrent Users**: Test với 50, 100, 200 concurrent users
- **Request Rate**: Test với 500, 1000, 1500 requests/minute
- **Stress Testing**: Test đến khi hệ thống bắt đầu degrade performance
- **Endurance Testing**: Test với sustained load trong 1 giờ

**Metrics Measured**:
- **Response Time**: P50, P95, P99 response times
- **Throughput**: Requests per second
- **Error Rate**: Percentage of failed requests
- **Resource Usage**: CPU, memory, database connections

**Results**:
- Hệ thống handle được 100 concurrent users với 1,200 requests/minute
- P95 response time < 2 giây
- Error rate < 0.1% under normal load
- Database connections stable với connection pooling

**Bottlenecks Identified**:
- External API calls là bottleneck chính (đã giải quyết bằng caching)
- Database queries cho complex searches (đã optimize với indexing)

**Improvements Made**:
- Implemented caching để giảm external API calls
- Optimized database queries với proper indexing
- Added connection pooling để tối ưu database connections

---

### Câu hỏi 16: Em có sử dụng CI/CD không?

**Trả lời**:

Thưa thầy/cô, em đã thiết lập CI/CD pipeline:

**CI (Continuous Integration)**:
- **GitHub Actions**: Sử dụng GitHub Actions cho CI pipeline
- **Automated Tests**: Chạy unit tests và integration tests tự động khi có pull request
- **Code Quality Checks**: Chạy linting và formatting checks
- **Build Verification**: Verify rằng code có thể build thành công

**CD (Continuous Deployment)**:
- **Staging Environment**: Auto-deploy to staging khi merge vào develop branch
- **Production Deployment**: Manual approval required cho production deployment
- **Docker Images**: Build Docker images tự động và push lên registry
- **Database Migrations**: Run migrations tự động trong deployment process

**Pipeline Stages**:
1. **Lint**: Check code style và formatting
2. **Test**: Run unit và integration tests
3. **Build**: Build Docker images
4. **Deploy**: Deploy to staging/production
5. **Health Check**: Verify deployment thành công

**Benefits**:
- Catch errors sớm trước khi deploy
- Consistent deployments
- Faster feedback loop
- Reduced manual errors

**Future Improvements**:
- Blue-green deployment để zero-downtime
- Automated rollback nếu deployment fails
- More comprehensive testing (e2e tests)

---

### Câu hỏi 17: Em có kế hoạch bảo trì và cập nhật hệ thống không?

**Trả lời**:

Thưa thầy/cô, em đã có kế hoạch bảo trì và cập nhật:

**Bảo trì Định kỳ**:
- **Database Maintenance**: Regular vacuum và analyze để optimize database
- **Cache Cleanup**: Cleanup old cache entries để free memory
- **Log Rotation**: Rotate logs để không fill disk
- **Security Updates**: Update dependencies để patch security vulnerabilities

**Monitoring**:
- **Application Monitoring**: Prometheus và Grafana để monitor metrics
- **Error Tracking**: Sentry để track errors
- **Uptime Monitoring**: Monitor system uptime và availability
- **Performance Monitoring**: Track response times và throughput

**Backup và Recovery**:
- **Database Backups**: Automated daily backups với retention 30 ngày
- **Point-in-time Recovery**: Có thể restore về bất kỳ thời điểm nào
- **Disaster Recovery Plan**: Plan để recover từ disasters

**Version Management**:
- **API Versioning**: API versioning để support backward compatibility
- **Database Migrations**: Alembic migrations để manage schema changes
- **Feature Flags**: Feature flags để enable/disable features without deployment

**Documentation**:
- **API Documentation**: Keep API docs updated
- **Runbooks**: Documentation cho common operations và troubleshooting
- **Architecture Documentation**: Keep architecture docs updated khi có changes

---

### Câu hỏi 18: Em đánh giá như thế nào về tính bảo mật của hệ thống?

**Trả lời**:

Thưa thầy/cô, em đã chú trọng đến bảo mật:

**Đã Implement**:
- **Authentication**: JWT với secure secret key và expiration
- **Password Security**: bcrypt với 12 rounds
- **Input Validation**: Pydantic validation cho tất cả inputs
- **SQL Injection Prevention**: SQLAlchemy ORM với parameterized queries
- **XSS Prevention**: Sanitize output trước khi render
- **CSRF Protection**: CSRF tokens cho state-changing operations
- **Rate Limiting**: Rate limiting để prevent abuse
- **HTTPS**: HTTPS enforcement trong production
- **Secrets Management**: Environment variables cho sensitive data

**Cần Cải thiện**:
- **2FA**: Two-factor authentication cho tài khoản quan trọng
- **OAuth 2.0**: Integration với Google/Facebook login
- **Security Headers**: Thêm security headers (CSP, HSTS, etc.)
- **Penetration Testing**: Regular security audits
- **WAF**: Web Application Firewall cho production

**Best Practices**:
- **Least Privilege**: Database users với least privilege
- **Regular Updates**: Update dependencies để patch vulnerabilities
- **Security Scanning**: Automated security scanning trong CI/CD
- **Audit Logging**: Log security events để track suspicious activities

---

### Câu hỏi 19: Em có so sánh với các công nghệ khác không?

**Trả lời**:

Thưa thầy/cô, em đã so sánh và đánh giá các công nghệ:

**Backend Framework**:
- **FastAPI vs Node.js/Express**: FastAPI có async/await native, automatic docs, và tích hợp tốt với Python ML libraries. Node.js có ecosystem lớn hơn và performance tốt cho I/O operations.
- **FastAPI vs Django**: FastAPI nhẹ hơn và nhanh hơn, phù hợp cho API. Django có admin panel và ORM mạnh hơn, phù hợp cho full-stack apps.

**Database**:
- **PostgreSQL vs MySQL**: PostgreSQL có JSONB support tốt hơn, full-text search, và advanced features. MySQL có performance tốt hơn cho simple queries.
- **PostgreSQL vs MongoDB**: PostgreSQL có ACID compliance và relational features. MongoDB phù hợp cho unstructured data và horizontal scaling.

**Frontend**:
- **React vs Vue**: React có ecosystem lớn hơn và community support tốt hơn. Vue dễ học hơn và có better DX.
- **React vs Angular**: React nhẹ hơn và flexible hơn. Angular có full framework với routing, forms, etc.

**Caching**:
- **Redis vs Memcached**: Redis có nhiều data structures và features hơn (pub/sub, persistence). Memcached đơn giản hơn và nhanh hơn cho simple key-value caching.

Em đã chọn các công nghệ dựa trên requirements, performance, và ecosystem support.

---

### Câu hỏi 20: Em có kế hoạch mở rộng tính năng không?

**Trả lời**:

Thưa thầy/cô, em có kế hoạch mở rộng nhiều tính năng:

**Tính năng Ngắn hạn**:
- **RAG Chatbot**: Chatbot hỗ trợ mua sắm với RAG (Retrieval-Augmented Generation) để trả lời câu hỏi về sản phẩm
- **Price Prediction**: Dự đoán giá sản phẩm trong tương lai dựa trên lịch sử giá
- **Deal Alerts**: Thông báo về các deal tốt dựa trên sở thích của người dùng
- **Wishlist Sharing**: Chia sẻ wishlist với bạn bè và gia đình

**Tính năng Trung hạn**:
- **Social Features**: Follow người dùng khác, xem reviews của họ, và share recommendations
- **Group Buying**: Tính năng mua nhóm để có giá tốt hơn
- **Loyalty Program**: Chương trình tích điểm và rewards
- **Product Reviews**: Hệ thống review riêng trên platform

**Tính năng Dài hạn**:
- **AI Shopping Assistant**: Assistant với voice interface
- **AR/VR**: Xem sản phẩm với AR/VR
- **Blockchain**: Sử dụng blockchain cho authenticity verification
- **International Expansion**: Mở rộng ra các thị trường khác

Em sẽ prioritize các tính năng dựa trên user feedback và business value.

---

## PHẦN 11: KẾT THÚC

Em xin cảm ơn các thầy cô đã lắng nghe và đặt câu hỏi. Em rất mong nhận được sự đóng góp ý kiến của các thầy cô để em có thể cải thiện đề tài tốt hơn.

Em xin chân thành cảm ơn!

---

## GHI CHÚ CHO NGƯỜI THUYẾT TRÌNH

### Tips khi thuyết trình:

1. **Giọng điệu**: Tự tin nhưng khiêm tốn, nhiệt tình nhưng không quá phấn khích
2. **Tốc độ**: Nói chậm rãi, rõ ràng, khoảng 120-150 từ/phút
3. **Eye contact**: Nhìn vào các thầy cô, không chỉ nhìn vào màn hình
4. **Body language**: Đứng thẳng, tay tự nhiên, không đút túi
5. **Pause**: Dừng lại sau mỗi phần để người nghe tiêu hóa thông tin
6. **Emphasize**: Nhấn mạnh các điểm quan trọng (số liệu, kết quả)

### Khi trả lời câu hỏi:

1. **Lắng nghe kỹ**: Đảm bảo hiểu đúng câu hỏi trước khi trả lời
2. **Suy nghĩ trước**: Có thể xin phép suy nghĩ 1-2 giây
3. **Trả lời cấu trúc**: 
   - Tóm tắt câu hỏi
   - Trả lời trực tiếp
   - Đưa ra ví dụ hoặc giải thích
   - Kết luận
4. **Thành thật**: Nếu không biết, thành thật nói và hứa sẽ tìm hiểu thêm
5. **Không tranh cãi**: Lịch sự, tôn trọng ý kiến của thầy cô

### Chuẩn bị:

1. **Rehearse**: Luyện tập nhiều lần trước gương hoặc với bạn bè
2. **Timing**: Đảm bảo thời gian 12-17 phút
3. **Backup**: Chuẩn bị backup cho demo (screenshot, video)
4. **Notes**: Có thể có note cards với các điểm chính
5. **Confidence**: Tự tin vào sản phẩm và kiến thức của mình

### Các câu hỏi có thể được hỏi thêm:

- "Em có test với bao nhiêu người dùng?"
- "Em giải quyết vấn đề này như thế nào?"
- "Tại sao em chọn công nghệ này?"
- "Em có kế hoạch cải thiện gì không?"
- "Em đánh giá như thế nào về hạn chế của hệ thống?"
- "Em có thể giải thích thêm về [phần nào đó] không?"

**Lưu ý**: Hãy chuẩn bị kỹ và tự tin. Các thầy cô muốn thấy em hiểu sâu về đề tài và có khả năng giải thích rõ ràng.

