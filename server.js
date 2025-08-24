const express = require('express');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const app = express();
const PORT = 3000;

app.use(express.json());
app.use(express.static('frontend'));

// 调用Python脚本的API
app.post('/api/search', async (req, res) => {
    const { query, maxResults = 1, daysBack = 30 } = req.body;
    
    console.log(`开始搜索: ${query}`);
    
    try {
        // 调用Python脚本
        const pythonProcess = spawn('python3', ['run_workflow.py'], {
            cwd: __dirname,
            env: { ...process.env, QUERY: query, MAX_RESULTS: maxResults, DAYS_BACK: daysBack }
        });
        
        let output = '';
        let error = '';
        
        pythonProcess.stdout.on('data', (data) => {
            output += data.toString();
            console.log(`Python输出: ${data}`);
        });
        
        pythonProcess.stderr.on('data', (data) => {
            error += data.toString();
            console.error(`Python错误: ${data}`);
        });
        
        pythonProcess.on('close', (code) => {
            if (code === 0) {
                console.log('Python脚本执行成功');
                res.json({ success: true, output, message: '搜索完成' });
            } else {
                console.error(`Python脚本退出码: ${code}`);
                res.json({ success: false, error, message: '搜索失败' });
            }
        });
        
    } catch (err) {
        console.error('调用Python脚本时出错:', err);
        res.status(500).json({ success: false, error: err.message });
    }
});

// 获取最新结果文件的API
app.get('/api/results', (req, res) => {
    try {
        const summariesDir = path.join(__dirname, 'output', 'summaries');
        const recommendationsDir = path.join(__dirname, 'output', 'recommendations');
        
        // 获取最新的详细摘要文件
        const summaryFiles = fs.readdirSync(summariesDir)
            .filter(file => file.startsWith('detailed_summaries_'))
            .sort()
            .reverse();
        
        // 获取最新的简洁摘要文件
        const recommendationFiles = fs.readdirSync(recommendationsDir)
            .filter(file => file.startsWith('concise_summaries_'))
            .sort()
            .reverse();
        
        if (summaryFiles.length > 0) {
            const latestSummaryFile = path.join(summariesDir, summaryFiles[0]);
            const summaryData = JSON.parse(fs.readFileSync(latestSummaryFile, 'utf8'));
            
            res.json({
                success: true,
                data: summaryData,
                files: {
                    detailed: summaryFiles[0],
                    concise: recommendationFiles[0] || null
                }
            });
        } else {
            res.json({ success: false, message: '没有找到结果文件' });
        }
        
    } catch (err) {
        console.error('读取结果文件时出错:', err);
        res.status(500).json({ success: false, error: err.message });
    }
});

// 查看摘要的API
app.get('/api/view/:type/:filename', (req, res) => {
    const { type, filename } = req.params;
    
    let filePath;
    if (type === 'detailed') {
        filePath = path.join(__dirname, 'output', 'summaries', filename);
    } else if (type === 'concise') {
        filePath = path.join(__dirname, 'output', 'recommendations', filename);
    } else {
        return res.status(400).json({ success: false, error: '无效的文件类型' });
    }
    
    if (fs.existsSync(filePath)) {
        try {
            const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
            res.json({ success: true, data: data });
        } catch (err) {
            console.error('读取摘要文件时出错:', err);
            res.status(500).json({ success: false, error: '文件格式错误' });
        }
    } else {
        res.status(404).json({ success: false, error: '文件不存在' });
    }
});

// 下载文件的API
app.get('/api/download/:type/:filename', (req, res) => {
    const { type, filename } = req.params;
    
    let filePath;
    if (type === 'detailed') {
        filePath = path.join(__dirname, 'output', 'summaries', filename);
    } else if (type === 'concise') {
        filePath = path.join(__dirname, 'output', 'recommendations', filename);
    } else {
        return res.status(400).json({ error: '无效的文件类型' });
    }
    
    if (fs.existsSync(filePath)) {
        // 设置正确的响应头，强制下载
        res.setHeader('Content-Type', 'application/json');
        res.setHeader('Content-Disposition', `attachment; filename="${filename}"`);
        res.download(filePath);
    } else {
        res.status(404).json({ error: '文件不存在' });
    }
});

app.listen(PORT, () => {
    console.log(`服务器运行在 http://localhost:${PORT}`);
    console.log('前端界面已准备就绪！');
});
