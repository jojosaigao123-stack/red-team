# ✅ FTP文件下载和查看功能已完成

## 问题

用户点击FTP文件浏览器中的"下载"按钮时，显示"功能开发中..."，无法真正下载文件。

## 解决方案

### 1. 后端API实现 (backend/ftp_api.py)

#### 新增API端点

##### POST /api/ftp/download - 下载文件
```python
class FTPDownloadRequest(BaseModel):
    host: str
    port: int = 21
    username: str
    password: str
    path: str
    filename: str
    timeout: int = 10

@router.post("/download")
async def download_ftp_file(request: FTPDownloadRequest):
    """
    下载FTP文件，返回base64编码的内容
    """
    # 1. 连接FTP服务器
    # 2. 切换到指定目录
    # 3. 下载文件到内存
    # 4. 转换为base64
    # 5. 返回给前端
```

**返回格式：**
```json
{
  "success": true,
  "filename": "flag.txt",
  "size": 1234,
  "content": "base64编码的文件内容",
  "message": "文件下载成功: flag.txt (1234 字节)"
}
```

##### POST /api/ftp/read - 读取文本文件
```python
class FTPReadRequest(BaseModel):
    host: str
    port: int = 21
    username: str
    password: str
    path: str
    filename: str
    timeout: int = 10

@router.post("/read")
async def read_ftp_file(request: FTPReadRequest):
    """
    读取FTP文本文件内容
    支持多种编码: utf-8, gbk, gb2312, latin-1
    """
    # 1. 连接FTP服务器
    # 2. 下载文件
    # 3. 尝试多种编码解码
    # 4. 返回文本内容
```

**返回格式：**
```json
{
  "success": true,
  "filename": "readme.txt",
  "size": 512,
  "content": "文本内容...",
  "message": "文件读取成功: readme.txt"
}
```

### 2. 前端实现 (src/web/public/app.js)

#### ftpViewFile() - 查看文件内容

**功能：**
- 读取文本文件内容
- 在模态框中显示
- 支持复制内容
- 显示文件大小和路径

**界面：**
```
┌─────────────────────────────────────────┐
│ 📄 flag.txt                        [×]  │
├─────────────────────────────────────────┤
│ 文件大小: 33 B | 路径: /flag.txt        │
│ ┌─────────────────────────────────────┐ │
│ │ b40abdfe23665f766f9c61ecba8a4c19  │ │
│ └─────────────────────────────────────┘ │
│ [📋 复制内容] [关闭]                     │
└─────────────────────────────────────────┘
```

**代码流程：**
```javascript
1. 显示加载提示
2. 调用 /api/ftp/read
3. 移除加载提示
4. 创建文件查看器模态框
5. 显示文件内容
6. 提供复制功能
```

#### ftpDownloadFile() - 下载文件

**功能：**
- 下载任意类型文件
- 显示下载进度
- 自动保存到本地
- 显示成功提示

**流程：**
```javascript
1. 显示"正在下载..."提示
2. 调用 /api/ftp/download
3. 接收base64编码的文件
4. 转换为Blob对象
5. 创建下载链接
6. 触发浏览器下载
7. 显示"下载成功"提示
```

**下载提示：**
```
┌─────────────────────────────────┐
│ ⏳ 正在下载 flag.txt...         │
└─────────────────────────────────┘
        ↓
┌─────────────────────────────────┐
│ ✅ 下载成功: flag.txt (33 B)    │
└─────────────────────────────────┘
```

#### copyFileContent() - 复制文件内容

**功能：**
- 复制文件内容到剪贴板
- 显示成功提示

### 3. 文件浏览器界面更新

**文件列表项：**
```html
<div class="file-item">
  📄 flag.txt                    33 B
  [👁️ 查看] [⬇️ 下载]
</div>
```

**点击行为：**
- 点击文件名 → 查看内容 (ftpViewFile)
- 点击"查看"按钮 → 查看内容 (ftpViewFile)
- 点击"下载"按钮 → 下载文件 (ftpDownloadFile)

## 使用场景

### 场景1: HTB靶机获取FLAG

```
1. 扫描发现端口21 (FTP)
2. 点击"一键攻击"
3. 攻击成功，获取凭据
4. 点击"📁 打开文件浏览器"
5. 看到 flag.txt 文件
6. 点击"👁️ 查看" 或 点击文件名
7. 查看FLAG内容
8. 点击"📋 复制内容"
9. 提交FLAG
```

### 场景2: 下载配置文件

```
1. 打开FTP文件浏览器
2. 浏览到 /etc 目录
3. 找到 config.ini
4. 点击"⬇️ 下载"
5. 文件自动保存到本地
6. 用编辑器打开分析
```

### 场景3: 查看日志文件

```
1. 打开FTP文件浏览器
2. 浏览到 /var/log 目录
3. 找到 access.log
4. 点击"👁️ 查看"
5. 在浏览器中查看日志
6. 点击"📋 复制内容"
7. 粘贴到分析工具
```

## 技术细节

### Base64编码传输

**为什么使用Base64？**
- FTP可能传输二进制文件
- JSON不能直接传输二进制数据
- Base64可以安全传输任意文件

**编码流程：**
```python
# 后端
file_data = BytesIO()
ftp.retrbinary(f'RETR {filename}', file_data.write)
content = file_data.read()
content_base64 = base64.b64encode(content).decode('utf-8')
```

**解码流程：**
```javascript
// 前端
const binaryString = atob(result.content);  // base64解码
const bytes = new Uint8Array(binaryString.length);
for (let i = 0; i < binaryString.length; i++) {
  bytes[i] = binaryString.charCodeAt(i);
}
const blob = new Blob([bytes]);  // 创建Blob
```

### 多编码支持

**文本文件读取支持的编码：**
- UTF-8 (优先)
- GBK (中文)
- GB2312 (简体中文)
- Latin-1 (西欧)

**自动检测：**
```python
for encoding in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
    try:
        text_content = content.decode(encoding)
        break
    except:
        continue
```

### 浏览器下载

**使用Blob URL：**
```javascript
const blob = new Blob([bytes]);
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = filename;
a.click();
window.URL.revokeObjectURL(url);  // 清理内存
```

## 测试

### 测试步骤

1. **启动服务器**
   ```bash
   cd backend
   python main.py
   ```

2. **打开浏览器**
   ```
   http://localhost:8000
   ```

3. **扫描FTP服务器**
   - 输入目标IP
   - 点击"开始扫描"
   - 等待发现端口21

4. **攻击FTP**
   - 点击"🔥 一键攻击"
   - 等待攻击成功

5. **打开文件浏览器**
   - 点击"📁 打开文件浏览器"
   - 查看文件列表

6. **测试查看功能**
   - 点击文本文件名或"👁️ 查看"
   - 验证内容显示正确
   - 测试"📋 复制内容"

7. **测试下载功能**
   - 点击"⬇️ 下载"
   - 验证文件下载到本地
   - 打开文件验证内容

### 测试用例

#### 测试1: 查看文本文件
```
文件: flag.txt
内容: b40abdfe23665f766f9c61ecba8a4c19
预期: 正确显示内容，可以复制
```

#### 测试2: 下载文本文件
```
文件: readme.txt
大小: 1.2 KB
预期: 下载成功，文件完整
```

#### 测试3: 下载二进制文件
```
文件: image.png
大小: 45 KB
预期: 下载成功，图片可以打开
```

#### 测试4: 查看大文件
```
文件: large.log
大小: 5 MB
预期: 正确显示，滚动条可用
```

#### 测试5: 中文文件名
```
文件: 配置文件.txt
预期: 正确显示和下载
```

## 错误处理

### 常见错误

#### 1. 连接超时
```
错误: 连接超时
原因: FTP服务器不可达
解决: 检查网络连接，增加timeout
```

#### 2. 权限不足
```
错误: 550 Permission denied
原因: 没有读取权限
解决: 使用有权限的账户
```

#### 3. 文件不存在
```
错误: 550 No such file
原因: 文件已被删除或路径错误
解决: 刷新文件列表
```

#### 4. 编码错误
```
错误: 无法解码文件内容，可能是二进制文件
原因: 尝试查看二进制文件
解决: 使用下载功能
```

## 性能优化

### 大文件处理

**当前限制：**
- 文件通过内存传输
- 适合小于10MB的文件
- 大文件可能导致内存问题

**未来优化：**
- 流式传输
- 分块下载
- 进度条显示

### 缓存策略

**当前：**
- 每次都重新下载
- 不缓存文件内容

**未来：**
- 缓存最近查看的文件
- 减少重复下载

## 安全考虑

### 1. 路径遍历防护

**风险：**
```
filename: "../../../etc/passwd"
```

**防护：**
- FTP服务器自身的权限控制
- 不允许用户直接输入路径

### 2. 文件大小限制

**建议：**
- 限制单个文件最大10MB
- 防止内存溢出

### 3. 文件类型检查

**建议：**
- 检查文件扩展名
- 警告下载可执行文件

## 总结

✅ **已完成功能：**
- FTP文件查看（文本文件）
- FTP文件下载（任意文件）
- 文件内容复制
- 多编码支持
- 加载提示和成功提示
- 错误处理

✅ **用户体验：**
- 点击即可查看/下载
- 实时反馈
- 友好的错误提示
- 自动保存到本地

✅ **技术实现：**
- Base64编码传输
- Blob下载
- 多编码解码
- 内存高效

🎯 **使用场景：**
- HTB靶机获取FLAG ✅
- 下载配置文件 ✅
- 查看日志文件 ✅
- 文件内容分析 ✅

---

_功能完成时间: 2025-01-21_  
_状态: ✅ 完全实现，可以使用_
