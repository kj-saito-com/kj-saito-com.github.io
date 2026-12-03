package com.example.algo.day10;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Random;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.function.ThrowingSupplier;

/**
 * 演習2のテスト（このファイルは変更しない）。
 * 「結果：」は、直す前から緑。直したあとも、緑のままでなければいけない。「速さ：」は、直すと緑になる。
 */
class NightlyJobTest {

    private static final int N = 100_000;

    private final NightlyJob job = new NightlyJob();
    private final SlowNightlyJob slow = new SlowNightlyJob();

    private static SalesOrder order(String orderNo, String memberId, int amount) {
        return new SalesOrder(orderNo, memberId, amount);
    }

    /** 注文番号の重ならない注文を n 件作る。会員も金額も、全部違う */
    private static List<SalesOrder> distinctOrders(int n) {
        List<SalesOrder> orders = new StoppableList();
        for (int i = 0; i < n; i++) {
            orders.add(order(String.format(Locale.ROOT, "O-%07d", i), String.format(Locale.ROOT, "M-%07d", i), i));
        }
        return orders;
    }

    /**
     * 中身はふつうの ArrayList。時間切れで割り込まれたあとに次の注文を読もうとすると、例外を投げる。
     * 時間切れになった遅い処理が、動き続けて、ほかのテストの邪魔をしないようにするため。
     */
    private static class StoppableList extends ArrayList<SalesOrder> {

        private static final long serialVersionUID = 1L;

        @Override
        public Iterator<SalesOrder> iterator() {
            Iterator<SalesOrder> iterator = super.iterator();
            return new Iterator<>() {
                @Override
                public boolean hasNext() {
                    return iterator.hasNext();
                }

                @Override
                public SalesOrder next() {
                    checkNotStopped();
                    return iterator.next();
                }
            };
        }

        @Override
        public SalesOrder get(int index) {
            checkNotStopped();
            return super.get(index);
        }

        private static void checkNotStopped() {
            if (Thread.currentThread().isInterrupted()) {
                throw new IllegalStateException("時間切れなので、途中で止めました");
            }
        }
    }

    private static <T> T within(int seconds, ThrowingSupplier<T> task) {
        return assertTimeoutPreemptively(Duration.ofSeconds(seconds), task,
                seconds + "秒以内に終わりませんでした。ループの中に、件数に比例する処理が隠れていないか見直してください");
    }

    @Test
    @DisplayName("結果：重なった注文は最初の1件だけが残り、元の順番のまま")
    void removeDuplicatesResult() {
        SalesOrder first = order("O-3", "M-1", 100);
        List<SalesOrder> orders = List.of(first, order("O-1", "M-2", 200), order("O-3", "M-9", 999), order("O-2", "M-1", 300), order("O-1", "M-2", 200));
        assertEquals(List.of(first, order("O-1", "M-2", 200), order("O-2", "M-1", 300)), job.removeDuplicates(orders));
        List<SalesOrder> distinct = distinctOrders(3);
        assertNotSame(distinct, job.removeDuplicates(distinct), "重なりがないときも、新しいリストを返します");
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

    @Test
    @DisplayName("速さ：removeDuplicates は、10万件でも2秒以内")
    void removeDuplicatesFast() {
        List<SalesOrder> orders = distinctOrders(N);
        assertEquals(orders, within(2, () -> job.removeDuplicates(orders)));
    }

    @Test
    @DisplayName("速さ：totalByMember は、会員が10万人でも2秒以内")
    void totalByMemberFast() {
        List<SalesOrder> orders = distinctOrders(N);
        List<MemberTotal> totals = within(2, () -> job.totalByMember(orders));
        assertEquals(N, totals.size());
        assertEquals(new MemberTotal("M-0099999", 99_999), totals.get(N - 1));
    }

    @Test
    @DisplayName("速さ：shipments は、50万件でも2秒以内")
    void shipmentsFast() {
        // 遅い版は、はじめに注文を写すので、StoppableList では止まらない。時間切れのあとも長く動き続けないように、件数を抑えている
        List<SalesOrder> orders = distinctOrders(500_000);
        assertEquals(50_000, within(2, () -> job.shipments(orders)).size());
    }

    @Test
    @DisplayName("速さ：topOrders は、10万件でも2秒以内")
    void topOrdersFast() {
        List<SalesOrder> orders = distinctOrders(N);
        assertEquals(orders.get(N - 1), within(2, () -> job.topOrders(orders, 10)).get(0));
    }

    @Test
    @DisplayName("速さ：toCsv は、20万件でも2秒以内")
    void toCsvFast() {
        List<SalesOrder> orders = distinctOrders(200_000);
        String csv = within(2, () -> job.toCsv(orders));
        assertEquals("O-0199999,M-0199999,199999\n", csv.substring(csv.length() - 27));
    }
}
