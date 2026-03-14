/**
 * 智能验证功能
 * 三层验证系统 + AI辅助（可选）
 */

// 智能验证漏洞
async function smartVerifyVulnerability(vulnIndex) {
  // 确保所有依赖都已加载
  if (typeof vulnerabilities === 'undefined') {
    console.error('vulnerabilities array not found');
    alert('错误：漏洞数据未加载，请刷新页面重试');
    return;
  }
  
  if (typeof escapeHtml === 'undefined') {
    console.error('escapeHtml function not found');
    alert('错误：页面未完全加载，请刷新页面重试');
    return;
  }
  
  if (typeof addLog === 'undefined') {
    console.error('addLog function not found');
    // addLog 不是必需的，可以继续
  }
  
  const vuln = vulnerabilities[vulnIndex];
  if (!vuln) {
    console.error('Vulnerability not found at index:', vulnIndex);
    alert('错误：未找到漏洞数据');
    return;
  }
  
  // 获取UI元素
  const resultDiv = document.getElementById(`smartTestResult${vulnIndex}`);
  const statusSpan = resultDiv.querySelector('.test-status');
  const contentDiv = resultDiv.querySelector('.test-result-content');
  const useAICheckbox = document.getElementById(`useAI${vulnIndex}`);
  
  // 显示加载状态
  resultDiv.style.display = 'block';
  statusSpan.textContent = '⏳ 智能验证中...';
  statusSpan.className = 'test-status testing';
  
  // 显示验证过程
  contentDiv.innerHTML = `
    <div class="verification-progress">
      <div class="progress-step active">
        <span class="step-icon">🔍</span>
        <span class="step-text">第1层：规则引擎验证...</span>
      </div>
      <div class="progress-step">
        <span class="step-icon">🎯</span>
        <span class="step-text">第2层：自适应探测...</span>
      </div>
      <div class="progress-step">
        <span class="step-icon">🤖</span>
        <span class="step-text">第3层：AI辅助生成...</span>
      </div>
    </div>
  `;
  
  try {
    const useAI = useAICheckbox ? useAICheckbox.checked : false;
    
    // 调用智能验证API
    const response = await fetch('/api/verify/smart', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        location: vuln.location,
        vuln_type: vuln.vulnType,
        severity: vuln.severity,
        description: vuln.description || '',
        payload: vuln.payload || '',
        use_ai: useAI,
        ai_provider: useAI ? 'qwen' : null
      })
    });
    
    const result = await response.json();
    
    if (result.success && result.confirmed) {
      // 验证成功
      statusSpan.textContent = '✅ 验证成功';
      statusSpan.className = 'test-status success';
      
      const confidencePercent = (result.confidence * 100).toFixed(1);
      const methodName = getMethodDisplayName(result.method);
      
      contentDiv.innerHTML = `
        <div class="test-success">
          <div class="success-header">
            <span class="success-icon">✅</span>
            <span class="success-title">漏洞已确认！</span>
          </div>
          
          <div class="verification-details">
            <div class="detail-row">
              <span class="detail-label">验证方法:</span>
              <span class="detail-value method-badge">${methodName}</span>
            </div>
            
            <div class="detail-row">
              <span class="detail-label">置信度:</span>
              <span class="detail-value confidence-badge">${confidencePercent}%</span>
            </div>
            
            <div class="detail-row">
              <span class="detail-label">成功Payload:</span>
              <code class="success-payload">${escapeHtml(result.payload)}</code>
            </div>
            
            ${result.evidence && result.evidence.length > 0 ? `
            <div class="detail-row">
              <span class="detail-label">证据:</span>
              <div class="evidence-list">
                ${result.evidence.map(e => `<span class="evidence-item">✓ ${e}</span>`).join('')}
              </div>
            </div>
            ` : ''}
            
            <div class="detail-row">
              <span class="detail-label">响应长度:</span>
              <span class="detail-value">${result.response_length} bytes</span>
            </div>
            
            ${result.response_snippet ? `
            <div class="response-preview">
              <div class="preview-header">响应片段:</div>
              <pre class="preview-content">${escapeHtml(result.response_snippet)}</pre>
            </div>
            ` : ''}
          </div>
          
          <div class="success-message">${result.message}</div>
        </div>
      `;
      
      // 更新漏洞状态
      vuln.confirmed = true;
      vuln.payload = result.payload;
      
      if (typeof addLog !== 'undefined') {
        addLog('success', `智能验证成功: ${vuln.vulnType} - ${methodName}`);
      }
      
    } else if (result.success && !result.confirmed) {
      // 验证失败（所有方法都失败）
      statusSpan.textContent = '❌ 未确认';
      statusSpan.className = 'test-status error';
      
      contentDiv.innerHTML = `
        <div class="test-failure">
          <div class="failure-icon">❌</div>
          <div class="failure-title">无法确认漏洞</div>
          <div class="failure-message">${result.message}</div>
          <div class="failure-hint">
            <strong>可能的原因:</strong>
            <ul>
              <li>网站已修复此漏洞</li>
              <li>存在WAF/输入过滤</li>
              <li>需要特定的请求头或Cookie</li>
              <li>漏洞存在但需要更复杂的利用链</li>
            </ul>
          </div>
          <div class="failure-suggestion">
            💡 建议: 尝试勾选"使用AI"选项，让AI分析并生成更智能的payload
          </div>
        </div>
      `;
      
      if (typeof addLog !== 'undefined') {
        addLog('warning', `智能验证失败: ${vuln.vulnType} - 无法确认`);
      }
      
    } else {
      // 错误
      statusSpan.textContent = '❌ 验证失败';
      statusSpan.className = 'test-status error';
      contentDiv.innerHTML = `
        <div class="test-error">
          验证失败: ${escapeHtml(result.message || '未知错误')}
        </div>
      `;
      if (typeof addLog !== 'undefined') {
        addLog('error', `智能验证错误: ${result.message}`);
      }
    }
    
  } catch (error) {
    statusSpan.textContent = '❌ 验证失败';
    statusSpan.className = 'test-status error';
    contentDiv.innerHTML = `
      <div class="test-error">
        验证失败: ${escapeHtml(error.message)}
      </div>
    `;
    if (typeof addLog !== 'undefined') {
      addLog('error', `智能验证错误: ${error.message}`);
    }
  }
}

// 获取方法显示名称
function getMethodDisplayName(method) {
  const methodNames = {
    'rule': '第1层-规则引擎',
    'adaptive-depth': '第2层-深度探测',
    'adaptive-URL编码': '第2层-URL编码',
    'adaptive-双重编码': '第2层-双重编码',
    'adaptive-点号绕过': '第2层-点号绕过',
    'adaptive-null': '第2层-NULL字节',
    'ai-assisted': '第3层-AI辅助',
    'all_failed': '所有方法失败',
    'error': '错误'
  };
  return methodNames[method] || method;
}

// 导出函数
window.smartVerifyVulnerability = smartVerifyVulnerability;
