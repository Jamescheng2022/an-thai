# AN-THAI V1.1 — Owner consolidated execution prompt (2026-11-29)

执行人：现有 AN-THAI V1.1 Lead (R2)。在当前窗口内合并执行；不另开开发项目或扩大功能。仓库 Jamescheng2022/an-thai。先核对 main 最新提交和实际生产版本、现有工作分支及未合并 PR，避免覆盖 R2 已完成的工作。历史生产基线 a4e051d / dpl_2JLcEE864M5hnt8gg5dPe2Z1YPxs；PR #40 为 Resend 安全诊断修复，保留。Owner 已明确本轮为商业文案纠偏及 About Us 资质展示、遗漏验收收尾，不是重新设计。

## 1. 商业原则（强制）
像一家真正国际工程公司的市场部门写网站：自信、专业、简洁、积极，让客户看懂能购买什么、能委托什么、如何合作。不将工程公司弱化为咨询中介，不用网站充当法律声明，不主动排除真实能承接的业务。直接服务、供货、承包与整合合作资源都是商业能力；不虚构资质、厂家授权、自有厂房、设备、项目、客户、业绩、技术参数或保修承诺。必要工程方法限制、法定披露及隐私说明保留。实际签约主体、项目资质、责任和履约范围在报价、合同和实施阶段明确。不得以此原则为由作不实宣传。

## 2. 四大业务（Owner 已确认钢结构双模式和水泥矿山 EP/EPC）
01 Testing & Engineering Services：SLT/PDA/PIT/CSL、地勘、结构与材料检测、基坑及结构监测、建筑/结构/机电等全专业设计转图报建、工程咨询、业主方 QA/QC 和工程质量监督。明确 PIT 不等于承载力检测。专业标准、检测能力及合作资质按证据确认。
02 Steel Structures & Procurement：直接承接钢结构供货与独立买方采购代理并存，客户可选择。前者是钢结构及配件/成套供货、详图、制造、QA/QC、国际交付；后者为询价比价、工厂评估、生产跟踪、质量检验与装运验证，透明区分商业角色。不再用 exclusively buyer-side 等描述整个公司。不得把伙伴工厂写成自有厂。PEB、重钢、厂房仓库、空间结构、管廊、工业构件等展示真实资源。中国及越南制造资源。
03 Cement & Mining Engineering：单机设备、成套工艺装备、整厂 EP 和 EPC、设备采购供货、设计、施工安装、调试、技改、扩产、节能环保。覆盖水泥生产线、熟料、粉磨站、破碎筛分、选矿、输送储运、烧成、收尘、电气自动化和备件。删除 excluding EPC/non-EPC/excluding civil works/MEP erection 等笼统排除。
04 Testing & Measurement Equipment：真正的专业仪器销售和成套系统供应，而非仅协调。PIT、PDA、CSL、静载系统、传感器、荷载/位移、监测及 DAQ；设备选型、配置、校准安排、技术支持；具体培训、售后及授权按真实能力。删除 not claiming OEM manufacturing、未经证实 authorized supply 等措辞。

以上文案基准详见同目录 ANTHAI_MASTER_COPY.md；完整英文文案先供 Owner 审核，不机械逐句翻译或自行缩小范围。

## 3. About Us 企业资质
按 ANTHAI_COMPANY_CREDENTIALS.md 实施。公司简介下方、四大业务上方新增 Licenses & Corporate Credentials，桌面双栏、移动单栏。真实 COE 企业执业许可证图片支持放大及下载。证书编号 3201/68，有效期 2025-05-13 至 2028-05-12（原图转录，发布前核实）。DBD 编号 0105568029775；企业注册日期和资本为第三方公开资料，官方复核后才可选择展示。DBD 和 COE 官方查询链接及明确标注为查询入口的二维码；候选直达链接必须浏览器验证，不可用则回退官方门户和可复制编号。不要生成假政府认证二维码，不要修改原证书。原图 QR 未成功解码，不宣称已独立官方核验。导入 Owner 提供的素材 ZIP，校验哈希和实际文件，确认二维码可扫描；不得使用占位图。
**Owner 最终指令：全站只显示当前实际办公室地址，不显示注册地址。** 沿用网站 Bangkok Office 1339 Arwan Building, Pracharat 1 Rd, Wongsawang, Bangsue District, Bangkok 10800, Thailand；核实拼写即可，不擅自换地址。DBD 官方登记网页自行显示的登记信息不需要复制到本站。不要在页脚、SEO、结构化数据、地图或其他语言版本添加注册地址。

## 4. 全站内容一致性
检查首页、四大业务页、About、工程经验/案例、Insights、Contact、404、所有导航和页脚、CTA、图注、alt/aria/placeholder、询盘分类、SEO title/description、OG、结构化数据、语言切换、公共组件、运行时文案以及构建生成文件。去掉不必要的 Role Clarification / Supply Clarification / Strict Governance Boundary、CANONICAL LIVE URL（改 Read Article）及类似内部术语。原有案例页如只是能力说明，改 Engineering Experience 或相符名称；不虚构工程案例。现有四业务架构不变，不增加第五板块。
源文案涉及 HTML、assets/js/i18n-data.js（每种语言 422 条键）、scripts/translations.txt（602 条旧映射）、scripts/localize.py、scripts/build-static.cjs。检查旧翻译覆盖、硬编码和构建回退，统一英文基准后准确翻译中文、泰文，三语人工/浏览器比对。已关闭的 AI 文案可保留在内部字典，严禁显示客户入口。
之前静态核查底稿： https://chatgpt.com/space/page_8d3f50e3ba608191b3a6770171e38dcd
三语原文库： https://chatgpt.com/space/page_c432cf828828819198886ac12652f967 ; https://chatgpt.com/space/page_7fe8567e6ae0819191eed07d12c6fef4 ; https://chatgpt.com/space/page_b84bcc8fe8ec81918b77d83fc86547a6
旧映射： https://chatgpt.com/space/page_a703ccac7b0c81918b3cb76dcbc323f1
技术文章： https://chatgpt.com/space/page_aa0fc1f035a081918831a8804676c5ae
如无法访问上述个人页面，直接从仓库重建内容审阅清单，不阻塞。
技术文章的案例、数值、标准、引用须核实，不得以营销原则修改技术事实。PR #37/#38 独立处理；不发布未核实的金额（如 14 万美元）和参数。

## 5. 保留现有系统，禁止重复折腾
保留 Blueprint 主题、成熟布局、真实相关配图、现有 URL 及 SEO 资产。仅修正不相关/重复/误导性图片，资质证书模块是唯一新增展示内容。不把通用行业图片标成安泰实绩；记录来源、版权和适用性。禁止重做 UI、拓展独立功能或改变 SourceRating 集成架构。
AI 客服与聊天室全部入口默认关闭，保留原代码和适配器。询盘走已恢复的 Resend 表单，直接邮箱、LINE、WhatsApp、WeChat 兜底。
公开邮箱 info@an-thai.com；发送 enquiry@an-thai.com；收件 anthaicheng@gmail.com。不要改密钥、DNS、邮件权限、Preview/Production 隔离，不输出秘密。PR #40 日志保留且检查仅输出安全诊断。此前旧密钥失败原因未确定；旧部署重用旧环境变量的报告需结合实际部署方式确认。未来配置变更需验证新部署使用当前环境配置，而非只看 READY。当前成功邮件 requestId ANTHAI-RESEND-20261129-LFBXEI，Resend message ID 01a22787-b50c-74e4-bc54-ebd5f3267a4f（R2 已报告 Gmail 实收）。
历史故障已恢复，不重复追查或更换 SDK。仅做必要回归测试。保存任何密钥不进 Git。

## 6. 执行步骤及交付门禁
A. 核对生产基线及任务状态；合并本资料分支的文档到 R2 的工作分支，导入真实资质附件。不要直接合并生产 main。
B. 形成 ANTHAI_MASTER_COPY.md 完整英文明细审阅稿（逐页覆盖所有客户可见文字），用 ANTHAI_COPY_REVIEW.md 列旧文案、建议、事实待核实项、Owner 意见。先交 Owner 审阅；不把本文视为最终发布授权。
C. Owner 确认后实现中英泰三语；保留真实图片、现有 URL、301、内链、sitemap、robots、canonical/hreflang、GA4/GSC/AdSense/ads.txt。更新业务结构化信息但只显示办公室；不要为营销增加虚假评价或资质。
D. Draft PR + Preview；真浏览器 390px/768px/1440px 全部主要页面三语、导航、图片、证书查看/下载、二维码及官方入口、询盘成功/失败提示、无 AI 入口。确认 GA4 实际采集（不只静态 HTML），核实 AdSense 不退步；更新 V1.1-IMAGE-AUDIT.md / V1.1-SEO-ASSET-CHECK.md。避免不必要邮件，真实测试标 [TEST] 且只用公司自有地址；确认 Resend 接受和 Gmail 实收。
E. 独立代码/文案审查，Opus 补审（额度不足可明确记录 HOLD，不冒充完成），既往未完成的 390px、GA4 等验收补齐。Owner 明确授权后才合并/发布；不重复部署旧版本。
F. 生产回归：三个语言版本、主要路由、资质链接、无聊天入口、一次真实测试邮件到收件箱。交最终版本、PR、部署 ID、验收证据、遗留事项。全部通过即关闭专项，转日常维护和内容运营。资源回归 SourceRating Chat（Web、Android、iOS/PWA）及 AI 企业建站标准化。
G. 将商业营销文案、业务范围权威基准、三语一致性、真实资质展示、配置生效验证和安全可观测性沉淀到企业自动建站专家 Skill；只记录方法，不在本任务启动其他项目开发。
