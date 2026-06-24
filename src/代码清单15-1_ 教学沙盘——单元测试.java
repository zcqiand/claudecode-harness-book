// 教学沙盘：仅演示单元测试形态（纯函数 + 一个 @Test），真实测试见 ExpenseServiceTests
class TotalCalculator {
    static int calculateTotal(int[] amounts) {
        int sum = 0;
        for (int a : amounts) if (a > 0) sum += a;
        return sum;
    }
}

class TotalCalculatorTest {
    @org.junit.jupiter.api.Test
    void sumsOnlyPositiveAmounts() {
        org.junit.jupiter.api.Assertions.assertEquals(150, TotalCalculator.calculateTotal(new int[]{100, 50}));
        org.junit.jupiter.api.Assertions.assertEquals(0, TotalCalculator.calculateTotal(new int[]{-1, 0}));
        org.junit.jupiter.api.Assertions.assertEquals(0, TotalCalculator.calculateTotal(new int[]{}));
    }
}
// 教学沙盘结束