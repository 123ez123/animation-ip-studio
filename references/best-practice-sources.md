# 最佳实践与证据来源

本文件记录本技能为什么这样设计。最后核对日期：2026-07-24。链接和规则可能变化，正式项目仍要按当日、地区和平台重新查询。

## 1. 多 Agent 编排

- [OpenAI Codex Subagents](https://developers.openai.com/codex/subagents)：自定义角色应职责清楚、提示明确，并由总控按需委派。
- [OpenAI Agents SDK：多 Agent 编排](https://openai.github.io/openai-agents-python/multi_agent/)：管理者保留总控，专业角色处理窄任务；只有独立任务才适合并行。
- [Anthropic：Building Effective AI Agents](https://www.anthropic.com/engineering/building-effective-agents)：优先使用简单、可组合的流程；路由、并行、总控—执行者、评估—改进分别适用于不同问题。
- [Anthropic：多 Agent 研究系统](https://www.anthropic.com/engineering/multi-agent-research-system)：任务卡应写清目标、输出、工具、来源和边界；检索宜先广后窄，并保留证据和停止条件。
- [NIST AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)：明确责任、测试范围、不确定性、独立复核和继续/暂停决策。

因此本技能采用：一个总监、窄职责专家、最多三位并行、结构化任务卡、结果验收、创作与审查分离、人工确认和明确停止条件。

## 2. 市场、数据与未成年人研究

- [ICC/ESOMAR 2025 Code](https://standards.esomar.org/assets/documents/icc-esomar-code-2025.pdf)：要求方法、来源、质量控制、局限和参与者保护透明。
- [UK Government Data Quality Framework](https://www.gov.uk/government/publications/the-government-data-quality-framework/the-government-data-quality-framework-guidance)：数据质量应检查完整性、唯一性、一致性、及时性、有效性和准确性。
- [The Aqua Book](https://www.gov.uk/guidance/the-aqua-book)：分析应记录假设、版本、不确定性和独立质量保证。
- [UNICEF：涉及人的证据活动伦理政策](https://www.unicef.org/documents/policy-ethics-evidence-activities-involving-people-as-participants-subjects)：涉及儿童时，需要合适的同意、安全和退出机制。

因此本技能不允许把搜索摘要当证据、不允许把相关性写成因果、不允许把小样本写成整体市场结论，并要求未成年人研究最小化个人数据。

## 3. 角色记忆与动画表演

- [Isola 等：What Makes an Image Memorable?](https://people.csail.mit.edu/torralba/publications/WhatMakesAnImageMemorable.pdf)：图像记忆应通过受控重复识别、错误认熟和一致性实际测量。
- [Bainbridge 等：The Intrinsic Memorability of Face Photographs](https://wilmabainbridge.com/papers/jepg-2013.pdf)：正确命中与错误认熟需要分开，外观属性不能完全代替记忆测量。
- [CMU：Animated Characters’ Facial Motion Magnitude Influences Personality Perceptions](https://publications.ri.cmu.edu/evaluating-animated-characters-facial-motion-magnitude-influences-personality-perceptions)：动画动作会影响人格理解，且效果随风格和维度变化。
- [Purdue：From Silhouette to Soul](https://hammer.purdue.edu/articles/thesis/_b_FROM_SILHOUETTE_TO_SOUL_INVESTIGATING_THE_DESIGN_ELEMENTS_THAT_SHAPE_CHARACTER_APPEAL_IN_ANIMATION_b_/28899167)：轮廓、比例、颜色和服装等元素值得系统比较，但单一研究结果不能当普适规则。
- [国家知识产权局《商标侵权判断标准》](https://www.cnipa.gov.cn/art/2020/6/17/art_75_126939.html)：混淆风险需从相关公众角度进行整体和主要部分比较，并结合商品或服务。

这些资料支持“实际测试、记录误认、检查动作、独立碰撞筛查”，但不支持把固定 3 秒、固定样本数、固定锚点数或固定总分当成所有动画角色的科学通过线。因此本技能只把它们作为可调整的工作约束，正式通过标准必须在项目测试前确定。

## 4. 设计上的落地原则

1. 先写人物在压力下的独特选择和关系后果，再转成视觉与动作；
2. 先解决大轮廓、大比例和大色块，再决定小装饰；
3. “喜欢、看懂、记住、想继续看”分开测；
4. 造型测试和行为测试分开控制变量；
5. 出图前只能判定“设计就绪”，真实测试后才能写“通过 / 不通过 / 证据不足”；
6. 创意碰撞筛查不等于法律检索；
7. 任何生产锁定都要记录素材版本、独立复核人、批准人和重测触发条件。
