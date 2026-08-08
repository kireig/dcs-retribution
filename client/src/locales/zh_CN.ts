const translations: Record<string, string> = {
  "Imagery Clarity": "清晰影像",
  "Imagery Firefly": "Firefly 影像",
  Topographic: "地形图",
  "Control points": "据点",
  Aircraft: "飞机",
  "Active combat": "当前战斗",
  "Air defenses": "防空单位",
  LORAD: "远程防空（LORAD）",
  MERAD: "中程防空（MERAD）",
  SHORAD: "近程防空（SHORAD）",
  AAA: "高炮（AAA）",
  Factories: "工厂",
  Ships: "舰船",
  "Other ground objects": "其他地面目标",
  "Supply routes": "补给路线",
  "Front lines": "前线",
  "Enemy SAM threat range": "敌方 SAM 威胁范围",
  "Enemy SAM detection range": "敌方 SAM 探测范围",
  "Enemy IADS Network": "敌方 IADS 网络",
  "Allied SAM threat range": "友方 SAM 威胁范围",
  "Allied SAM detection range": "友方 SAM 探测范围",
  "Allied IADS Network": "友方 IADS 网络",
  "Selected flight plan": "选中的飞行计划",
  "All blue flight plans": "所有蓝方飞行计划",
  "All red flight plans": "所有红方飞行计划",
  "Blue navmesh": "蓝方导航网格",
  "Red navmesh": "红方导航网格",
  "Join zones": "汇合区",
  "Hold zones": "等待区",
  "Culling exclusion zones": "裁剪排除区",
  Distance: "距离",
  "Waiting to recompute TOT...": "正在重新计算目标到达时间……",
  "Failed to set waypoint position": "设置航路点位置失败",
};

export function t(text: string): string {
  return translations[text] ?? text;
}

export function coalitionName(blue: boolean): string {
  return blue ? "蓝方" : "红方";
}
