---
name: spending-audit
description: Classify spending, audit subscriptions, propose cutbacks.
---

# Spending Audit

Turn a pasted statement or a list of transactions into categories, find leaks,
and propose a short list of cuts the user can actually execute.

## When to Use

- 用户贴了账单/流水，想知道“钱漏在哪”。
- 想审计订阅：重复订阅、涨价、已不用的服务。
- 月度或季度复盘支出结构，需要和上月对比。

## 步骤

1. **归一化**：日期、金额、商户、备注四列；同一商户的不同写法合并（如 `APPLE.COM/BILL`、`APPLE*ITUNES`）。
2. **归类**：住房、餐饮、交通、订阅、健康、学习、娱乐、人情、其他；无法判断的进“待确认”，不硬猜。
3. **订阅专项**：按商户 + 金额 + 周期识别周期性扣款，标出
   - 重复（同类两个服务）
   - 涨价（环比涨幅 ≥10%）
   - 僵尸（近 3 个周期无使用痕迹，需要用户确认）
4. **结构对比**：与上月/上季度同类支出对比，给出增减最多的三项。
5. **降本清单**：每项写清“砍掉/降档/年付换月付”的动作、预计年省金额、可逆性。

## 输出格式

| 类别 | 本月 | 上月 | 变化 | 备注 |
|---|---|---|---|---|

订阅表：

| 商户 | 金额 | 周期 | 状态 | 建议 |
|---|---|---|---|---|

最后给 3 条动作，按“年省金额 / 麻烦程度”排序。

## 边界

- 只处理用户主动提供的数据；不索取银行卡号、密码、验证码。
- 不自动取消订阅、不代付、不点“确认退订”类按钮；只给步骤和话术。
- 金额不确定时标“待确认”，不要用估算值冒充实际值。
