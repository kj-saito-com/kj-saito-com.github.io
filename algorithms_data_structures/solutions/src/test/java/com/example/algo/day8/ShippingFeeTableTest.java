package com.example.algo.day8;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.HashMap;
import java.util.Map;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習3-1 のテスト（このファイルは変更しない）。
 */
class ShippingFeeTableTest {

    /** 0円以上は800円、3,000円以上は500円、5,000円以上は0円 */
    private final ShippingFeeTable table = new ShippingFeeTable(Map.of(5_000, 0, 0, 800, 3_000, 500));

    /** amount の送料が expected になることを確かめる。例外になったときも失敗する */
    private static void assertFee(int expected, ShippingFeeTable table, int amount) {
        int actual;
        try {
            actual = table.feeFor(amount);
        } catch (IllegalArgumentException e) {
            throw new AssertionError(amount + " 円の送料は " + expected + " 円のはずですが、例外になりました（" + e.getMessage() + "）", e);
        }
        assertEquals(expected, actual, amount + " 円の送料が違います");
    }

    @Test
    @DisplayName("下限の金額とちょうど同じなら、その段階の送料")
    void onBoundary() {
        assertFee(800, table, 0);
        assertFee(500, table, 3_000);
        assertFee(0, table, 5_000);
    }

    @Test
    @DisplayName("段階の途中の金額なら、その段階の送料（下限の1円前は、まだ前の段階）")
    void betweenBoundaries() {
        assertFee(800, table, 1);
        assertFee(800, table, 2_999);
        assertFee(500, table, 3_001);
        assertFee(500, table, 4_999);
    }

    @Test
    @DisplayName("一番大きい下限より大きい金額なら、最後の段階の送料")
    void aboveLast() {
        assertFee(0, table, 5_001);
        assertFee(0, table, Integer.MAX_VALUE);
    }

    @Test
    @DisplayName("当てはまる段階がなければ IllegalArgumentException（メッセージに金額が入る）")
    void noStep() {
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class, () -> table.feeFor(-1));
        assertTrue(e.getMessage().contains("-1"), "メッセージに、調べた金額を入れます");
        ShippingFeeTable empty = new ShippingFeeTable(Map.of());
        e = assertThrows(IllegalArgumentException.class, () -> empty.feeFor(1_234));
        assertTrue(e.getMessage().contains("1234"), "メッセージに、調べた金額を入れます");
    }

    @Test
    @DisplayName("作ったあとで元の Map を変えても、送料は変わらない")
    void copiesMap() {
        Map<Integer, Integer> source = new HashMap<>(Map.of(0, 800));
        ShippingFeeTable copied = new ShippingFeeTable(source);
        source.put(0, 9_999);
        assertFee(800, copied, 0);
    }

    @Test
    @DisplayName("10万段階の表を10万回引いても、1秒以内に終わる")
    void fastEnough() {
        int n = 100_000;
        Map<Integer, Integer> many = new HashMap<>();
        for (int i = 0; i < n; i++) {
            many.put(i * 10, i);
        }
        ShippingFeeTable large = new ShippingFeeTable(many);
        assertTimeoutPreemptively(Duration.ofSeconds(1), () -> {
            for (int i = 0; i < n; i++) {
                assertFee(i, large, i * 10 + 5);
            }
        }, "1秒以内に終わりませんでした。1段階ずつ調べずに、TreeMap のメソッドで引きます");
    }
}
