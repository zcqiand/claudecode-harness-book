"""
调试循环四步骤的Python实现
假设 -> 验证 -> 定位 -> 修复
"""
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger("debug_loop")

class DebugLoop:
    """科学调试循环实现"""

    def __init__(self, initial_hypothesis: str):
        self.hypothesis = initial_hypothesis  # 当前假设
        self.evidence: List[Dict[str, Any]] = []  # 收集的证据
        self.eliminated_hypotheses: List[str] = []  # 已排除的假设
        self.root_cause: Optional[str] = None  # 根本原因

    def verify(self, test_case: Dict[str, Any]) -> bool:
        """
        验证步骤：执行测试用例，检查假设是否成立
        返回True表示假设被支持，False表示假设被否定
        """
        logger.info(f"验证假设: {self.hypothesis}")
        logger.info(f"测试用例: {test_case}")

        # 模拟验证逻辑：检查假设是否与测试结果匹配
        expected = test_case.get("expected")
        actual = test_case.get("actual")

        if expected == actual:
            logger.info("假设被支持")
            self.evidence.append({
                "test": test_case,
                "result": "supported"
            })
            return True
        else:
            logger.info(f"假设被否定: 期望 {expected}, 实际 {actual}")
            self.evidence.append({
                "test": test_case,
                "result": "refuted"
            })
            self.eliminated_hypotheses.append(self.hypothesis)
            return False

    def narrow_down(self, suspects: List[str]) -> str:
        """
        定位步骤：使用二分查找定位法确定问题源
        suspects: 可疑代码位置列表
        返回最可疑的位置
        """
        logger.info(f"开始定位，共 {len(suspects)} 个可疑位置")

        # 二分查找：每次排除一半的可能性
        while len(suspects) > 1:
            mid = len(suspects) // 2
            first_half = suspects[:mid]
            second_half = suspects[mid:]

            logger.info(f"检查第一组: {first_half}")

            # 模拟检查逻辑：实际实现中会执行静态分析或运行测试
            has_issue_in_first = self._check_group(first_half)

            if has_issue_in_first:
                suspects = first_half
                logger.info("问题在第一组")
            else:
                suspects = second_half
                logger.info("问题在第二组")

        self.root_cause = suspects[0]
        logger.info(f"定位到问题源: {self.root_cause}")
        return suspects[0]

    def _check_group(self, code_locations: List[str]) -> bool:
        """模拟检查一组代码位置是否有问题"""
        # 实际实现中，这里会执行静态分析或运行测试
        return "expense_items" in str(code_locations)

    def fix(self, fix_description: str) -> bool:
        """
        修复步骤：根据定位结果实施修复
        返回True表示修复成功
        """
        logger.info(f"应用修复: {fix_description}")
        logger.info(f"根本原因: {self.root_cause}")

        # 模拟修复验证
        logger.info("验证修复结果...")
        return True

    def run(self, test_cases: List[Dict[str, Any]], suspects: List[str]) -> Dict[str, Any]:
        """
        运行完整的调试循环
        """
        logger.info("=" * 50)
        logger.info("开始调试循环")
        logger.info(f"初始假设: {self.hypothesis}")
        logger.info("=" * 50)

        # 步骤1：验证假设
        hypothesis_supported = any(self.verify(tc) for tc in test_cases)

        # 步骤2：如果假设被否定，使用二分查找定位
        if not hypothesis_supported:
            self.hypothesis = "报销明细的report_id无效"
            self.narrow_down(suspects)

        # 步骤3：修复
        if self.root_cause:
            fix_desc = "检查expense_items插入时report_id是否存在"
            self.fix(fix_desc)

        return {
            "hypothesis": self.hypothesis,
            "root_cause": self.root_cause,
            "evidence": self.evidence,
            "eliminated": self.eliminated_hypotheses
        }