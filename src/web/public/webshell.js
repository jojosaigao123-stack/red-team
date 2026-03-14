/**
 * Webshell风格终端界面
 * 用于显示CVE验证结果
 */

class WebshellTerminal {
  constructor(containerId) {
    this.container = document.getElementById(containerId);
    this.history = [];
    this.currentIndex = 0;
    this.init();
  }

  init() {
    if (!this.container) return;

    this.container.innerHTML = `
      <div class="webshell-terminal">
        <div class="webshell-header">
          <span class="webshell-title">🖥️ CVE验证终端</span>
          <div class="webshell-controls">
            <button class="webshell-btn" onclick="webshellTerminal.clear()">清屏</button>
            <button class="webshell-btn" onclick="webshellTerminal.copy()">复制</button>
          </div>
        </div>
        <div class="webshell-output" id="webshellOutput"></div>
      </div>
    `;

    this.output = document.getElementById('webshellOutput');
  }

  addCommand(command, cveId = '') {
    const entry = document.createElement('div');
    entry.className = 'webshell-entry';
    
    const prompt = document.createElement('div');
    prompt.className = 'webshell-prompt';
    prompt.innerHTML = `<span class="webshell-user">root@scanner</span>:<span class="webshell-path">~</span>$ ${this.escapeHtml(command)}`;
    
    if (cveId) {
      const cveTag = document.createElement('span');
      cveTag.className = 'webshell-cve-tag';
      cveTag.textContent = cveId;
      prompt.appendChild(cveTag);
    }
    
    entry.appendChild(prompt);
    this.output.appendChild(entry);
    
    this.history.push({ command, cveId, entry });
    this.scrollToBottom();
    
    return entry;
  }

  addOutput(output, type = 'success') {
    const outputDiv = document.createElement('div');
    outputDiv.className = `webshell-result webshell-${type}`;
    outputDiv.textContent = output;
    
    this.output.appendChild(outputDiv);
    this.scrollToBottom();
  }

  addResult(result) {
    const resultDiv = document.createElement('div');
    resultDiv.className = 'webshell-result-box';
    
    // 状态行
    const statusLine = document.createElement('div');
    statusLine.className = 'webshell-status-line';
    
    const statusIcon = result.vulnerable ? '✅' : (result.error ? '❌' : '⚠️');
    const statusText = result.vulnerable ? '执行成功' : (result.error ? '执行失败' : '无法确认');
    const statusClass = result.vulnerable ? 'success' : (result.error ? 'error' : 'warning');
    
    statusLine.innerHTML = `
      <span class="webshell-status ${statusClass}">${statusIcon} ${statusText}</span>
      <span class="webshell-time">⏱️ ${result.execution_time.toFixed(2)}s</span>
      <span class="webshell-exit-code">退出码: ${result.exit_code}</span>
      <span class="webshell-confidence">可信度: ${this.getConfidenceBadge(result.confidence)}</span>
    `;
    
    resultDiv.appendChild(statusLine);
    
    // 输出内容
    if (result.output) {
      const outputPre = document.createElement('pre');
      outputPre.className = 'webshell-output-text';
      outputPre.textContent = result.output;
      resultDiv.appendChild(outputPre);
    }
    
    // 错误信息
    if (result.error) {
      const errorDiv = document.createElement('div');
      errorDiv.className = 'webshell-error-text';
      errorDiv.textContent = `错误: ${result.error}`;
      resultDiv.appendChild(errorDiv);
    }
    
    // 证据
    if (result.evidence) {
      const evidenceDiv = document.createElement('div');
      evidenceDiv.className = 'webshell-evidence';
      evidenceDiv.innerHTML = `<strong>证据:</strong> ${this.escapeHtml(result.evidence)}`;
      resultDiv.appendChild(evidenceDiv);
    }
    
    // 原始响应（可折叠）
    if (result.raw_response) {
      const rawDiv = document.createElement('details');
      rawDiv.className = 'webshell-raw-response';
      rawDiv.innerHTML = `
        <summary>查看原始响应</summary>
        <pre>${this.escapeHtml(result.raw_response)}</pre>
      `;
      resultDiv.appendChild(rawDiv);
    }
    
    this.output.appendChild(resultDiv);
    this.scrollToBottom();
  }

  addLoading(message = '正在执行...') {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'webshell-loading';
    loadingDiv.innerHTML = `
      <span class="webshell-spinner"></span>
      <span>${message}</span>
    `;
    loadingDiv.id = 'webshellLoading';
    
    this.output.appendChild(loadingDiv);
    this.scrollToBottom();
    
    return loadingDiv;
  }

  removeLoading() {
    const loading = document.getElementById('webshellLoading');
    if (loading) {
      loading.remove();
    }
  }

  clear() {
    this.output.innerHTML = '';
    this.history = [];
    this.addOutput('终端已清空', 'info');
  }

  copy() {
    const text = this.output.innerText;
    navigator.clipboard.writeText(text).then(() => {
      this.addOutput('已复制到剪贴板', 'info');
      setTimeout(() => {
        const lastEntry = this.output.lastChild;
        if (lastEntry && lastEntry.textContent.includes('已复制到剪贴板')) {
          lastEntry.remove();
        }
      }, 2000);
    });
  }

  scrollToBottom() {
    this.output.scrollTop = this.output.scrollHeight;
  }

  getConfidenceBadge(confidence) {
    const badges = {
      'high': '<span class="confidence-badge high">高</span>',
      'medium': '<span class="confidence-badge medium">中</span>',
      'low': '<span class="confidence-badge low">低</span>'
    };
    return badges[confidence] || badges['low'];
  }

  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
}

// 全局实例
let webshellTerminal = null;

// 初始化函数
function initWebshell(containerId = 'webshellContainer') {
  webshellTerminal = new WebshellTerminal(containerId);
  return webshellTerminal;
}

// 测试CVE漏洞（带webshell显示）
async function testCVEWithWebshell(cveId, targetUrl, command = 'whoami') {
  if (!webshellTerminal) {
    console.error('Webshell terminal not initialized');
    return;
  }

  // 添加命令到终端
  webshellTerminal.addCommand(command, cveId);
  
  // 显示加载状态
  const loading = webshellTerminal.addLoading(`正在验证 ${cveId}...`);

  try {
    // 发送验证请求
    const response = await fetch(`${API_BASE}/api/cve/verify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        cve_id: cveId,
        target_url: targetUrl,
        command: command
      })
    });

    const result = await response.json();

    // 移除加载状态
    webshellTerminal.removeLoading();

    // 显示结果
    webshellTerminal.addResult(result);

    // 记录日志
    addLog(result.vulnerable ? 'success' : 'warning', 
           `CVE验证完成: ${cveId} - ${result.vulnerable ? '漏洞确认' : '未确认'}`);

    return result;

  } catch (error) {
    webshellTerminal.removeLoading();
    webshellTerminal.addOutput(`错误: ${error.message}`, 'error');
    addLog('error', `CVE验证失败: ${error.message}`);
    return null;
  }
}

// 导出
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { WebshellTerminal, initWebshell, testCVEWithWebshell };
}
