# Clash Verge 手动编辑配置文件

## 🎯 目标

由于Clash Verge界面不支持直接添加规则，我们需要手动编辑配置文件。

## 📋 步骤1: 找到配置文件

### 方法A: 通过Clash Verge界面

1. 打开Clash Verge
2. 点击左侧的 **"设置"** 图标（齿轮图标）
3. 找到 **"配置文件目录"** 或 **"Home Directory"** 或 **"数据目录"**
4. 点击 **"打开文件夹"** 或记下路径
5. 在那个文件夹中找 `.yaml` 或 `.yml` 文件

### 方法B: 常见位置

Clash Verge的配置文件通常在：

**Windows**:
```
C:\Users\你的用户名\AppData\Roaming\clash-verge\profiles\
C:\Users\你的用户名\.config\clash-verge\profiles\
```

**查找方法**:
1. 按 `Win + R`
2. 输入: `%APPDATA%\clash-verge`
3. 按回车
4. 进入 `profiles` 文件夹
5. 找到 `.yaml` 文件（可能有多个，找最近修改的）

---

## 📝 步骤2: 编辑配置文件

### 1. 备份原文件

**重要！** 先复制一份配置文件作为备份！

### 2. 用记事本打开配置文件

右键点击 `.yaml` 文件 → 选择 "打开方式" → "记事本"

### 3. 找到 `rules:` 部分

配置文件中会有一个 `rules:` 部分，看起来像这样：

```yaml
rules:
  - DOMAIN-SUFFIX,google.com,Proxy
  - DOMAIN-KEYWORD,youtube,Proxy
  - GEOIP,CN,DIRECT
  - MATCH,Proxy
```

### 4. 在 `rules:` 的**第一行**添加HTB规则

**在 `rules:` 下面的第一行添加**：

```yaml
rules:
  - IP-CIDR,10.10.0.0/16,DIRECT
  - IP-CIDR,10.129.0.0/16,DIRECT
  - DOMAIN-SUFFIX,google.com,Proxy
  - DOMAIN-KEYWORD,youtube,Proxy
  - GEOIP,CN,DIRECT
  - MATCH,Proxy
```

**注意事项**:
- 每行开头有 **2个空格** 的缩进
- 逗号后面有空格
- 不要用Tab键，只用空格
- HTB规则必须在最前面

### 5. 保存文件

按 `Ctrl + S` 保存

---

## 🔄 步骤3: 重启Clash Verge

1. 关闭Clash Verge（右键托盘图标 → 退出）
2. 重新打开Clash Verge
3. 配置会自动加载

---

## ✅ 步骤4: 验证配置

运行测试脚本：

```cmd
cd backend
python check_clash_interference.py
```

**期望看到**:
```
[+] 接收到数据: 52 字节  ← 成功！
```

如果看到这个，说明配置成功了！

---

## 📋 完整配置示例

```yaml
# Clash配置文件

port: 7890
socks-port: 7891
allow-lan: false
mode: rule
log-level: info

proxies:
  - name: "你的代理"
    type: ss
    server: example.com
    port: 443
    cipher: aes-256-gcm
    password: "password"

proxy-groups:
  - name: "Proxy"
    type: select
    proxies:
      - "你的代理"
      - DIRECT

rules:
  # ===== HTB直连规则（必须在最前面）=====
  - IP-CIDR,10.10.0.0/16,DIRECT
  - IP-CIDR,10.129.0.0/16,DIRECT
  # ===== HTB规则结束 =====
  
  # 下面是原有的规则
  - DOMAIN-SUFFIX,google.com,Proxy
  - DOMAIN-KEYWORD,youtube,Proxy
  - GEOIP,CN,DIRECT
  - MATCH,Proxy
```

---

## 🔧 故障排除

### 问题1: 找不到配置文件

**解决方法**:

1. 打开文件资源管理器
2. 在地址栏输入: `%APPDATA%`
3. 按回车
4. 找到 `clash-verge` 文件夹
5. 进入 `profiles` 文件夹
6. 找 `.yaml` 文件

### 问题2: 编辑后Clash报错

**原因**: YAML格式错误

**解决方法**:
1. 恢复备份文件
2. 重新编辑，注意：
   - 使用空格缩进（不要用Tab）
   - 逗号后面有空格
   - 冒号后面有空格
   - 不要有多余的空行

### 问题3: 编辑后仍然无法连接

**检查清单**:
- [ ] HTB规则在 `rules:` 的最前面
- [ ] 规则格式正确（逗号、空格）
- [ ] 已经重启Clash Verge
- [ ] OpenVPN仍在运行

---

## 🎯 快速操作清单

1. [ ] 找到Clash配置文件（`%APPDATA%\clash-verge\profiles\`）
2. [ ] 备份配置文件
3. [ ] 用记事本打开
4. [ ] 找到 `rules:` 部分
5. [ ] 在第一行添加两条HTB规则
6. [ ] 保存文件
7. [ ] 重启Clash Verge
8. [ ] 运行 `python backend/check_clash_interference.py` 测试
9. [ ] 运行 `python backend/meow_final_attack.py` 攻击

---

## 💡 如果实在不行

**临时方案**: 攻击HTB时临时关闭Clash

1. 右键Clash托盘图标 → 退出
2. 运行攻击脚本
3. 获取flag后重新启动Clash

**优点**: 简单快速
**缺点**: 每次都要手动操作

---

## 📞 需要帮助？

如果配置文件编辑有问题，可以：

1. 把配置文件内容发给我看
2. 我帮你检查格式
3. 或者提供正确的配置

---

**记住**: 配置文件是纯文本，不要害怕编辑，有备份就不怕出错！
