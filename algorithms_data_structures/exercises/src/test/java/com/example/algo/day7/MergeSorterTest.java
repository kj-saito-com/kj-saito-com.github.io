package com.example.algo.day7;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習4のテスト（このファイルは変更しない）。
 */
class MergeSorterTest {

    private static final Comparator<DeliveryOrder> BY_AMOUNT = Comparator.comparingInt(DeliveryOrder::amount);

    private final MergeSorter sorter = new MergeSorter();

    /** 金額だけを指定して、注文のリストを作る。注文番号は、prefix に1からの番号を付けたもの。このリストは書き換えられない */
    private static List<DeliveryOrder> orders(String prefix, int... amounts) {
        List<DeliveryOrder> orders = new ArrayList<>();
        for (int amount : amounts) {
            orders.add(new DeliveryOrder(prefix + (orders.size() + 1), amount, null));
        }
        return Collections.unmodifiableList(orders);
    }

    private static List<Integer> amounts(List<DeliveryOrder> orders) {
        return orders.stream().map(DeliveryOrder::amount).toList();
    }

    @Test
    @DisplayName("merge：2つのリストの注文が、小さい順に混ざる")
    void mergeMixed() {
        List<DeliveryOrder> merged = sorter.merge(
                orders("L", 200, 500, 2_000, 3_100), orders("R", 900, 1_400, 2_300, 4_000), BY_AMOUNT);
        assertEquals(List.of(200, 500, 900, 1_400, 2_000, 2_300, 3_100, 4_000), amounts(merged));
    }

    @Test
    @DisplayName("merge：right が先になくなっても、left の残りが全部入る")
    void mergeLeftRemains() {
        List<DeliveryOrder> merged = sorter.merge(orders("L", 500, 800, 900), orders("R", 100, 200), BY_AMOUNT);
        assertEquals(List.of(100, 200, 500, 800, 900), amounts(merged));
    }

    @Test
    @DisplayName("merge：left が先になくなっても、right の残りが全部入る")
    void mergeRightRemains() {
        List<DeliveryOrder> merged = sorter.merge(orders("L", 300), orders("R", 100, 500, 700), BY_AMOUNT);
        assertEquals(List.of(100, 300, 500, 700), amounts(merged));
    }

    @Test
    @DisplayName("merge：片方が0件なら、もう片方と同じ並びの、新しいリストになる")
    void mergeEmpty() {
        List<DeliveryOrder> orders = orders("A", 100, 200);
        List<DeliveryOrder> leftOnly = sorter.merge(orders, List.of(), BY_AMOUNT);
        assertEquals(orders, leftOnly);
        assertNotSame(orders, leftOnly, "left をそのまま返さずに、新しいリストを返します");
        List<DeliveryOrder> rightOnly = sorter.merge(List.of(), orders, BY_AMOUNT);
        assertEquals(orders, rightOnly);
        assertNotSame(orders, rightOnly, "right をそのまま返さずに、新しいリストを返します");
    }

    @Test
    @DisplayName("merge：同じ金額なら、left の注文が先になる")
    void mergeTie() {
        List<DeliveryOrder> merged = sorter.merge(orders("L", 500, 900), orders("R", 500, 900), BY_AMOUNT);
        assertEquals(List.of("L1", "R1", "L2", "R2"), merged.stream().map(DeliveryOrder::orderNo).toList());
    }

    @Test
    @DisplayName("merge：金額の大きい順の Comparator を渡せば、大きい順に混ざる")
    void mergeFollowsComparator() {
        List<DeliveryOrder> merged = sorter.merge(
                orders("L", 900, 500), orders("R", 800, 100), BY_AMOUNT.reversed());
        assertEquals(List.of(900, 800, 500, 100), amounts(merged), "順番は、渡された comparator で決めます");
    }

    @Test
    @DisplayName("merge：1,000件どうしなら、比べるのは1,999回以内")
    void mergeFewCompares() {
        int[] even = new int[1_000];
        int[] odd = new int[1_000];
        for (int i = 0; i < 1_000; i++) {
            even[i] = 2 * i;
            odd[i] = 2 * i + 1;
        }
        int[] count = {0};
        List<DeliveryOrder> merged = sorter.merge(orders("L", even), orders("R", odd), (a, b) -> {
            count[0]++;
            return BY_AMOUNT.compare(a, b);
        });
        assertEquals(2_000, merged.size(), "件数が違います");
        for (int i = 0; i < 2_000; i++) {
            assertEquals(i, merged.get(i).amount(), "添字 " + i + " の注文の金額が違います");
        }
        assertTrue(count[0] <= 1_999, "比べた回数が " + count[0] + " 回でした。"
                + "先頭どうしを1回比べるごとに、1件を merged に入れます（標準の sort は使わずに、自分で書いてください）");
    }

    @Test
    @DisplayName("merge：50万件どうしでも、3秒以内に終わる")
    void mergeFastEnough() {
        int n = 500_000;
        List<DeliveryOrder> left = new ArrayList<>(n);
        List<DeliveryOrder> right = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            left.add(new DeliveryOrder("L", 2 * i, null));
            right.add(new DeliveryOrder("R", 2 * i + 1, null));
        }
        List<DeliveryOrder> merged = assertTimeoutPreemptively(Duration.ofSeconds(3),
                () -> sorter.merge(left, right, BY_AMOUNT),
                "3秒以内に終わりませんでした。リストの途中に入れたり、先頭から取り除いたりすると、そのたびに後ろがずれます。"
                        + "merged の末尾に足していきます");
        assertEquals(2 * n, merged.size(), "件数が違います");
        for (int i = 0; i < 2 * n; i++) {
            assertEquals(i, merged.get(i).amount(), "添字 " + i + " の注文の金額が違います");
        }
    }

    @Test
    @DisplayName("sort：1万件でも、標準の sort と同じ結果になる（同じ金額は、元の順番のまま）")
    void sortSameAsStandard() {
        // 金額は1,000通りしかないので、同じ金額の注文がたくさんできる
        List<DeliveryOrder> orders = orders("A", new Random(1).ints(10_000, 0, 1_000).toArray());
        List<DeliveryOrder> expected = new ArrayList<>(orders);
        expected.sort(BY_AMOUNT);
        List<DeliveryOrder> actual = sorter.sort(orders, BY_AMOUNT);
        // 1万件を全部表示すると読めないので、違っていた最初の1件だけを表示する
        assertEquals(expected.size(), actual.size(), "件数が違います");
        for (int i = 0; i < expected.size(); i++) {
            assertEquals(expected.get(i), actual.get(i), "添字 " + i + " の注文が違います");
        }
    }

    @Test
    @DisplayName("sort：0件・1件なら、同じ並びのまま返る")
    void sortSmall() {
        assertEquals(List.of(), sorter.sort(List.of(), BY_AMOUNT));
        assertEquals(List.of(300), amounts(sorter.sort(orders("A", 300), BY_AMOUNT)));
    }
}
