const { createApp } = Vue;

createApp({
            data() {
            return {
                searchQuery: '',
                maxResults: 1,
                daysBack: 30,
                isSearching: false,
                searchResults: [],
                errorMessage: '',
                currentFiles: {
                    detailed: null,
                    concise: null
                },
                showSummaryModal: false,
                summaryModalTitle: '',
                summaryModalData: null
            }
        },
    
    methods: {
        async startSearch() {
            if (!this.searchQuery.trim()) {
                this.errorMessage = '请输入搜索关键词';
                return;
            }
            
            this.isSearching = true;
            this.errorMessage = '';
            this.searchResults = [];
            
            try {
                // 调用搜索API
                const response = await fetch('/api/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        query: this.searchQuery,
                        maxResults: parseInt(this.maxResults),
                        daysBack: parseInt(this.daysBack)
                    })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    // 搜索成功，获取结果
                    await this.loadResults();
                } else {
                    this.errorMessage = result.message || '搜索失败';
                }
                
            } catch (error) {
                console.error('搜索出错:', error);
                this.errorMessage = '网络错误，请检查服务器是否运行';
            } finally {
                this.isSearching = false;
            }
        },
        
        async loadResults() {
            try {
                const response = await fetch('/api/results');
                const result = await response.json();
                
                if (result.success) {
                    this.searchResults = result.data;
                    this.currentFiles = result.files;
                } else {
                    this.errorMessage = result.message || '无法加载结果';
                }
                
            } catch (error) {
                console.error('加载结果出错:', error);
                this.errorMessage = '无法加载搜索结果';
            }
        },
        
        async viewSummary(type) {
            if (!this.currentFiles[type]) {
                alert('没有可查看的摘要文件');
                return;
            }
            
            this.showSummaryModal = true;
            this.summaryModalTitle = type === 'detailed' ? '详细摘要' : '简洁摘要';
            this.summaryModalData = null;
            
            try {
                const response = await fetch(`/api/view/${type}/${this.currentFiles[type]}`);
                const result = await response.json();
                
                if (result.success) {
                    this.summaryModalData = result.data;
                } else {
                    alert('无法加载摘要内容: ' + (result.message || '未知错误'));
                    this.closeSummaryModal();
                }
                
            } catch (error) {
                console.error('加载摘要出错:', error);
                alert('网络错误，无法加载摘要内容');
                this.closeSummaryModal();
            }
        },
        
        closeSummaryModal() {
            console.log('关闭模态框被调用');
            this.showSummaryModal = false;
            this.summaryModalTitle = '';
            this.summaryModalData = null;
        },
        
        // 格式化日期
        formatDate(dateString) {
            const date = new Date(dateString);
            return date.toLocaleDateString('zh-CN');
        },
        
        // 截断长文本
        truncateText(text, maxLength = 200) {
            if (text.length <= maxLength) return text;
            return text.substring(0, maxLength) + '...';
        }
    },
    
    mounted() {
        // 页面加载时尝试加载之前的结果
        this.loadResults();
        
        // 添加ESC键关闭模态框
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.showSummaryModal) {
                this.closeSummaryModal();
            }
        });
    }
}).mount('#app');
