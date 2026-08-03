// 反例：不要这么写。仅用于对比。
// model 为概念占位，仅示意多轮反复调用；真实项目里见 OpinionModelClient.chat。
String p1 = "帮我看一下报销单 42，给个审批意见";
String r1 = model.chat("你是助手", p1);
// r1 是一段自由文本，无法直接落库

String p2 = "请把刚才的意见整理成 JSON，包含结论和建议：" + r1;
String r2 = model.chat("你是助手", p2);
// r2 勉强是 JSON，但缺 reasoning 字段

String p3 = "补上 reasoning 字段，重新输出完整 JSON：" + r2;
String r3 = model.chat("你是助手", p3);
// r3 终于可用——但已经交互了 3 次
// 总计：3 次交互，约 6000 Token 消耗，且没有验证兜底