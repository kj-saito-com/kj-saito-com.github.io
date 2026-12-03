package com.example.algo.day10;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNotSame;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.RandomAccess;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * 演習2の、結果のテスト（このファイルは変更しない）。
 * 直す前から、すべて緑。1か所直すたびに実行し、緑のままであることを確かめる。
 */
class NightlyJobTest {

    private final NightlyJob job = new NightlyJob();
    private final SlowNightlyJob slow = new SlowNightlyJob();

    private static SalesOrder order(String orderNo, String memberId, int amount) {
        return new SalesOrder(orderNo, memberId, amount);
    }

    /** 注文番号の重ならない注文を n 件作る。会員も金額も、全部違う */
    private static List<SalesOrder> distinctOrders(int n) {
        List<SalesOrder> orders = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            orders.add(order(String.format(Locale.ROOT, "O-%07d", i), String.format(Locale.ROOT, "M-%07d", i), i));
        }
        return orders;
    }

    @Test
    @DisplayName("結果：重なった注文は最初の1件だけが残り、元の順番のまま")
    void removeDuplicatesResult() {
        SalesOrder first = order("O-3", "M-1", 100);
        List<SalesOrder> orders = List.of(first, order("O-1", "M-2", 200), order("O-3", "M-9", 999), order("O-2", "M-1", 300), order("O-1", "M-2", 200));
        assertEquals(List.of(first, order("O-1", "M-2", 200), order("O-2", "M-1", 300)), job.removeDuplicates(orders));
        List<SalesOrder> distinct = distinctOrders(3);
        assertNotSame(distinct, job.removeDuplicates(distinct), "重なりがないときも、新しいリストを返します");
        // RandomAccess は、ArrayList のように、get(i) が速いリストに付いている目印
        assertInstanceOf(RandomAccess.class, job.removeDuplicates(distinct),
                "あとのメソッドに渡すので、ArrayList のように、get(i) が O(1) のリストを返します");
    }

    @Test
    @DisplayName("結果：会員ごとの合計は、会員が初めて出てきた順に並ぶ")
    void totalByMemberResult() {
        List<SalesOrder> orders = List.of(order("O-1", "M-900", 2_000_000_000), order("O-2", "M-100", 200),
                order("O-3", "M-900", 2_000_000_000), order("O-4", "M-500", 0), order("O-5", "M-100", 50));
        assertEquals(List.of(new MemberTotal("M-900", 4_000_000_000L), new MemberTotal("M-100", 250), new MemberTotal("M-500", 0)),
                job.totalByMember(orders));
    }

    @Test
    @DisplayName("結果：送料は、段階の境目の金額でも正しい")
    void shippingFeeResult() {
        int[][] amountAndFee = {{0, 800}, {2_999, 800}, {3_000, 500}, {4_999, 500}, {5_000, 0}};
        for (int[] pair : amountAndFee) {
            assertEquals(pair[1], job.shippingFee(List.of(order("O-1", "M-1", pair[0]))), pair[0] + "円の注文の送料が違います");
        }
        assertEquals(1_300, job.shippingFee(List.of(order("O-1", "M-1", 100), order("O-2", "M-1", 3_000))));
    }

    @Test
    @DisplayName("結果：便は、前から10件ずつ。最後の便だけ、少ないことがある")
    void shipmentsResult() {
        List<List<String>> shipments = job.shipments(distinctOrders(25));
        assertEquals(3, shipments.size());
        assertEquals(List.of("O-0000000", "O-0000001", "O-0000002", "O-0000003", "O-0000004",
                "O-0000005", "O-0000006", "O-0000007", "O-0000008", "O-0000009"), shipments.get(0));
        assertEquals(List.of("O-0000020", "O-0000021", "O-0000022", "O-0000023", "O-0000024"), shipments.get(2));
        assertEquals(2, job.shipments(distinctOrders(20)).size(), "ちょうど割り切れるとき、空の便を作りません");
    }

    @Test
    @DisplayName("結果：金額の大きい順に k 件。同じ金額なら、注文番号の小さい順")
    void topOrdersResult() {
        SalesOrder a = order("O-1", "M-1", 500);
        SalesOrder b = order("O-2", "M-1", 900);
        SalesOrder c = order("O-3", "M-1", 500);
        assertEquals(List.of(b, a), job.topOrders(List.of(c, b, a), 2));
        assertEquals(List.of(b, a, c), job.topOrders(List.of(c, b, a), 10));
        assertEquals(List.of(), job.topOrders(List.of(c, b, a), 0));
        List<SalesOrder> orders = new ArrayList<>(List.of(b, a));
        job.topOrders(orders, 2).clear();    // 返されたリストを変えても、渡したリストは変わらない
        assertEquals(List.of(b, a), orders, "渡されたリストとは別の、新しいリストを返します");
    }

    @Test
    @DisplayName("結果：CSV は、元の順番のまま、どの行も改行で終わる")
    void toCsvResult() {
        assertEquals("O-2,M-1,900\nO-1,M-7,0\n", job.toCsv(List.of(order("O-2", "M-1", 900), order("O-1", "M-7", 0))));
        assertEquals("", job.toCsv(List.of()));
    }

    @Test
    @DisplayName("結果：でたらめな注文100通りで、全体の結果が、直す前と同じになる")
    void sameAsSlow() {
        Random random = new Random(10);
        for (int i = 0; i < 100; i++) {
            List<SalesOrder> received = new ArrayList<>();
            int size = random.nextInt(60);
            for (int k = 0; k < size; k++) {
                received.add(order("O-" + random.nextInt(50), "M-" + random.nextInt(15), random.nextInt(20) * 500));
            }
            List<SalesOrder> readOnly = List.copyOf(received);    // 書き換えようとすると、例外になる
            assertEquals(slow.run(readOnly), job.run(readOnly));
        }
    }
}
